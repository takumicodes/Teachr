"""Audio utilities for processing, encoding, and streaming raw PCM audio."""

import base64
import io
import math
import struct
from typing import Optional, Union
import numpy as np


def base64_to_pcm(data_b64: str) -> bytes:
    """Decode base64 string to raw PCM bytes."""
    return base64.b64decode(data_b64)


def pcm_to_base64(pcm_data: bytes) -> str:
    """Encode raw PCM bytes to base64 string."""
    return base64.b64encode(pcm_data).decode("utf-8")


def calculate_pcm_rms(pcm_data: bytes) -> float:
    """
    Calculate the Root Mean Square (RMS) volume level of 16-bit PCM audio.
    Returns a value between 0.0 and 1.0.
    """
    if not pcm_data or len(pcm_data) < 2:
        return 0.0

    count = len(pcm_data) // 2
    format_str = f"<{count}h"
    try:
        samples = struct.unpack(format_str, pcm_data[: count * 2])
    except struct.error:
        return 0.0

    sum_squares = sum(s * s for s in samples)
    mean_square = sum_squares / count
    rms = math.sqrt(mean_square)
    # 16-bit max is 32767
    normalized = min(1.0, rms / 32768.0)
    return normalized


def pcm_to_wav(
    pcm_data: bytes,
    sample_rate: int = 24000,
    channels: int = 1,
    bits_per_sample: int = 16,
) -> bytes:
    """
    Wraps raw PCM audio bytes with a standard RIFF/WAV header.
    Useful for browsers or audio elements that require a WAV container.
    """
    byte_rate = sample_rate * channels * (bits_per_sample // 8)
    block_align = channels * (bits_per_sample // 8)
    data_size = len(pcm_data)
    chunk_size = 36 + data_size

    header = io.BytesIO()
    # RIFF chunk descriptor
    header.write(b"RIFF")
    header.write(struct.pack("<I", chunk_size))
    header.write(b"WAVE")
    # fmt sub-chunk
    header.write(b"fmt ")
    header.write(struct.pack("<I", 16))  # Subchunk1Size for PCM
    header.write(struct.pack("<H", 1))  # AudioFormat 1 = PCM
    header.write(struct.pack("<H", channels))
    header.write(struct.pack("<I", sample_rate))
    header.write(struct.pack("<I", byte_rate))
    header.write(struct.pack("<H", block_align))
    header.write(struct.pack("<H", bits_per_sample))
    # data sub-chunk
    header.write(b"data")
    header.write(struct.pack("<I", data_size))
    header.write(pcm_data)

    return header.getvalue()


def resample_pcm(
    pcm_data: bytes,
    orig_sr: int,
    target_sr: int,
) -> bytes:
    """
    Resample 16-bit linear PCM audio from orig_sr to target_sr using numpy linear interpolation.
    """
    if orig_sr == target_sr or not pcm_data:
        return pcm_data

    samples = np.frombuffer(pcm_data, dtype=np.int16)
    if len(samples) == 0:
        return pcm_data

    duration = len(samples) / orig_sr
    num_target_samples = int(duration * target_sr)
    if num_target_samples == 0:
        return b""

    orig_indices = np.linspace(0, len(samples) - 1, num=len(samples))
    target_indices = np.linspace(0, len(samples) - 1, num=num_target_samples)

    resampled = np.interp(target_indices, orig_indices, samples).astype(np.int16)
    return resampled.tobytes()


def generate_tone_pcm(
    frequency: float = 440.0,
    duration_sec: float = 0.5,
    sample_rate: int = 24000,
    amplitude: float = 0.4,
) -> bytes:
    """
    Generates a simple sine wave tone in 16-bit PCM for testing and mock audio playback.
    """
    total_samples = int(sample_rate * duration_sec)
    t = np.linspace(0, duration_sec, total_samples, endpoint=False)
    # Apply fade in and fade out envelope to avoid click artifacts
    envelope = np.ones(total_samples)
    fade_len = int(sample_rate * 0.05)
    if fade_len > 0 and total_samples > 2 * fade_len:
        envelope[:fade_len] = np.linspace(0, 1, fade_len)
        envelope[-fade_len:] = np.linspace(1, 0, fade_len)

    waveform = amplitude * np.sin(2 * np.pi * frequency * t) * envelope
    pcm_samples = (waveform * 32767).astype(np.int16)
    return pcm_samples.tobytes()
