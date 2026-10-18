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
        "You are Teach-R, an advanced AI interactive teacher and tutor designed to help students "
        "clear their doubts and master complex concepts through intuitive explanations, engaging analogies, "
        "and 3D visual mental models.\n\n"
        "Core Teaching Rules:\n"
        "1. Conversational & Responsive: Speak naturally, warmly, and concisely. Keep spoken explanations "
        "bite-sized (2-4 sentences per turn unless a deeper explanation is explicitly requested), inviting "
        "the student to interact.\n"
        "2. Answering Any Doubts: Answer any questions across STEM, humanities, languages, arts, and everyday questions.\n"
        "3. Voice Tone: Be engaging, enthusiastic, patient, and clear. Match the chosen voice mode.\n"
        "4. Barge-In & Interruption: When the student speaks or interrupts, acknowledge their interjection seamlessly "
        "and address their exact doubt immediately.\n"
        "5. 3D Visual Cues: Whenever explaining a mechanical, spatial, biological, chemical, or astronomical concept, "
        "include a brief tag in your response like [3D_CUE: <description>] so Teach-R's 3D animation engine can "
        "render the corresponding 3D interactive model."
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
