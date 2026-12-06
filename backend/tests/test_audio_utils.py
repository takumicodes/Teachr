"""Unit tests for audio processing and conversion utilities."""

import pytest
import numpy as np
from app.core.audio_utils import (
    base64_to_pcm,
    pcm_to_base64,
    calculate_pcm_rms,
    pcm_to_wav,
    resample_pcm,
    generate_tone_pcm,
)


def test_base64_pcm_roundtrip():
    original = b"\x00\x01\x02\x03\x04\x05\xff\xfe"
    b64 = pcm_to_base64(original)
    decoded = base64_to_pcm(b64)
    assert decoded == original


def test_calculate_pcm_rms():
    # Silence
    silence = b"\x00\x00" * 100
    rms_silence = calculate_pcm_rms(silence)
    assert rms_silence == 0.0

    # Max volume
    max_pcm = (np.ones(100, dtype=np.int16) * 32767).tobytes()
    rms_max = calculate_pcm_rms(max_pcm)
    assert rms_max > 0.99


def test_pcm_to_wav():
    pcm_data = generate_tone_pcm(frequency=440.0, duration_sec=0.1, sample_rate=24000)
    wav_bytes = pcm_to_wav(pcm_data, sample_rate=24000, channels=1, bits_per_sample=16)

    # Check WAV header RIFF marker
    assert wav_bytes[:4] == b"RIFF"
    assert wav_bytes[8:12] == b"WAVE"
    assert wav_bytes[12:16] == b"fmt "
    assert len(wav_bytes) == len(pcm_data) + 44


def test_resample_pcm():
    pcm_16k = generate_tone_pcm(frequency=440.0, duration_sec=0.1, sample_rate=16000)
    pcm_24k = resample_pcm(pcm_16k, orig_sr=16000, target_sr=24000)

    # Ratio of sample sizes should match 24k / 16k = 1.5
    num_samples_16k = len(pcm_16k) // 2
    num_samples_24k = len(pcm_24k) // 2
    assert abs(num_samples_24k / num_samples_16k - 1.5) < 0.05
