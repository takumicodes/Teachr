"""Diagram and 3D visual cue processing utilities for Teach-R."""

import re
from typing import Optional, Dict, Any

# Curated interactive educational diagrams
DIAGRAM_CATALOG: Dict[str, Dict[str, Any]] = {
    "pulley": {
        "topic": "pulley",
        "title": "Interactive Pulley System & Mechanical Advantage",
        "description": "Movable & compound pulley distributing load weight across rope segments to reduce effort force.",
        "formula": "Mechanical Advantage = Load / Effort = 2  (Effort = Load / 2)",
        "interactive_elements": [
            "Fixed Pulley (Redirects Force Direction)",
            "Movable Pulley (Cuts Effort by 50%)",
            "Tension Vectors (T = W / 2)",
            "Load Weight (W = m · g)",
        ],
        "svg_type": "pulley",
    },
    "photosynthesis": {
        "topic": "photosynthesis",
        "title": "Photosynthesis & Chloroplast Energy Cycle",
        "description": "Conversion of light energy, water, and CO2 into glucose and oxygen inside the plant thylakoid.",
        "formula": "6CO₂ + 6H₂O + Sunlight ➔ C₆H₁₂O₆ + 6O₂",
        "interactive_elements": [
            "Sunlight Photons Absorption",
            "Chloroplast & Thylakoid Membrane",
            "Light-Dependent Reactions",
            "Calvin Cycle Glucose Synthesis",
        ],
        "svg_type": "photosynthesis",
    },
    "atom": {
        "topic": "atom",
        "title": "Atomic Structure & Electron Orbitals",
        "description": "Central nucleus with protons and neutrons surrounded by quantized electron shells.",
        "formula": "E_n = -13.6 eV / n²  (Bohr energy levels)",
        "interactive_elements": [
            "Dense Nucleus (Protons + Neutrons)",
            "K, L, M Electron Energy Shells",
            "Orbiting Electrons with Quantum Spin",
        ],
        "svg_type": "atom",
    },
    "gravity": {
        "topic": "gravity",
        "title": "Gravity & Spacetime Curvature",
        "description": "Mass warping the fabric of spacetime, creating gravitational attraction and orbital paths.",
        "formula": "F = G · (m₁ · m₂) / r²  |  G_μν = 8πG/c⁴ · T_μν",
        "interactive_elements": [
            "Central Massive Body (Star/Planet)",
            "Curved Spacetime Elastic Grid",
            "Stable Orbital Trajectory Vector",
        ],
        "svg_type": "gravity",
    },
    "dna": {
        "topic": "dna",
        "title": "DNA Double Helix Structure",
        "description": "Antiparallel sugar-phosphate backbones connected by complementary hydrogen-bonded base pairs.",
        "formula": "Base Pairing: Adenine = Thymine (2 H-bonds) | Guanine ≡ Cytosine (3 H-bonds)",
        "interactive_elements": [
            "Antiparallel 5' to 3' Sugar-Phosphate Strands",
            "A-T & G-C Hydrogen Base Bonds",
            "Major and Minor Structural Grooves",
        ],
        "svg_type": "dna",
    },
    "lever": {
        "topic": "lever",
        "title": "Class 1, 2, and 3 Levers & Moments",
        "description": "Rigid beam pivoting on a fulcrum to multiply input force or distance.",
        "formula": "Effort × Effort Arm = Load × Load Arm  (Torque Equilibrium)",
        "interactive_elements": [
            "Fulcrum Pivot Point",
            "Effort Force & Load Resistance",
            "Mechanical Advantage Ratio",
        ],
        "svg_type": "lever",
    },
}


def extract_diagram_cue(text: str) -> Optional[Dict[str, Any]]:
    """
    Inspects text or transcript for explicit [DIAGRAM: <topic>] or [3D_CUE: <desc>]
    tags, or infers the topic from key educational terms.
    """
    if not text:
        return None

    # 1. Explicit [DIAGRAM: <topic>] tag
    match = re.search(r"\[DIAGRAM:\s*([a-zA-Z0-9_\-]+)\]", text, re.IGNORECASE)
    if match:
        topic_key = match.group(1).lower()
        if topic_key in DIAGRAM_CATALOG:
            return DIAGRAM_CATALOG[topic_key]
        return {
            "topic": topic_key,
            "title": f"Educational Diagram: {topic_key.capitalize()}",
            "description": f"Custom schematic diagram for {topic_key}.",
            "svg_type": "custom",
        }

    # 2. Explicit [3D_CUE: <desc>] tag
    cue_match = re.search(r"\[3D_CUE:\s*([^\]]+)\]", text, re.IGNORECASE)
    if cue_match:
        desc = cue_match.group(1).strip()
        # Find best matching catalog topic
        desc_lower = desc.lower()
        for key, item in DIAGRAM_CATALOG.items():
            if key in desc_lower:
                return item
        return {
            "topic": "custom_3d",
            "title": "3D Visual Simulation",
            "description": desc,
            "svg_type": "custom",
        }

    # 3. Topic keyword matching if the user asks for a diagram or explanation
    lower = text.lower()
    for key, data in DIAGRAM_CATALOG.items():
        if key in lower:
            # If "diagram", "how", "work", "explain", "model" or the topic is mentioned
            return data

    return None
