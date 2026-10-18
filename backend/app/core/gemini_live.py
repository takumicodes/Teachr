"""Gemini Live 3.8 bidirectional streaming session manager with barge-in support."""

import asyncio
import logging
from typing import Callable, Awaitable, Optional, Dict, Any, Union
from google import genai
from google.genai import types

from app.config import settings
from app.core.audio_utils import pcm_to_base64
from app.core.diagram_utils import extract_diagram_cue
from app.core.mock_live import MockLiveSession

logger = logging.getLogger("teachr.gemini_live")


class GeminiLiveSession:
    """
    Manages a live bidirectional audio WebSocket connection to Gemini Live 3.8.
    Supports real-time speech input (PCM 16kHz), live TTS streaming (PCM 24kHz),
    speech-to-text transcriptions, and instant barge-in interruption.
    """

    def __init__(
        self,
        api_key: Optional[str] = None,
        voice_name: Optional[str] = None,
        model: Optional[str] = None,
        system_instruction: Optional[str] = None,
        on_message: Optional[Callable[[Dict[str, Any]], Awaitable[None]]] = None,
    ):
        self.api_key = api_key or settings.GEMINI_API_KEY
        self.voice_name = voice_name or settings.DEFAULT_VOICE
        self.model = model or settings.GEMINI_LIVE_MODEL
        self.system_instruction = system_instruction or settings.TEACHER_SYSTEM_INSTRUCTION
        self.on_message = on_message

        self.client: Optional[genai.Client] = None
        self.session: Optional[Any] = None
        self.is_connected = False
        self.is_running = False

        self._receive_task: Optional[asyncio.Task] = None
        self._fallback_session: Optional[MockLiveSession] = None
        self._lock = asyncio.Lock()
        self._accumulated_model_transcript: str = ""
        self._active_diagram_topic: Optional[str] = None
        self._last_context_topic: Optional[str] = None

    async def connect(self):
        """Establishes connection to Gemini Live API or falls back to mock if key is missing."""
        if not self.api_key:
            if settings.ALLOW_MOCK_FALLBACK:
                logger.warning(
                    "No GEMINI_API_KEY provided. Initializing fallback MockLiveSession for testing."
                )
                self._fallback_session = MockLiveSession(
                    voice_name=self.voice_name,
                    model=self.model,
                    on_message=self.on_message,
                )
                await self._fallback_session.connect()
                self.is_connected = True
                return
            else:
                raise ValueError(
                    "GEMINI_API_KEY is not configured and ALLOW_MOCK_FALLBACK is disabled."
                )

        try:
            self.client = genai.Client(api_key=self.api_key)

            # Build LiveConnectConfig with audio modality, voice config, and dual transcriptions
            live_config = types.LiveConnectConfig(
                response_modalities=[types.Modality.AUDIO],
                speech_config=types.SpeechConfig(
                    voice_config=types.VoiceConfig(
                        prebuilt_voice_config=types.PrebuiltVoiceConfig(
                            voice_name=self.voice_name
                        )
                    )
                ),
                system_instruction=types.Content(
                    parts=[types.Part.from_text(text=self.system_instruction)]
                ),
                input_audio_transcription=types.AudioTranscriptionConfig(),
                output_audio_transcription=types.AudioTranscriptionConfig(),
            )

            # Try connecting with preferred model
            logger.info(
                f"Connecting to Gemini Live with model='{self.model}', voice='{self.voice_name}'..."
            )
            
            # Initiate async connection context
            # We connect and keep session active for bidirectional streaming
            self._session_context = self.client.aio.live.connect(
                model=self.model,
                config=live_config,
            )
            self.session = await self._session_context.__aenter__()

            self.is_connected = True
            self.is_running = True

            session_id = getattr(self.session, "session_id", "live-session-001")
            logger.info(f"Connected successfully to Gemini Live (Session: {session_id})")

            if self.on_message:
                await self.on_message({
                    "type": "session_started",
                    "session_id": str(session_id),
                    "model": self.model,
                    "voice": self.voice_name,
                    "mock": False,
                })

            # Start background receive task
            self._receive_task = asyncio.create_task(self._receive_loop())

        except Exception as e:
            logger.error(f"Failed to connect to Gemini Live ({self.model}): {e}")
            if settings.ALLOW_MOCK_FALLBACK:
                logger.warning("Failing over to MockLiveSession...")
                self._fallback_session = MockLiveSession(
                    voice_name=self.voice_name,
                    model=self.model,
                    on_message=self.on_message,
                )
                await self._fallback_session.connect()
                self.is_connected = True
            else:
                raise

    async def _receive_loop(self):
        """Continuously listens for server messages from Gemini Live."""
        try:
            while self.is_running and self.session:
                async for message in self.session.receive():
                    if not self.is_running:
                        break
                    await self._handle_gemini_message(message)
        except asyncio.CancelledError:
            logger.debug("Gemini Live receive task cancelled.")
        except Exception as e:
            logger.error(f"Error in Gemini Live receive loop: {e}", exc_info=True)
            if self.on_message and self.is_running:
                await self.on_message({
                    "type": "error",
                    "message": f"Gemini Live stream error: {str(e)}",
                })
        finally:
            self.is_running = False

    async def _handle_gemini_message(self, message: types.LiveServerMessage):
        """Process incoming message from Gemini Live."""
        if not self.on_message:
            return

        server_content = message.server_content
        if not server_content:
            return

        # 1. BARGE-IN INTERRUPTION SIGNAL
        # Gemini emits interrupted=True when user speech is detected mid-response
        if server_content.interrupted:
            logger.info("Barge-in signal detected from Gemini Live!")
            self._accumulated_model_transcript = ""
            await self.on_message({
                "type": "interrupted",
                "reason": "barge_in",
                "message": "Model speech was interrupted by user voice",
            })
            return

        # 2. USER SPEECH RECOGNITION (Input Audio Transcription)
        if server_content.input_transcription:
            text = server_content.input_transcription.text or ""
            finished = getattr(server_content.input_transcription, "finished", False)
            if text.strip():
                await self.on_message({
                    "type": "user_transcript",
                    "text": text,
                    "finished": finished,
                })
                # Check if student's voice input asks for a diagram (non-blocking)
                self.schedule_diagram_check(text)

        # 3. INTERIM USER TRANSCRIPTION (Real-time interim recognition)
        if hasattr(server_content, "interim_input_transcription") and server_content.interim_input_transcription:
            interim_text = getattr(server_content.interim_input_transcription, "text", "")
            if interim_text:
                await self.on_message({
                    "type": "user_transcript",
                    "text": interim_text,
                    "finished": False,
                    "interim": True,
                })

        # 4. MODEL SPOKEN AUDIO (Model Turn Parts)
        if server_content.model_turn and server_content.model_turn.parts:
            for part in server_content.model_turn.parts:
                # Check for audio PCM data
                if part.inline_data and part.inline_data.data:
                    pcm_bytes = part.inline_data.data
                    mime_type = part.inline_data.mime_type or "audio/pcm;rate=24000"
                    await self.on_message({
                        "type": "audio",
                        "data": pcm_to_base64(pcm_bytes),
                        "mimeType": mime_type,
                    })

                # Check for any text chunks in the turn
                if part.text:
                    await self.on_message({
                        "type": "model_text_chunk",
                        "text": part.text,
                    })
                    self.schedule_diagram_check(part.text)

        # 5. MODEL SPEECH RECOGNITION (Output Audio Transcription)
        if server_content.output_transcription:
            delta = server_content.output_transcription.text or ""
            finished = getattr(server_content.output_transcription, "finished", False)
            if delta.strip():
                # Accumulate complete spoken text across turn
                self._accumulated_model_transcript += delta
                full_text = self._accumulated_model_transcript

                # Check for visual diagram cues in the accumulated text (non-blocking)
                self.schedule_diagram_check(full_text)

                await self.on_message({
                    "type": "model_transcript",
                    "delta": delta,
                    "text": full_text,
                    "finished": finished,
                })


        # 6. TURN COMPLETE
        if server_content.turn_complete:
            self._accumulated_model_transcript = ""
            await self.on_message({
                "type": "turn_complete",
            })


    async def ensure_connected(self):
        """Ensures the live session is connected and active; reconnects if connection dropped."""
        if not self.is_running or not self.session:
            logger.info("Gemini Live session dropped or inactive; auto-reconnecting...")
            await self.connect()

    async def send_audio_chunk(self, pcm_bytes: bytes):
        """Send a chunk of raw 16kHz PCM audio from the user's mic to Gemini."""
        if self._fallback_session:
            await self._fallback_session.send_audio_chunk(pcm_bytes)
            return

        if not self.session or not self.is_running:
            return

        try:
            # Stream audio chunk to Gemini Live realtime input
            await self.session.send_realtime_input(
                audio=types.Blob(
                    mime_type=f"audio/pcm;rate={settings.INPUT_SAMPLE_RATE}",
                    data=pcm_bytes,
                )
            )
        except Exception as e:
            logger.error(f"Error streaming audio to Gemini Live: {e}")

    async def send_text_prompt(self, text: str):
        """Send a text prompt or question to Gemini Live immediately without blocking."""
        if self._fallback_session:
            await self._fallback_session.send_text_prompt(text)
            return

        try:
            if not self.session or not self.is_running:
                await self.ensure_connected()

            logger.info(f"Sending text prompt to Gemini Live: {text}")
            # Immediately send prompt to Gemini Live (zero latency)
            await self.session.send(input=text, end_of_turn=True)

            # Schedule visual diagram generation concurrently in background
            self.schedule_diagram_check(text)
        except Exception as e:
            logger.error(f"Error sending text prompt to Gemini Live: {e}")
            if self.on_message:
                await self.on_message({
                    "type": "error",
                    "message": f"Failed to send question: {e}",
                })

    def schedule_diagram_check(self, text: str):
        """Dispatches non-blocking diagram generation into background task."""
        if not text or not self.on_message:
            return
        asyncio.create_task(self._emit_diagram_if_needed(text))

    async def _emit_diagram_if_needed(self, text: str):
        """Checks text for diagram requests and generates SVG dynamically for ANY topic."""
        try:
            diagram_info = extract_diagram_cue(text, last_topic=self._last_context_topic)
            if diagram_info:
                topic = diagram_info.get("topic")
                self._last_context_topic = topic

                if topic != self._active_diagram_topic:
                    self._active_diagram_topic = topic
                    logger.info(f"Generating dynamic diagram for topic: '{topic}'")

                    from app.core.diagram_generator import generate_educational_diagram

                    # Generate dynamic visual package for this topic
                    diagram_data = await generate_educational_diagram(
                        topic=topic,
                        query=text,
                        api_key=self.api_key,
                    )

                    await self.on_message({
                        "type": "render_diagram",
                        "topic": topic,
                        "title": diagram_data.get("title", diagram_info.get("title")),
                        "formula": diagram_data.get("formula", diagram_info.get("formula")),
                        "description": diagram_data.get("description", diagram_info.get("description")),
                        "svg": diagram_data.get("svg"),
                        "web_diagram_url": diagram_data.get("web_diagram_url"),
                        "interactive_simulation": diagram_data.get("interactive_simulation"),
                        "has_internet_visual": diagram_data.get("has_internet_visual", False),
                        "summary": diagram_data.get("summary", ""),
                        "source": diagram_data.get("source"),
                    })
        except Exception as e:
            logger.warning(f"Background diagram generation error: {e}")




    async def interrupt(self, reason: str = "client_interrupted"):
        """Handle client-initiated interruption / barge-in."""
        if self._fallback_session:
            await self._fallback_session.interrupt(reason)
            return

        logger.info(f"Client triggered interruption ({reason})")
        if self.on_message:
            await self.on_message({
                "type": "interrupted",
                "reason": reason,
                "message": "Interrupted by client",
            })

    async def close(self):
        """Cleanly close live connection."""
        self.is_running = False
        self.is_connected = False

        if self._fallback_session:
            await self._fallback_session.close()
            self._fallback_session = None

        if self._receive_task and not self._receive_task.done():
            self._receive_task.cancel()
            try:
                await self._receive_task
            except asyncio.CancelledError:
                pass

        if self.session and hasattr(self, "_session_context"):
            try:
                await self._session_context.__aexit__(None, None, None)
            except Exception as e:
                logger.debug(f"Error closing Gemini Live context: {e}")
            self.session = None

        logger.info("Gemini Live session closed.")
