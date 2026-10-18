"""REST API endpoints for Teach-R."""

from fastapi import APIRouter
from app.config import settings

router = APIRouter(prefix="/api", tags=["API"])


@router.get("/health")
async def health_check():
    """Health check endpoint indicating service status and Gemini API key readiness."""
    has_api_key = bool(settings.GEMINI_API_KEY)
    return {
        "status": "online",
        "service": "Teach-R Backend",
        "version": "1.0.0",
        "gemini_api_key_configured": has_api_key,
        "active_model": settings.GEMINI_LIVE_MODEL,
        "default_voice": settings.DEFAULT_VOICE,
        "mock_fallback_enabled": settings.ALLOW_MOCK_FALLBACK,
    }


@router.get("/voices")
async def get_voices():
    """Returns available voice modes for Gemini Live TTS."""
    return {
        "default": settings.DEFAULT_VOICE,
        "voices": settings.SUPPORTED_VOICES,
    }


@router.get("/models")
async def get_models():
    """Returns list of supported Gemini Live models."""
    return {
        "default": settings.GEMINI_LIVE_MODEL,
        "models": settings.SUPPORTED_MODELS,
    }


@router.get("/config")
async def get_config():
    """Returns general runtime configuration (safe fields only)."""
    return {
        "model": settings.GEMINI_LIVE_MODEL,
        "default_voice": settings.DEFAULT_VOICE,
        "input_sample_rate": settings.INPUT_SAMPLE_RATE,
        "output_sample_rate": settings.OUTPUT_SAMPLE_RATE,
        "channels": settings.CHANNELS,
        "bytes_per_sample": settings.BYTES_PER_SAMPLE,
        "allow_mock_fallback": settings.ALLOW_MOCK_FALLBACK,
    }


@router.get("/diagram")
async def get_dynamic_diagram(topic: str, query: str = ""):
    """Generates an educational SVG diagram dynamically for ANY topic."""
    from app.core.diagram_generator import generate_educational_diagram

    diagram_data = await generate_educational_diagram(topic=topic, query=query)
    return diagram_data

