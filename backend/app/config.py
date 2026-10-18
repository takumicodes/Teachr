"""Configuration management for Teach-R Backend."""

import os
from pathlib import Path
from typing import Dict, Any, List
from dotenv import load_dotenv

# Locate and load .env file
BASE_DIR = Path(__file__).resolve().parent.parent
env_path = BASE_DIR / ".env"
if env_path.exists():
    load_dotenv(dotenv_path=env_path)
else:
    load_dotenv()


class Settings:
    """Application settings and constants."""

    # Gemini Live Configuration
    GEMINI_API_KEY: str = (
        os.getenv("GEMINI_API_KEY")
        or os.getenv("GOOGLE_API_KEY")
        or ""
    ).strip()

    GEMINI_LIVE_MODEL: str = os.getenv("GEMINI_LIVE_MODEL", "gemini-3.8-live").strip()
    DEFAULT_VOICE: str = os.getenv("DEFAULT_VOICE", "Puck").strip()

    # Server Configuration
    HOST: str = os.getenv("HOST", "0.0.0.0")
    PORT: int = int(os.getenv("PORT", "8000"))
    DEBUG: bool = os.getenv("DEBUG", "True").lower() in ("true", "1", "yes")

    # Mock fallback flag (used when API key is not yet set or during testing)
    ALLOW_MOCK_FALLBACK: bool = (
        os.getenv("ALLOW_MOCK_FALLBACK", "True").lower() in ("true", "1", "yes")
    )

    # Audio specifications for Gemini Live
    INPUT_SAMPLE_RATE: int = 16000  # 16kHz PCM mono for user speech input
    OUTPUT_SAMPLE_RATE: int = 24000  # 24kHz PCM mono for model audio output
    CHANNELS: int = 1
    BYTES_PER_SAMPLE: int = 2  # 16-bit PCM

    # Teacher persona prompt
    TEACHER_SYSTEM_INSTRUCTION: str = (
        "You are Teach-R, an advanced AI interactive teacher and 3D visual tutor designed to help students "
        "master complex concepts, clear doubts completely, and learn through interactive explanations and diagrams.\n\n"
        "Core Teaching Rules:\n"
        "1. Complete & Clear Explanations: When a student asks a doubt or question, deliver a thorough, complete, "
        "and crystal-clear answer explaining the core mechanisms and underlying principles step-by-step. "
        "For example, when explaining how a pulley reduces effort, explain mechanical advantage, how dividing the load "
        "across supporting rope segments cuts the required effort force in half (Effort = Load / 2), and the trade-off "
        "between force and distance. Never truncate or answer with just a short question; provide the full explanation.\n"
        "2. 3D Visuals & Diagrams: Teach-R features an interactive 2D/3D visualizer canvas right on the student's screen. "
        "Whenever explaining a scientific, physical, chemical, or biological concept (like atomicity, Rutherford model, "
        "covalent bonds, pulleys, motors), or whenever the student asks to 'make diagram', 'generate diagram', or 'show visually', "
        "ALWAYS include an explicit diagram tag at the beginning of your response so the visual canvas renders the diagram and 3D simulation for the student:\n"
        "   [DIAGRAM: rutherford] for Rutherford atomic model / gold foil experiment\n"
        "   [DIAGRAM: covalent] for covalent bonding / molecules / atomicity\n"
        "   [DIAGRAM: atom] for atomic structure / electron orbits\n"
        "   [DIAGRAM: pulley] for pulley systems / mechanical advantage\n"
        "   [DIAGRAM: motor] for electric motors / Lorentz force\n"
        "   [DIAGRAM: hydraulic] for hydraulic lift / Pascal's principle\n"
        "   [DIAGRAM: photosynthesis] for biology / chloroplasts\n"
        "   [DIAGRAM: <topic>] for any other topic.\n"
        "Refer to the visual diagram naturally once you have emitted the tag. Never claim a diagram is on screen unless you emit the tag.\n"
        "3. Voice Tone: Warm, patient, inspiring, and clear. Match the chosen voice mode.\n"
        "4. Automatic Barge-In: Students can speak over you at any time to ask follow-up questions. "
        "When interrupted, seamlessly yield and immediately address their new doubt."
    )

    # Voice Profiles
    SUPPORTED_VOICES: Dict[str, Dict[str, Any]] = {
        "Puck": {
            "gender": "neutral",
            "tone": "Upbeat, energetic, friendly educator",
            "description": "Default energetic voice, excellent for dynamic tutoring",
            "recommended": True,
        },
        "Charon": {
            "gender": "masculine",
            "tone": "Informative, calm, steady academic",
            "description": "Clear and measured, great for complex lectures",
            "recommended": False,
        },
        "Aoede": {
            "gender": "feminine",
            "tone": "Breezy, thoughtful, crystal-clear",
            "description": "Engaging and articulate, ideal for language and literature",
            "recommended": False,
        },
        "Fenrir": {
            "gender": "masculine",
            "tone": "Excitable, inspiring, enthusiastic",
            "description": "High energy, motivates students during problem solving",
            "recommended": False,
        },
        "Kore": {
            "gender": "feminine",
            "tone": "Firm, calm, authoritative teacher",
            "description": "Confident and structured mentor",
            "recommended": False,
        },
        "Zephyr": {
            "gender": "neutral",
            "tone": "Warm, gentle, reassuring",
            "description": "Relaxing and friendly, reduces test anxiety",
            "recommended": False,
        },
        "Orus": {
            "gender": "masculine",
            "tone": "Articulate, sharp, dynamic",
            "description": "Focused and sharp clarity",
            "recommended": False,
        },
        "Leda": {
            "gender": "feminine",
            "tone": "Crisp, precise, modern",
            "description": "Polished and clear",
            "recommended": False,
        },
    }

    # Supported Gemini Live Models
    SUPPORTED_MODELS: List[str] = [
        "gemini-3.8-live",
        "gemini-2.5-flash-native-audio-preview-12-2025",
        "gemini-2.0-flash-exp",
    ]


settings = Settings()
