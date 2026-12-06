"""Dynamic Educational SVG Diagram Generator for Teach-R.

Generates specialized, crystal-clear, domain-accurate scientific diagrams for ANY topic,
incorporating live internet visuals from Wikimedia Commons, Wikipedia, and PhET simulations.
"""

import asyncio
import logging
import re
from typing import Dict, Any, Optional
from google import genai

from app.config import settings
from app.core.web_visual_search import get_online_visual_resources

logger = logging.getLogger("teachr.diagram_generator")


def clean_svg_output(raw_text: str) -> Optional[str]:
    """Extract clean SVG code from LLM output, removing any markdown code blocks."""
    if not raw_text:
        return None
    cleaned = re.sub(r"```(?:xml|svg|html)?", "", raw_text).strip()
    cleaned = cleaned.rstrip("`").strip()
    match = re.search(r"<svg[\s\S]*?</svg>", cleaned, re.IGNORECASE)
    if match:
        return match.group(0).strip()
    return None


def generate_accurate_scientific_svg(topic: str, query: str = "") -> Dict[str, Any]:
    """
    Constructs high-clarity, understandable, scientifically accurate SVG diagrams
    tailored to the specific principles of the requested topic.
    """
    clean_topic = topic.strip().capitalize()
    lower = topic.lower()

    # 1. PULLEY SYSTEM
    if "pulley" in lower or "block and tackle" in lower:
        svg = """<svg viewBox="0 0 520 360" width="100%" height="100%" xmlns="http://www.w3.org/2000/svg">
  <defs>
    <marker id="arr-g" viewBox="0 0 10 10" refX="5" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse">
      <path d="M 0 0 L 10 5 L 0 10 z" fill="#10b981"/>
    </marker>
    <marker id="arr-b" viewBox="0 0 10 10" refX="5" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse">
      <path d="M 0 0 L 10 5 L 0 10 z" fill="#38bdf8"/>
    </marker>
  </defs>
  <rect x="10" y="10" width="500" height="340" rx="14" fill="#060911" stroke="#1e293b" stroke-width="2"/>
  
  <!-- Ceiling Support -->
  <rect x="50" y="24" width="420" height="14" rx="4" fill="#1e293b" stroke="#334155" stroke-width="1.5"/>
  <text x="260" y="20" text-anchor="middle" fill="#94a3b8" font-size="11">Rigid Ceiling Mount</text>
  
  <!-- Fixed Pulley at Top -->
  <g transform="translate(180, 85)">
    <line x1="0" y1="-47" x2="0" y2="0" stroke="#94a3b8" stroke-width="4"/>
    <circle cx="0" cy="0" r="34" fill="#0f172a" stroke="#38bdf8" stroke-width="4"/>
    <circle cx="0" cy="0" r="7" fill="#f8fafc"/>
    <line x1="-30" y1="0" x2="30" y2="0" stroke="#38bdf8" stroke-width="2"/>
    <line x1="0" y1="-30" x2="0" y2="30" stroke="#38bdf8" stroke-width="2"/>
    <text x="45" y="-5" fill="#38bdf8" font-size="11" font-weight="700">Fixed Pulley (Redirects Force)</text>
  </g>

  <!-- Movable Pulley at Bottom -->
  <g transform="translate(260, 210)">
    <circle cx="0" cy="0" r="34" fill="#0f172a" stroke="#a855f7" stroke-width="4"/>
    <circle cx="0" cy="0" r="7" fill="#f8fafc"/>
    <line x1="-30" y1="0" x2="30" y2="0" stroke="#a855f7" stroke-width="2"/>
    <line x1="0" y1="-30" x2="0" y2="30" stroke="#a855f7" stroke-width="2"/>
    <text x="45" y="5" fill="#a855f7" font-size="11" font-weight="700">Movable Pulley (Shares Load)</text>
    
    <!-- Load Weight -->
    <line x1="0" y1="34" x2="0" y2="55" stroke="#cbd5e1" stroke-width="4"/>
    <rect x="-45" y="55" width="90" height="50" rx="8" fill="#0284c7" stroke="#38bdf8" stroke-width="2"/>
    <text x="0" y="86" text-anchor="middle" fill="#fff" font-weight="800" font-size="13">LOAD: 100 N</text>
  </g>

  <!-- Continuous Rope -->
  <path d="M 146 85 L 146 270" fill="none" stroke="#fbbf24" stroke-width="3.5" stroke-dasharray="6 4"/>
  <path d="M 146 85 A 34 34 0 0 1 214 85 L 226 210 A 34 34 0 0 0 294 210 L 294 38" fill="none" stroke="#fbbf24" stroke-width="3.5" stroke-dasharray="6 4"/>
  
  <!-- Anchor on Ceiling -->
  <circle cx="294" cy="38" r="6" fill="#fbbf24"/>
  <text x="306" y="42" fill="#fbbf24" font-size="10">Anchor</text>

  <!-- Effort Force Vector Arrow -->
  <line x1="146" y1="240" x2="146" y2="305" stroke="#10b981" stroke-width="4" marker-end="url(#arr-g)"/>
  <text x="60" y="280" fill="#10b981" font-weight="800" font-size="13">EFFORT: 50 N</text>

  <!-- Tension Vectors on 2 Supporting Strands -->
  <line x1="222" y1="165" x2="222" y2="125" stroke="#38bdf8" stroke-width="2.5" marker-end="url(#arr-b)"/>
  <text x="180" y="145" fill="#38bdf8" font-size="11" font-weight="700">T₁ = 50 N</text>
  
  <line x1="300" y1="165" x2="300" y2="125" stroke="#38bdf8" stroke-width="2.5" marker-end="url(#arr-b)"/>
  <text x="310" y="145" fill="#38bdf8" font-size="11" font-weight="700">T₂ = 50 N</text>

  <!-- Bottom Explanatory Card -->
  <rect x="25" y="315" width="470" height="26" rx="6" fill="#1e293b"/>
  <text x="260" y="332" text-anchor="middle" fill="#38bdf8" font-size="11" font-weight="700">Mechanical Advantage = 2 | Effort is cut by 50% because 2 rope strands share the weight</text>
</svg>"""
        return {
            "topic": topic,
            "title": "Movable Pulley System: Mechanical Advantage",
            "formula": "Mechanical Advantage (MA) = Load / Effort = 2",
            "description": "In this movable pulley system, the load is suspended by two supporting rope segments. Each strand bears half the load weight, reducing the effort needed by half.",
            "svg": svg,
        }

    # 2. ELECTRIC MOTOR
    elif any(k in lower for k in ["motor", "armature", "lorentz", "magnetic force"]):
        svg = """<svg viewBox="0 0 520 360" width="100%" height="100%" xmlns="http://www.w3.org/2000/svg">
  <defs>
    <marker id="arr-c" viewBox="0 0 10 10" refX="5" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse">
      <path d="M 0 0 L 10 5 L 0 10 z" fill="#38bdf8"/>
    </marker>
    <marker id="arr-f" viewBox="0 0 10 10" refX="5" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse">
      <path d="M 0 0 L 10 5 L 0 10 z" fill="#ef4444"/>
    </marker>
  </defs>
  <rect x="10" y="10" width="500" height="340" rx="14" fill="#060911" stroke="#1e293b" stroke-width="2"/>
  
  <!-- Left Magnet: North Pole -->
  <path d="M 40 80 L 130 80 Q 150 160 130 240 L 40 240 Z" fill="#b91c1c" stroke="#ef4444" stroke-width="2"/>
  <text x="75" y="165" fill="#fff" font-size="28" font-weight="900">N</text>

  <!-- Right Magnet: South Pole -->
  <path d="M 480 80 L 390 80 Q 370 160 390 240 L 480 240 Z" fill="#1d4ed8" stroke="#3b82f6" stroke-width="2"/>
  <text x="430" y="165" fill="#fff" font-size="28" font-weight="900">S</text>

  <!-- Magnetic Field Lines (North to South) -->
  <g stroke="#38bdf8" stroke-width="1.5" stroke-dasharray="5 3" opacity="0.6">
    <line x1="140" y1="110" x2="380" y2="110" marker-end="url(#arr-c)"/>
    <line x1="145" y1="160" x2="375" y2="160" marker-end="url(#arr-c)"/>
    <line x1="140" y1="210" x2="380" y2="210" marker-end="url(#arr-c)"/>
  </g>
  <text x="260" y="100" text-anchor="middle" fill="#38bdf8" font-size="11" font-weight="700">Magnetic Field (B) ➔</text>

  <!-- Rotating Armature Coil (Center) -->
  <g transform="translate(260, 160)">
    <rect x="-70" y="-45" width="140" height="90" rx="6" fill="none" stroke="#fbbf24" stroke-width="4"/>
    <line x1="0" y1="-65" x2="0" y2="65" stroke="#94a3b8" stroke-width="2.5" stroke-dasharray="4 2"/>
    
    <!-- Force Vectors (F = I L x B) -->
    <line x1="-70" y1="-20" x2="-70" y2="-60" stroke="#ef4444" stroke-width="3" marker-end="url(#arr-f)"/>
    <text x="-95" y="-65" fill="#ef4444" font-weight="800" font-size="12">Force (Up)</text>

    <line x1="70" y1="20" x2="70" y2="60" stroke="#ef4444" stroke-width="3" marker-end="url(#arr-f)"/>
    <text x="50" y="75" fill="#ef4444" font-weight="800" font-size="12">Force (Down)</text>
  </g>

  <!-- Commutator Split-Rings and DC Battery at Bottom -->
  <g transform="translate(260, 280)">
    <circle cx="-12" cy="0" r="10" fill="none" stroke="#f59e0b" stroke-width="3"/>
    <circle cx="12" cy="0" r="10" fill="none" stroke="#f59e0b" stroke-width="3"/>
    <rect x="-80" y="25" width="160" height="26" rx="6" fill="#1e293b" stroke="#334155"/>
    <text x="0" y="42" text-anchor="middle" fill="#10b981" font-weight="700" font-size="12">DC Voltage Source (Current I)</text>
  </g>
</svg>"""
        return {
            "topic": topic,
            "title": "DC Electric Motor: Magnetic Torque & Lorentz Force",
            "formula": "Lorentz Force: F = I · L × B  |  Torque = N · I · A · B · sin(θ)",
            "description": "Electric current running through the armature coil inside a magnetic field experiences opposing Lorentz forces on either side, producing continuous rotary torque.",
            "svg": svg,
        }

    # 3. HYDRAULIC LIFT / PRESS
    elif any(k in lower for k in ["hydraulic", "pascal", "piston", "fluid pressure"]):
        svg = """<svg viewBox="0 0 520 360" width="100%" height="100%" xmlns="http://www.w3.org/2000/svg">
  <defs>
    <marker id="arr-d" viewBox="0 0 10 10" refX="5" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse">
      <path d="M 0 0 L 10 5 L 0 10 z" fill="#10b981"/>
    </marker>
    <marker id="arr-u" viewBox="0 0 10 10" refX="5" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse">
      <path d="M 0 0 L 10 5 L 0 10 z" fill="#38bdf8"/>
    </marker>
  </defs>
  <rect x="10" y="10" width="500" height="340" rx="14" fill="#060911" stroke="#1e293b" stroke-width="2"/>

  <!-- Fluid Reservoir U-Tube Housing -->
  <path d="M 80 120 L 80 280 Q 80 300 100 300 L 420 300 Q 440 300 440 280 L 440 80 L 320 80 L 320 230 L 160 230 L 160 120 Z" 
        fill="#0284c7" fill-opacity="0.25" stroke="#38bdf8" stroke-width="3"/>
  <text x="240" y="275" text-anchor="middle" fill="#38bdf8" font-size="12" font-weight="700">Incompressible Fluid (Equal Pressure P)</text>

  <!-- Small Input Piston (Left) -->
  <g transform="translate(120, 160)">
    <rect x="-35" y="0" width="70" height="18" rx="3" fill="#64748b" stroke="#cbd5e1" stroke-width="2"/>
    <line x1="0" y1="-50" x2="0" y2="0" stroke="#cbd5e1" stroke-width="5"/>
    <line x1="0" y1="-85" x2="0" y2="-50" stroke="#10b981" stroke-width="4" marker-end="url(#arr-d)"/>
    <text x="0" y="-95" text-anchor="middle" fill="#10b981" font-weight="800" font-size="13">Small Input Force (F₁)</text>
    <text x="0" y="40" text-anchor="middle" fill="#cbd5e1" font-size="11">Small Area A₁</text>
  </g>

  <!-- Large Output Piston (Right) Lifting Heavy Car/Load -->
  <g transform="translate(380, 130)">
    <rect x="-55" y="0" width="110" height="24" rx="3" fill="#64748b" stroke="#cbd5e1" stroke-width="2"/>
    <line x1="0" y1="-40" x2="0" y2="0" stroke="#cbd5e1" stroke-width="6"/>
    <!-- Car/Load Platform -->
    <rect x="-70" y="-60" width="140" height="20" rx="4" fill="#1e293b" stroke="#38bdf8" stroke-width="2"/>
    <text x="0" y="-46" text-anchor="middle" fill="#f8fafc" font-weight="800" font-size="12">HEAVY LOAD / VEHICLE</text>
    <line x1="0" y1="-20" x2="0" y2="-65" stroke="#38bdf8" stroke-width="4" marker-end="url(#arr-u)"/>
    <text x="0" y="-80" text-anchor="middle" fill="#38bdf8" font-weight="800" font-size="13">Multiplied Output Force (F₂)</text>
    <text x="0" y="45" text-anchor="middle" fill="#cbd5e1" font-size="11">Large Area A₂</text>
  </g>

  <!-- Pascal's Law Formula Card -->
  <rect x="25" y="315" width="470" height="26" rx="6" fill="#1e293b"/>
  <text x="260" y="332" text-anchor="middle" fill="#38bdf8" font-size="11" font-weight="700">Pascal's Principle: P₁ = P₂  ➔  F₁ / A₁ = F₂ / A₂  ➔  F₂ = F₁ · (A₂ / A₁)</text>
</svg>"""
        return {
            "topic": topic,
            "title": "Hydraulic Press / Lift: Pascal's Principle",
            "formula": "Pressure P = F₁ / A₁ = F₂ / A₂  ➔  F₂ = F₁ × (A₂ / A₁)",
            "description": "Pressure applied to an enclosed fluid is transmitted undiminished in all directions. Because the output piston has a much larger surface area, the output force is magnified proportionally.",
            "svg": svg,
        }

    # 4. NEPHRON / KIDNEY ANATOMY
    elif any(k in lower for k in ["nephron", "kidney", "renal", "glomerulus", "bowman"]):
        svg = """<svg viewBox="0 0 520 360" width="100%" height="100%" xmlns="http://www.w3.org/2000/svg">
  <rect x="10" y="10" width="500" height="340" rx="14" fill="#060911" stroke="#1e293b" stroke-width="2"/>
  <text x="30" y="45" fill="#38bdf8" font-size="16" font-weight="800">Nephron Anatomy & Filtration Pathway</text>

  <!-- Bowman's Capsule & Glomerulus (Top Left) -->
  <g transform="translate(80, 110)">
    <circle cx="0" cy="0" r="30" fill="none" stroke="#f43f5e" stroke-width="4"/>
    <circle cx="0" cy="0" r="16" fill="#ef4444" opacity="0.6"/>
    <text x="0" y="4" text-anchor="middle" fill="#fff" font-size="9" font-weight="700">Glomerulus</text>
    <text x="0" y="48" text-anchor="middle" fill="#f43f5e" font-size="11" font-weight="700">1. Bowman's Capsule</text>
  </g>

  <!-- Proximal Convoluted Tubule -->
  <path d="M 110 110 Q 150 70 190 120 T 230 110" fill="none" stroke="#fbbf24" stroke-width="7" stroke-linecap="round"/>
  <text x="180" y="70" text-anchor="middle" fill="#fbbf24" font-size="11" font-weight="700">2. Proximal Tubule (Reabsorption)</text>

  <!-- Loop of Henle (U-shape descending and ascending) -->
  <path d="M 230 110 L 230 240 Q 255 285 280 240 L 280 110" fill="none" stroke="#38bdf8" stroke-width="6"/>
  <text x="255" y="300" text-anchor="middle" fill="#38bdf8" font-size="12" font-weight="700">3. Loop of Henle (Water & Ion Gradient)</text>

  <!-- Distal Convoluted Tubule -->
  <path d="M 280 110 Q 320 80 360 120" fill="none" stroke="#a855f7" stroke-width="7" stroke-linecap="round"/>
  <text x="330" y="75" text-anchor="middle" fill="#a855f7" font-size="11" font-weight="700">4. Distal Tubule (Secretion)</text>

  <!-- Collecting Duct (Right Vertical Column) -->
  <line x1="360" y1="60" x2="360" y2="310" stroke="#10b981" stroke-width="12" stroke-linecap="round"/>
  <text x="440" y="180" text-anchor="middle" fill="#10b981" font-size="12" font-weight="800">5. Collecting Duct</text>
  <text x="440" y="200" text-anchor="middle" fill="#94a3b8" font-size="10">(To Renal Pelvis)</text>
</svg>"""
        return {
            "topic": topic,
            "title": "Nephron Anatomy & Urine Filtration",
            "formula": "Urine Formation: Glomerular Filtration ➔ Tubular Reabsorption ➔ Tubular Secretion",
            "description": "Blood is filtered under pressure in the glomerulus into Bowman's capsule. Essential nutrients and water are reabsorbed in the proximal tubule and loop of Henle, while waste moves to the collecting duct.",
            "svg": svg,
        }

    # 5. HUMAN HEART & CIRCULATORY SYSTEM
    elif any(k in lower for k in ["heart", "cardio", "ventricle", "atrium", "aorta"]):
        svg = """<svg viewBox="0 0 520 360" width="100%" height="100%" xmlns="http://www.w3.org/2000/svg">
  <rect x="10" y="10" width="500" height="340" rx="14" fill="#060911" stroke="#1e293b" stroke-width="2"/>
  <text x="260" y="42" text-anchor="middle" fill="#f43f5e" font-size="16" font-weight="800">Human Heart: Four Chambers & Circulation</text>

  <!-- Heart Base Shape -->
  <g transform="translate(260, 190)">
    <!-- Right Heart (Deoxygenated - Blue) -->
    <path d="M 0 -80 Q -130 -80 -110 50 Q -90 120 0 140 Z" fill="#1e3a8a" stroke="#3b82f6" stroke-width="3"/>
    <text x="-55" y="-15" text-anchor="middle" fill="#93c5fd" font-size="12" font-weight="700">Right Atrium</text>
    <text x="-55" y="60" text-anchor="middle" fill="#93c5fd" font-size="12" font-weight="700">Right Ventricle</text>

    <!-- Left Heart (Oxygenated - Red) -->
    <path d="M 0 -80 Q 130 -80 110 50 Q 90 120 0 140 Z" fill="#881337" stroke="#f43f5e" stroke-width="3"/>
    <text x="55" y="-15" text-anchor="middle" fill="#fda4af" font-size="12" font-weight="700">Left Atrium</text>
    <text x="55" y="60" text-anchor="middle" fill="#fda4af" font-size="12" font-weight="700">Left Ventricle</text>

    <!-- Septum Wall Dividing Chambers -->
    <line x1="0" y1="-80" x2="0" y2="140" stroke="#f8fafc" stroke-width="5"/>
  </g>

  <!-- Blood Flow Legend -->
  <rect x="30" y="315" width="220" height="26" rx="6" fill="#1e3a8a"/>
  <text x="140" y="332" text-anchor="middle" fill="#93c5fd" font-size="11" font-weight="700">● Deoxygenated Blood (From Body)</text>
  <rect x="270" y="315" width="220" height="26" rx="6" fill="#881337"/>
  <text x="380" y="332" text-anchor="middle" fill="#fda4af" font-size="11" font-weight="700">● Oxygenated Blood (To Body/Aorta)</text>
</svg>"""
        return {
            "topic": topic,
            "title": "Human Heart: Four-Chamber Blood Flow",
            "formula": "Circulation: Vena Cava ➔ RA ➔ RV ➔ Lungs ➔ LA ➔ LV ➔ Aorta",
            "description": "Deoxygenated blood enters the right side of the heart and is pumped to the lungs. Oxygen-rich blood returns to the left side and is pumped into systemic circulation via the aorta.",
            "svg": svg,
        }

    # 6. CELL MITOSIS
    elif "mitosis" in lower or "cell division" in lower:
        svg = """<svg viewBox="0 0 520 360" width="100%" height="100%" xmlns="http://www.w3.org/2000/svg">
  <rect x="10" y="10" width="500" height="340" rx="14" fill="#060911" stroke="#1e293b" stroke-width="2"/>
  <text x="260" y="40" text-anchor="middle" fill="#38bdf8" font-size="16" font-weight="800">Mitosis: Phases of Eukaryotic Cell Division</text>

  <!-- 4 Stages in Grid -->
  <!-- 1. Prophase -->
  <g transform="translate(90, 120)">
    <circle cx="0" cy="0" r="45" fill="#0f172a" stroke="#38bdf8" stroke-width="2.5"/>
    <text x="0" y="-55" text-anchor="middle" fill="#38bdf8" font-size="12" font-weight="700">1. Prophase</text>
    <path d="M -15 -10 L 15 10 M 15 -10 L -15 10" stroke="#f43f5e" stroke-width="3.5"/>
    <path d="M -8 -20 L 8 -5 M 8 -20 L -8 -5" stroke="#a855f7" stroke-width="3.5"/>
    <text x="0" y="60" text-anchor="middle" fill="#94a3b8" font-size="10">Chromosomes condense</text>
  </g>

  <!-- 2. Metaphase -->
  <g transform="translate(210, 120)">
    <circle cx="0" cy="0" r="45" fill="#0f172a" stroke="#fbbf24" stroke-width="2.5"/>
    <text x="0" y="-55" text-anchor="middle" fill="#fbbf24" font-size="12" font-weight="700">2. Metaphase</text>
    <line x1="0" y1="-30" x2="0" y2="30" stroke="#f59e0b" stroke-width="1.5" stroke-dasharray="3 2"/>
    <path d="M -10 -15 L 10 -15 M 0 -22 L 0 -8" stroke="#f43f5e" stroke-width="3"/>
    <path d="M -10 0 L 10 0 M 0 -7 L 0 7" stroke="#a855f7" stroke-width="3"/>
    <path d="M -10 15 L 10 15 M 0 8 L 0 22" stroke="#38bdf8" stroke-width="3"/>
    <text x="0" y="60" text-anchor="middle" fill="#94a3b8" font-size="10">Equatorial plate align</text>
  </g>

  <!-- 3. Anaphase -->
  <g transform="translate(330, 120)">
    <ellipse cx="0" cy="0" rx="52" ry="42" fill="#0f172a" stroke="#10b981" stroke-width="2.5"/>
    <text x="0" y="-55" text-anchor="middle" fill="#10b981" font-size="12" font-weight="700">3. Anaphase</text>
    <path d="M -25 -10 L -15 0 L -25 10" stroke="#f43f5e" stroke-width="3" fill="none"/>
    <path d="M 25 -10 L 15 0 L 25 10" stroke="#38bdf8" stroke-width="3" fill="none"/>
    <text x="0" y="60" text-anchor="middle" fill="#94a3b8" font-size="10">Chromatids separate</text>
  </g>

  <!-- 4. Telophase / Cytokinesis -->
  <g transform="translate(440, 120)">
    <circle cx="-16" cy="0" r="30" fill="#0f172a" stroke="#a855f7" stroke-width="2"/>
    <circle cx="16" cy="0" r="30" fill="#0f172a" stroke="#a855f7" stroke-width="2"/>
    <text x="0" y="-55" text-anchor="middle" fill="#a855f7" font-size="12" font-weight="700">4. Telophase</text>
    <text x="0" y="60" text-anchor="middle" fill="#94a3b8" font-size="10">2 Identical daughter cells</text>
  </g>
</svg>"""
        return {
            "topic": topic,
            "title": "Mitosis: Stages of Cell Division",
            "formula": "Sequence: Prophase ➔ Metaphase ➔ Anaphase ➔ Telophase & Cytokinesis",
            "description": "During mitosis, replicated chromosomes are partitioned equally between two daughter nuclei, producing genetically identical somatic cells.",
            "svg": svg,
        }

    # 7. RUTHERFORD ATOMIC MODEL & GOLD FOIL EXPERIMENT
    elif any(k in lower for k in ["rutherford", "gold foil", "alpha particle", "scattering", "atomic model"]):
        svg = """<svg viewBox="0 0 520 360" width="100%" height="100%" xmlns="http://www.w3.org/2000/svg">
  <defs>
    <marker id="arr-alpha" viewBox="0 0 10 10" refX="5" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse">
      <path d="M 0 0 L 10 5 L 0 10 z" fill="#38bdf8"/>
    </marker>
    <marker id="arr-deflect" viewBox="0 0 10 10" refX="5" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse">
      <path d="M 0 0 L 10 5 L 0 10 z" fill="#f43f5e"/>
    </marker>
  </defs>
  <rect x="10" y="10" width="500" height="340" rx="14" fill="#060911" stroke="#1e293b" stroke-width="2"/>
  
  <text x="30" y="38" fill="#38bdf8" font-size="15" font-weight="800">Rutherford's Gold Foil Experiment (1911)</text>
  <text x="30" y="55" fill="#94a3b8" font-size="11">Discovery of the dense, positive atomic nucleus</text>

  <!-- Alpha Particle Emitter (Lead Box on Left) -->
  <g transform="translate(60, 170)">
    <rect x="-30" y="-30" width="60" height="60" rx="6" fill="#334155" stroke="#64748b" stroke-width="2"/>
    <rect x="20" y="-8" width="15" height="16" fill="#0f172a"/>
    <circle cx="0" cy="0" r="12" fill="#fbbf24"/>
    <text x="0" y="4" text-anchor="middle" fill="#000" font-size="12" font-weight="900">α</text>
    <text x="0" y="45" text-anchor="middle" fill="#fbbf24" font-size="10" font-weight="700">Alpha Emitter</text>
    <text x="0" y="58" text-anchor="middle" fill="#94a3b8" font-size="9">(He²⁺ particles)</text>
  </g>

  <!-- Circular ZnS Fluorescent Detector Screen -->
  <path d="M 270 70 A 130 130 0 1 1 270 290" fill="none" stroke="#10b981" stroke-width="3" stroke-dasharray="8 4"/>
  <text x="420" y="80" fill="#10b981" font-size="10" font-weight="700">Circular ZnS Screen</text>

  <!-- Thin Gold Foil (Target in Center) -->
  <g transform="translate(250, 170)">
    <rect x="-6" y="-85" width="12" height="170" rx="2" fill="#eab308" stroke="#fef08a" stroke-width="1.5"/>
    <text x="0" y="-95" text-anchor="middle" fill="#facc15" font-size="11" font-weight="800">Gold Foil (Au)</text>
    
    <!-- Gold Atoms & Nuclei Zoom -->
    <circle cx="0" cy="-45" r="16" fill="none" stroke="#64748b" stroke-width="1" stroke-dasharray="2 2"/>
    <circle cx="0" cy="-45" r="4" fill="#f43f5e"/>
    <circle cx="0" cy="0" r="16" fill="none" stroke="#64748b" stroke-width="1" stroke-dasharray="2 2"/>
    <circle cx="0" cy="0" r="4.5" fill="#f43f5e"/>
    <circle cx="0" cy="45" r="16" fill="none" stroke="#64748b" stroke-width="1" stroke-dasharray="2 2"/>
    <circle cx="0" cy="45" r="4" fill="#f43f5e"/>
    <text x="18" y="4" fill="#f43f5e" font-size="9" font-weight="700">+ Nucleus</text>
  </g>

  <!-- Alpha Particle Beams -->
  <!-- 1. Straight-through (99.9% pass undeflected -> mostly empty space) -->
  <line x1="95" y1="145" x2="400" y2="145" stroke="#38bdf8" stroke-width="2.5" marker-end="url(#arr-alpha)"/>
  <line x1="95" y1="195" x2="400" y2="195" stroke="#38bdf8" stroke-width="2.5" marker-end="url(#arr-alpha)"/>
  <text x="408" y="148" fill="#38bdf8" font-size="10">Undeflected (Empty Space)</text>

  <!-- 2. Moderate Deflection (passes near positive nucleus) -->
  <path d="M 95 160 L 246 160 Q 256 160 270 140 L 375 75" fill="none" stroke="#f43f5e" stroke-width="2.5" marker-end="url(#arr-deflect)"/>
  <text x="350" y="65" fill="#f43f5e" font-size="10">Small Deflection (Repulsion)</text>

  <!-- 3. Severe Back-Scattering (direct hit on dense positive nucleus) -->
  <path d="M 95 170 L 243 170 Q 250 170 240 185 L 170 240" fill="none" stroke="#ef4444" stroke-width="3" marker-end="url(#arr-deflect)"/>
  <text x="165" y="260" fill="#ef4444" font-size="10" font-weight="800">Back-scatter (>90°)</text>

  <!-- Bottom Principle Card -->
  <rect x="25" y="308" width="470" height="36" rx="6" fill="#1e293b"/>
  <text x="260" y="323" text-anchor="middle" fill="#38bdf8" font-size="11" font-weight="700">Atom is Mostly Empty Space with a Tiny, Extremely Dense Positive Nucleus</text>
  <text x="260" y="337" text-anchor="middle" fill="#94a3b8" font-size="10">Scattering rate N(θ) ∝ 1 / sin⁴(θ/2) | Back-scattering proves mass is concentrated</text>
</svg>"""
        return {
            "topic": topic,
            "title": "Rutherford Atomic Model: Gold Foil Alpha Scattering",
            "formula": "Scattering Probability: N(θ) ∝ 1 / sin⁴(θ/2)",
            "description": "When alpha particles were fired at thin gold foil, most passed straight through (proving atoms are mostly empty space), but ~1 in 8,000 deflected sharply or bounced backward, discovering the compact, heavy, positively charged nucleus.",
            "svg": svg,
        }

    # 8. COVALENT BONDING & ATOMICITY (MOLECULES)
    elif any(k in lower for k in ["covalent", "atomicity", "molecule", "diatomic", "polyatomic", "bond"]):
        svg = """<svg viewBox="0 0 520 360" width="100%" height="100%" xmlns="http://www.w3.org/2000/svg">
  <rect x="10" y="10" width="500" height="340" rx="14" fill="#060911" stroke="#1e293b" stroke-width="2"/>
  <text x="260" y="36" text-anchor="middle" fill="#38bdf8" font-size="15" font-weight="800">Covalent Bonding & Molecular Atomicity</text>
  
  <!-- Left Side: Diatomic Oxygen Molecule (O2 - Atomicity = 2) -->
  <g transform="translate(130, 150)">
    <text x="0" y="-75" text-anchor="middle" fill="#a855f7" font-size="12" font-weight="800">Diatomic Molecule: O₂ (Atomicity = 2)</text>
    <text x="0" y="-60" text-anchor="middle" fill="#94a3b8" font-size="10">Double Covalent Bond (4 shared e⁻)</text>

    <!-- Oxygen Atom 1 Shell -->
    <circle cx="-32" cy="0" r="48" fill="#a855f7" fill-opacity="0.15" stroke="#a855f7" stroke-width="2.5"/>
    <circle cx="-32" cy="0" r="16" fill="#9333ea"/>
    <text x="-32" y="5" text-anchor="middle" fill="#fff" font-size="11" font-weight="900">O</text>

    <!-- Oxygen Atom 2 Shell -->
    <circle cx="32" cy="0" r="48" fill="#a855f7" fill-opacity="0.15" stroke="#a855f7" stroke-width="2.5"/>
    <circle cx="32" cy="0" r="16" fill="#9333ea"/>
    <text x="32" y="5" text-anchor="middle" fill="#fff" font-size="11" font-weight="900">O</text>

    <!-- Shared 4 Electrons in Overlapping Region (Double Bond) -->
    <circle cx="-6" cy="-14" r="4.5" fill="#38bdf8"/>
    <circle cx="6" cy="-14" r="4.5" fill="#38bdf8"/>
    <circle cx="-6" cy="14" r="4.5" fill="#38bdf8"/>
    <circle cx="6" cy="14" r="4.5" fill="#38bdf8"/>
    <text x="0" y="65" text-anchor="middle" fill="#38bdf8" font-size="10" font-weight="700">2 Shared Electron Pairs (O=O)</text>
  </g>

  <!-- Dividing Line -->
  <line x1="260" y1="65" x2="260" y2="290" stroke="#1e293b" stroke-width="2" stroke-dasharray="6 4"/>

  <!-- Right Side: Polyatomic Water Molecule (H2O - Atomicity = 3) -->
  <g transform="translate(385, 150)">
    <text x="0" y="-75" text-anchor="middle" fill="#10b981" font-size="12" font-weight="800">Polyatomic Molecule: H₂O (Atomicity = 3)</text>
    <text x="0" y="-60" text-anchor="middle" fill="#94a3b8" font-size="10">2 Single Covalent Bonds (Polar, 104.5°)</text>

    <!-- Central Oxygen Atom -->
    <circle cx="0" cy="-15" r="44" fill="#0284c7" fill-opacity="0.2" stroke="#38bdf8" stroke-width="2.5"/>
    <circle cx="0" cy="-15" r="18" fill="#0284c7"/>
    <text x="0" y="-10" text-anchor="middle" fill="#fff" font-size="12" font-weight="900">O</text>

    <!-- Hydrogen 1 Atom (Left) -->
    <circle cx="-42" cy="35" r="28" fill="#10b981" fill-opacity="0.25" stroke="#10b981" stroke-width="2"/>
    <circle cx="-42" cy="35" r="12" fill="#10b981"/>
    <text x="-42" y="39" text-anchor="middle" fill="#fff" font-size="10" font-weight="900">H</text>

    <!-- Hydrogen 2 Atom (Right) -->
    <circle cx="42" cy="35" r="28" fill="#10b981" fill-opacity="0.25" stroke="#10b981" stroke-width="2"/>
    <circle cx="42" cy="35" r="12" fill="#10b981"/>
    <text x="42" y="39" text-anchor="middle" fill="#fff" font-size="10" font-weight="900">H</text>

    <!-- Shared Electron Pairs -->
    <circle cx="-22" cy="10" r="4" fill="#fbbf24"/>
    <circle cx="-16" cy="18" r="4" fill="#fbbf24"/>
    <circle cx="22" cy="10" r="4" fill="#fbbf24"/>
    <circle cx="16" cy="18" r="4" fill="#fbbf24"/>
    <text x="0" y="65" text-anchor="middle" fill="#fbbf24" font-size="10" font-weight="700">2 Single Bonds (H-O-H)</text>
  </g>

  <!-- Summary Banner -->
  <rect x="25" y="308" width="470" height="34" rx="6" fill="#1e293b"/>
  <text x="260" y="323" text-anchor="middle" fill="#38bdf8" font-size="11" font-weight="700">Atomicity = Total number of bonded atoms in a molecule</text>
  <text x="260" y="336" text-anchor="middle" fill="#94a3b8" font-size="10">Monoatomic (He=1) | Diatomic (O₂=2, HCl=2) | Polyatomic (H₂O=3, O₃=3, CH₄=5)</text>
</svg>"""
        return {
            "topic": topic,
            "title": "Covalent Bonding & Molecular Atomicity",
            "formula": "Atomicity = Total number of atoms per molecule | Octet Rule: Shared Valence Pairs",
            "description": "Covalent bonds form when non-metal atoms overlap valence electron shells to share electron pairs. Atomicity measures the total atom count in one molecule: Diatomic molecules (like O₂) have 2 atoms; Polyatomic molecules (like H₂O or glucose) have 3 or more atoms.",
            "svg": svg,
        }

    # 9. BOHR ATOMIC MODEL & QUANTIZED ENERGY LEVELS
    elif any(k in lower for k in ["bohr", "quantum orbit", "energy level"]):
        svg = """<svg viewBox="0 0 520 360" width="100%" height="100%" xmlns="http://www.w3.org/2000/svg">
  <defs>
    <marker id="arr-photon" viewBox="0 0 10 10" refX="5" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse">
      <path d="M 0 0 L 10 5 L 0 10 z" fill="#fbbf24"/>
    </marker>
  </defs>
  <rect x="10" y="10" width="500" height="340" rx="14" fill="#060911" stroke="#1e293b" stroke-width="2"/>
  <text x="260" y="36" text-anchor="middle" fill="#38bdf8" font-size="15" font-weight="800">Bohr Model: Quantized Energy Levels & Photon Emission</text>

  <g transform="translate(240, 175)">
    <!-- Central Nucleus -->
    <circle cx="0" cy="0" r="22" fill="#ef4444" stroke="#f87171" stroke-width="2"/>
    <text x="0" y="5" text-anchor="middle" fill="#fff" font-size="11" font-weight="900">+Ze</text>

    <!-- Shell n=1 (K shell) -->
    <circle cx="0" cy="0" r="50" fill="none" stroke="#38bdf8" stroke-width="1.8" stroke-dasharray="4 3"/>
    <text x="42" y="-35" fill="#38bdf8" font-size="10" font-weight="700">n=1 (K)</text>

    <!-- Shell n=2 (L shell) -->
    <circle cx="0" cy="0" r="85" fill="none" stroke="#a855f7" stroke-width="1.8" stroke-dasharray="4 3"/>
    <text x="70" y="-60" fill="#a855f7" font-size="10" font-weight="700">n=2 (L)</text>

    <!-- Shell n=3 (M shell) -->
    <circle cx="0" cy="0" r="120" fill="none" stroke="#10b981" stroke-width="1.8" stroke-dasharray="4 3"/>
    <text x="95" y="-85" fill="#10b981" font-size="10" font-weight="700">n=3 (M)</text>

    <!-- Electron in Orbit -->
    <circle cx="-50" cy="0" r="6" fill="#38bdf8"/>
    <circle cx="60" cy="60" r="6" fill="#a855f7"/>

    <!-- Quantum Jump (n=3 to n=2) -->
    <path d="M 0 -120 L 0 -85" stroke="#f43f5e" stroke-width="2.5" stroke-dasharray="3 2"/>
    <circle cx="0" cy="-85" r="5" fill="#f43f5e"/>

    <!-- Emitted Photon Wave (hf) -->
    <path d="M 0 -85 Q 20 -75 40 -90 T 80 -80" fill="none" stroke="#fbbf24" stroke-width="2.5" marker-end="url(#arr-photon)"/>
    <text x="90" y="-85" fill="#fbbf24" font-size="10" font-weight="800">Photon Emitted (ΔE = hν)</text>
  </g>

  <!-- Formula Banner -->
  <rect x="25" y="310" width="470" height="32" rx="6" fill="#1e293b"/>
  <text x="260" y="328" text-anchor="middle" fill="#38bdf8" font-size="11" font-weight="700">Bohr Postulate: ΔE = E₂ - E₁ = h·c / λ | Angular Momentum L = n·ħ</text>
</svg>"""
        return {
            "topic": topic,
            "title": "Bohr Model: Quantized Energy Levels & Spectral Transitions",
            "formula": "Energy Transition: ΔE = E₂ - E₁ = h·ν = h·c / λ",
            "description": "Electrons revolve only in discrete, non-radiating orbits characterized by quantized angular momentum L = n·ħ. When an electron drops from an outer orbit to an inner one, it emits a photon with energy equal to the difference.",
            "svg": svg,
        }

    # 10. GENERAL / DYNAMIC PROCESS FOR ANY OTHER TOPIC
    else:
        # Create a clean, multi-component schematic tailored to the topic name
        svg = f"""<svg viewBox="0 0 520 360" width="100%" height="100%" xmlns="http://www.w3.org/2000/svg">
  <defs>
    <marker id="arr-main" viewBox="0 0 10 10" refX="5" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse">
      <path d="M 0 0 L 10 5 L 0 10 z" fill="#38bdf8"/>
    </marker>
  </defs>
  <rect x="10" y="10" width="500" height="340" rx="14" fill="#060911" stroke="#1e293b" stroke-width="2"/>
  
  <text x="30" y="45" fill="#38bdf8" font-size="16" font-weight="800">Scientific System: {clean_topic}</text>
  <text x="30" y="65" fill="#94a3b8" font-size="11">Structural and mechanical workflow diagram</text>

  <!-- Input Chamber -->
  <g transform="translate(90, 160)">
    <rect x="-60" y="-45" width="120" height="90" rx="10" fill="#0f172a" stroke="#38bdf8" stroke-width="2"/>
    <text x="0" y="-15" text-anchor="middle" fill="#38bdf8" font-size="11" font-weight="700">INPUT STAGE</text>
    <text x="0" y="10" text-anchor="middle" fill="#f8fafc" font-size="13" font-weight="800">Driving Force</text>
    <text x="0" y="28" text-anchor="middle" fill="#94a3b8" font-size="10">Applied Energy</text>
  </g>

  <!-- Arrow 1 -->
  <line x1="155" y1="160" x2="195" y2="160" stroke="#38bdf8" stroke-width="3" marker-end="url(#arr-main)"/>

  <!-- Core Transformation Engine / Mechanism -->
  <g transform="translate(260, 160)">
    <circle cx="0" cy="0" r="55" fill="#0f172a" stroke="#a855f7" stroke-width="3"/>
    <circle cx="0" cy="0" r="40" fill="none" stroke="#a855f7" stroke-width="1.5" stroke-dasharray="4 3"/>
    <text x="0" y="-12" text-anchor="middle" fill="#c084fc" font-size="11" font-weight="700">MECHANISM</text>
    <text x="0" y="8" text-anchor="middle" fill="#f8fafc" font-size="12" font-weight="800">{clean_topic[:14]}</text>
    <text x="0" y="25" text-anchor="middle" fill="#94a3b8" font-size="9">Transformation</text>
  </g>

  <!-- Arrow 2 -->
  <line x1="320" y1="160" x2="360" y2="160" stroke="#38bdf8" stroke-width="3" marker-end="url(#arr-main)"/>

  <!-- Output / Equilibrium Result -->
  <g transform="translate(425, 160)">
    <rect x="-60" y="-45" width="120" height="90" rx="10" fill="#0f172a" stroke="#10b981" stroke-width="2"/>
    <text x="0" y="-15" text-anchor="middle" fill="#10b981" font-size="11" font-weight="700">OUTPUT STAGE</text>
    <text x="0" y="10" text-anchor="middle" fill="#f8fafc" font-size="13" font-weight="800">Result / Work</text>
    <text x="0" y="28" text-anchor="middle" fill="#94a3b8" font-size="10">Equilibrium</text>
  </g>

  <!-- Bottom Principle Banner -->
  <rect x="25" y="310" width="470" height="28" rx="6" fill="#1e293b"/>
  <text x="260" y="328" text-anchor="middle" fill="#38bdf8" font-size="11" font-weight="700">Conserved System Principles for {clean_topic}</text>
</svg>"""
        return {
            "topic": topic,
            "title": f"Schematic Model: {clean_topic}",
            "formula": f"Fundamental Mechanics of {clean_topic}",
            "description": f"Process architecture diagram depicting input forces, transformation mechanisms, and output states for {clean_topic}.",
            "svg": svg,
        }


async def generate_educational_diagram(
    topic: str,
    query: str = "",
    api_key: Optional[str] = None,
) -> Dict[str, Any]:
    """
    Generates a complete visual package for ANY topic:
    1. Instantly queries procedural generator for guaranteed fast return.
    2. Queries internet for authentic Wikimedia Commons schematics and PhET 3D simulations.
    3. If topic is arbitrary and Gemini key is provided, attempts customized AI SVG with strict timeout.
    """
    key = api_key or settings.GEMINI_API_KEY

    # 1. Fetch live internet visuals concurrently (with 3.5s timeout)
    internet_task = asyncio.create_task(get_online_visual_resources(topic=topic, query=query))

    # 2. Check if we have an accurate scientific diagram
    scientific_svg = generate_accurate_scientific_svg(topic=topic, query=query)
    is_specialized = not scientific_svg.get("title", "").startswith("Schematic Model:")

    svg_result = scientific_svg

    # If it fell through to generic fallback and we have an API key, try Gemini AI with a 3.5s timeout
    if not is_specialized and key:
        try:
            client = genai.Client(api_key=key)
            prompt = (
                f"You are Teach-R's Educational Diagram Architect. "
                f"Create a high-clarity, beautiful, understandable dark-theme SVG diagram explaining: '{topic}'. "
                f"Student doubt: '{query}'.\n\n"
                f"Design Rules:\n"
                f"1. Generate a complete standalone SVG starting with <svg viewBox=\"0 0 520 360\" width=\"100%\" height=\"100%\" xmlns=\"http://www.w3.org/2000/svg\"> and ending with </svg>.\n"
                f"2. Dark-theme styling: background #060911, stroke #1e293b, accent colors #38bdf8 (cyan), #10b981 (emerald), #a855f7 (purple), #fbbf24 (amber), #f8fafc (white text).\n"
                f"3. Make it genuinely UNDERSTANDABLE and physically accurate for '{topic}'. Include force vectors, arrows, and labels.\n"
                f"4. Output ONLY valid SVG code. No markdown fences, no explanatory text outside the SVG."
            )
            response = await asyncio.wait_for(
                client.aio.models.generate_content(
                    model="gemini-3.8-flash",
                    contents=prompt,
                ),
                timeout=3.5,
            )
            cleaned = clean_svg_output(response.text or "")
            if cleaned:
                svg_result = {
                    "topic": topic,
                    "title": f"Diagram: {topic.capitalize()}",
                    "formula": f"Core Principle of {topic.capitalize()}",
                    "description": f"AI-generated educational diagram illustrating {topic}.",
                    "svg": cleaned,
                }
        except Exception as e:
            logger.debug(f"Gemini fast SVG generation skipped/timed out ({e}), using scientific composer.")

    # Await internet visual resources with a strict timeout
    try:
        internet_visuals = await asyncio.wait_for(internet_task, timeout=3.5)
    except Exception as e:
        logger.debug(f"Internet visual search timed out or failed ({e})")
        internet_visuals = {"has_internet_visual": False}

    # Merge everything into a unified visual response
    return {
        "topic": topic,
        "title": svg_result.get("title", topic.capitalize()),
        "formula": svg_result.get("formula", ""),
        "description": svg_result.get("description", ""),
        "svg": svg_result.get("svg"),
        "web_diagram_url": internet_visuals.get("web_diagram_url"),
        "interactive_simulation": internet_visuals.get("interactive_simulation"),
        "has_internet_visual": internet_visuals.get("has_internet_visual", False),
        "summary": internet_visuals.get("summary", ""),
        "source": internet_visuals.get("source"),
    }
