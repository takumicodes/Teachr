"""Integration tests for live WebSocket connection, audio streaming, and barge-in."""

import json
import pytest
from fastapi.testclient import TestClient
from app.main import app
from app.core.audio_utils import generate_tone_pcm, pcm_to_base64

client = TestClient(app)


def test_websocket_connection_and_barge_in():
    """
    Test complete WebSocket life cycle:
    1. Connect to /ws/live with mock=True
    2. Receive session_started
    3. Trigger explicit barge-in interrupt while AI is speaking
    4. Verify interrupted event received
    5. Send user question
    6. Verify model response received
    """
    with client.websocket_connect("/ws/live?voice=Puck&mock=true") as ws:
        # 1. First message should be session_started
        first_msg = ws.receive_json()
        assert first_msg["type"] == "session_started"
        assert first_msg["voice"] == "Puck"

        # 2. Trigger Student Barge-In interruption while welcome greeting is playing!
        ws.send_json({"type": "interrupt", "reason": "student_barge_in"})

        # 3. Read messages until interrupted event is received
        interrupted_found = False
        for _ in range(15):
            event = ws.receive_json()
            if event.get("type") == "interrupted":
                interrupted_found = True
                assert event.get("reason") in ("student_barge_in", "barge_in")
                break
        assert interrupted_found, "Expected interrupted event upon barge-in"

        # 4. Now send student question
        ws.send_json({"type": "text", "text": "Explain photosynthesis"})

        # 5. Receive answer stream (user_transcript, 3d_cue, model_transcript, or audio)
        types_received = set()
        for _ in range(10):
            msg = ws.receive_json()
            types_received.add(msg.get("type"))
            if "audio" in types_received and "user_transcript" in types_received:
                break

        assert "user_transcript" in types_received
        assert "audio" in types_received or "model_transcript" in types_received


def test_websocket_ping_pong():
    with client.websocket_connect("/ws/live?mock=true") as ws:
        # Consume session_started
        ws.receive_json()

        # Send ping
        ws.send_json({"type": "ping"})

        # Read until pong is received (skipping any greeting chunks)
        pong_received = False
        for _ in range(10):
            msg = ws.receive_json()
            if msg.get("type") == "pong":
                pong_received = True
                break
        assert pong_received, "Expected pong response"
