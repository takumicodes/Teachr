"""Tests for application configuration."""

import pytest
from app.config import settings


def test_settings_loaded():
    assert settings.GEMINI_LIVE_MODEL == "gemini-3.8-live"
    assert settings.DEFAULT_VOICE == "Puck"
    assert settings.INPUT_SAMPLE_RATE == 16000
    assert settings.OUTPUT_SAMPLE_RATE == 24000
    assert "Teach-R" in settings.TEACHER_SYSTEM_INSTRUCTION


def test_voice_profiles():
    voices = settings.SUPPORTED_VOICES
    assert "Puck" in voices
    assert "Charon" in voices
    assert "Aoede" in voices
    assert "Fenrir" in voices
    assert "Kore" in voices

    assert voices["Puck"]["recommended"] is True
    assert "tone" in voices["Puck"]


def test_supported_models():
    models = settings.SUPPORTED_MODELS
    assert "gemini-3.8-live" in models
