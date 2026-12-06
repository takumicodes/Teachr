"""WebSocket router for live bidirectional audio streaming and barge-in."""

import json
import logging
from typing import Optional
from fastapi import APIRouter, WebSocket, Query
from starlette.websockets import WebSocketDisconnect, WebSocketDisconnected

from app.config import settings
from app.core.audio_utils import base64_to_pcm
from app.core.gemini_live import GeminiLiveSession
from app.core.mock_live import MockLiveSession

logger = logging.getLogger("teachr.live_ws")
router = APIRouter(tags=["WebSocket"])


@router.websocket("/ws/live")
async def live_audio_websocket(
    websocket: WebSocket,
    voice: Optional[str] = Query(None, description="Voice mode name (e.g. Puck, Charon, Aoede, Fenrir, Kore)"),
    model: Optional[str] = Query(None, description="Gemini Live model name (e.g. gemini-3.8-live)"),
    mock: Optional[bool] = Query(False, description="Force mock session for testing"),
):
    """
    Bidirectional WebSocket endpoint for Gemini Live 3.8 interactive tutoring.
    
    Supported Inbound Messages:
      - Binary: Raw 16-bit 16kHz PCM audio bytes from microphone.
      - JSON:
        * {"type": "audio", "data": "<base64 PCM 16kHz>"}
        * {"type": "text", "text": "Student's question"}
        * {"type": "interrupt"} (manual barge-in)
        * {"type": "ping"}
    
    Supported Outbound Messages:
      - {"type": "session_started", "session_id": ..., "model": ..., "voice": ...}
      - {"type": "audio", "data": "<base64 PCM 24kHz>", "mimeType": "audio/pcm;rate=24000"}
      - {"type": "interrupted", "reason": "barge_in", "message": ...}
      - {"type": "user_transcript", "text": ..., "finished": ...}
      - {"type": "model_transcript", "text": ..., "finished": ...}
      - {"type": "turn_complete"}
      - {"type": "pong"}
      - {"type": "error", "message": ...}
    """
    await websocket.accept()
    selected_voice = voice or settings.DEFAULT_VOICE
    selected_model = model or settings.GEMINI_LIVE_MODEL

    logger.info(
        f"WebSocket client connected. Voice: {selected_voice}, Model: {selected_model}, Mock: {mock}"
    )

    async def send_to_client(payload: dict):
        """Helper to send JSON to the connected client."""
        try:
            await websocket.send_text(json.dumps(payload))
        except Exception as e:
            logger.debug(f"Failed to send to client websocket: {e}")

    # Create live session
    if mock:
        session = MockLiveSession(
            voice_name=selected_voice,
            model=selected_model,
            on_message=send_to_client,
        )
    else:
        session = GeminiLiveSession(
            voice_name=selected_voice,
            model=selected_model,
            on_message=send_to_client,
        )

    try:
        await session.connect()

        # Inbound message processing loop
        while True:
            ws_message = await websocket.receive()

            # Case 1: Binary audio frame (streaming PCM directly)
            if "bytes" in ws_message and ws_message["bytes"]:
                raw_pcm = ws_message["bytes"]
                await session.send_audio_chunk(raw_pcm)

            # Case 2: JSON text frame
            elif "text" in ws_message and ws_message["text"]:
                raw_text = ws_message["text"].strip()
                if not raw_text:
                    continue

                try:
                    payload = json.loads(raw_text)
                except json.JSONDecodeError:
                    # Treat raw text string as user question
                    payload = {"type": "text", "text": raw_text}

                msg_type = payload.get("type", "text")

                if msg_type == "audio":
                    # Base64 encoded audio chunk
                    b64_data = payload.get("data", "")
                    if b64_data:
                        pcm_bytes = base64_to_pcm(b64_data)
                        await session.send_audio_chunk(pcm_bytes)

                elif msg_type == "text":
                    # Text prompt / question
                    question = payload.get("text", "").strip()
                    if question:
                        await session.send_text_prompt(question)

                elif msg_type == "interrupt":
                    # Student Barge-In interruption signal
                    reason = payload.get("reason", "client_interrupt")
                    await session.interrupt(reason=reason)

                elif msg_type == "ping":
                    await send_to_client({"type": "pong"})

                else:
                    logger.warning(f"Unknown message type received: {msg_type}")

    except (WebSocketDisconnect, WebSocketDisconnected):
        logger.info("WebSocket client disconnected.")
    except Exception as e:
        logger.error(f"WebSocket session error: {e}", exc_info=True)
        try:
            await send_to_client({"type": "error", "message": str(e)})
        except Exception:
            pass
    finally:
        await session.close()

