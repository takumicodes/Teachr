"""Diagram and 3D visual cue processing utilities for Teach-R.

Supports dynamic diagram generation for ANY educational topic.
"""

import re
from typing import Optional, Dict, Any

# Curated reference templates (used as fast templates or enhanced by generator)
REFERENCE_TOPICS: Dict[str, Dict[str, Any]] = {
    "pulley": {
        "topic": "pulley",
        "title": "Interactive Pulley System & Mechanical Advantage",
        "description": "Movable pulley system distributing load across rope segments to reduce effort force by 50%.",
        "formula": "Mechanical Advantage (MA) = Load / Effort = 2",
    },
    "photosynthesis": {
        "topic": "photosynthesis",
        "title": "Photosynthesis & Chloroplast Energy Cycle",
        "description": "Conversion of light photons, water, and CO2 into glucose and oxygen inside the plant thylakoid.",
        "formula": "6CO₂ + 6H₂O + Sunlight ➔ C₆H₁₂O₆ + 6O₂",
    },
    "atom": {
        "topic": "atom",
        "title": "Atomic Structure & Quantized Orbitals",
        "description": "Central nucleus with protons and neutrons surrounded by discrete electron orbital shells.",
        "formula": "E_n = -13.6 eV / n²  (Bohr energy levels)",
    },
    "gravity": {
        "topic": "gravity",
        "title": "Gravity & Spacetime Curvature",
        "description": "Mass warping the fabric of spacetime, creating gravitational attraction and orbital paths.",
        "formula": "F = G · (m₁ · m₂) / r²  |  G_μν = 8πG/c⁴ · T_μν",
    },
    "dna": {
        "topic": "dna",
        "title": "DNA Double Helix Structure",
        "description": "Antiparallel sugar-phosphate backbones connected by complementary hydrogen-bonded base pairs.",
        "formula": "Base Pairing: A = T (2 H-bonds) | G ≡ C (3 H-bonds)",
    },
    "rutherford": {
        "topic": "rutherford",
        "title": "Rutherford Atomic Model & Gold Foil Experiment",
        "description": "Alpha particles bombarding thin gold foil, demonstrating a dense, positively charged nucleus surrounded by vast empty space.",
        "formula": "Rutherford Scattering: N(θ) ∝ 1 / sin⁴(θ/2)",
    },
    "covalent": {
        "topic": "covalent",
        "title": "Covalent Bonding & Shared Electron Pairs",
        "description": "Atoms sharing valence electron pairs to achieve stable outer shell configurations.",
        "formula": "Shared Valence Electrons (Single, Double, Triple Bonds)",
    },
    "atomicity": {
        "topic": "atomicity",
        "title": "Atomicity & Molecular Architecture (Mono/Di/Polyatomic)",
        "description": "Total number of atoms present in one molecule of an element or compound (e.g. O₂, H₂O, C₆H₁₂O₆).",
        "formula": "Monoatomic (He, Ne) | Diatomic (O₂, N₂) | Polyatomic (H₂O, O₃, CH₄)",
    },
    "bohr": {
        "topic": "bohr",
        "title": "Bohr Atomic Model & Quantized Energy Shells",
        "description": "Electrons orbiting in stationary discrete energy levels (n=1, 2, 3) without radiating energy.",
        "formula": "ΔE = E₂ - E₁ = h·ν = h·c / λ  |  L = n·ħ",
    },
    "lever": {
        "topic": "lever",
        "title": "Levers & Torque Equilibrium",
        "description": "Rigid beam pivoting on a fulcrum to multiply input force or distance.",
        "formula": "Effort × Effort Arm = Load × Load Arm",
    },
}

DIAGRAM_CATALOG = REFERENCE_TOPICS



def extract_diagram_cue(text: str, last_topic: Optional[str] = None) -> Optional[Dict[str, Any]]:
    """
    Inspects text or transcript for explicit [DIAGRAM: <topic>] or [3D_CUE: <desc>]
    tags, or extracts topic when the student asks for a diagram or visual explanation.
    Works for ANY topic, not just a hardcoded list.
    """
    if not text:
        return None

    # 1. Explicit [DIAGRAM: <topic>] tag
    match = re.search(r"\[DIAGRAM:\s*([^\]|]+)(?:\|([^\]]+))?\]", text, re.IGNORECASE)
    if match:
        topic_key = match.group(1).strip().lower()
        detail = (match.group(2) or "").strip()
        ref = REFERENCE_TOPICS.get(topic_key, {})
        return {
            "topic": topic_key,
            "title": ref.get("title", f"Diagram: {topic_key.capitalize()}"),
            "description": detail or ref.get("description", f"Interactive diagram for {topic_key}."),
            "formula": ref.get("formula", f"Core Principle of {topic_key.capitalize()}"),
        }

    # 2. Explicit [3D_CUE: <desc>] tag
    cue_match = re.search(r"\[3D_CUE:\s*([^\]]+)\]", text, re.IGNORECASE)
    if cue_match:
        desc = cue_match.group(1).strip()
        # Extract probable topic from cue description
        words = re.findall(r"[a-zA-Z]{3,}", desc)
        topic_key = words[0].lower() if words else "visual"
        ref = REFERENCE_TOPICS.get(topic_key, {})
        return {
            "topic": topic_key,
            "title": ref.get("title", f"3D Model: {desc.capitalize()}"),
            "description": desc,
            "formula": ref.get("formula", ""),
        }

    # 3. Detect when student asks to make/generate a diagram or draw something
    diagram_patterns = [
        r"(?:make|draw|show|create|give|generate|display|render)\s+(?:a\s+|the\s+)?diagram\s*(?:of|for|about)?\s*([a-zA-Z\s]{0,30})",
        r"diagram\s+(?:of|for)\s+([a-zA-Z\s]{2,30})",
        r"how\s+does\s+(?:a\s+|an\s+|the\s+)?([a-zA-Z\s]{3,25})\s+work",
        r"explain\s+(?:a\s+|an\s+|the\s+)?([a-zA-Z\s]{3,25})\s+with\s+(?:a\s+)?diagram",
        r"explain\s+([a-zA-Z\s]{3,30})\s*(?:model|structure|experiment)",
    ]
    for pattern in diagram_patterns:
        m = re.search(pattern, text, re.IGNORECASE)
        if m:
            raw_topic = m.group(1).strip() if m.groups() else ""
            clean_topic = re.sub(r"\b(and|then|please|explain|work|works|help|helps|it|this|that|now|see|i|cant|cannot)\b.*", "", raw_topic, flags=re.IGNORECASE).strip()
            
            # If the user said "generate diagram for it" or similar pronoun, fall back to last_topic
            if (not clean_topic or clean_topic.lower() in ("it", "this", "that", "for it")) and last_topic:
                clean_topic = last_topic

            if len(clean_topic) >= 3:
                topic_key = clean_topic.lower()
                # Alias matching
                if "rutherford" in topic_key:
                    topic_key = "rutherford"
                elif "covalent" in topic_key or "bond" in topic_key:
                    topic_key = "covalent"
                elif "atomicity" in topic_key or "diatomic" in topic_key or "polyatomic" in topic_key:
                    topic_key = "atomicity"
                elif "bohr" in topic_key:
                    topic_key = "bohr"

                ref = REFERENCE_TOPICS.get(topic_key, {})
                return {
                    "topic": topic_key,
                    "title": ref.get("title", f"Diagram: {clean_topic.capitalize()}"),
                    "description": ref.get("description", f"Schematic diagram explaining {clean_topic}."),
                    "formula": ref.get("formula", ""),
                }

    # 4. Check if a known scientific topic is explicitly asked about
    lower = text.lower()
    for key, ref in REFERENCE_TOPICS.items():
        if key in lower and ("diagram" in lower or "how" in lower or "explain" in lower or "what is" in lower):
            return {
                "topic": key,
                "title": ref["title"],
                "description": ref["description"],
                "formula": ref["formula"],
            }

    return None
