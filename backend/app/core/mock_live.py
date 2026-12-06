"""Mock Gemini Live session for local testing, frontend development, and automated CI."""

import asyncio
import logging
from typing import Callable, Awaitable, Optional, Dict, Any
from app.config import settings
from app.core.audio_utils import pcm_to_base64, generate_tone_pcm

logger = logging.getLogger("teachr.mock_live")


class MockLiveSession:
    """
    Simulates a Gemini Live 3.8 bidirectional audio session.
    Provides realistic audio streaming, voice recognition, barge-in interruption,
    and 3D visual cue generation without requiring an active Gemini API key.
    """

    def __init__(
        self,
        voice_name: str = "Puck",
        model: str = "gemini-3.8-live",
        on_message: Optional[Callable[[Dict[str, Any]], Awaitable[None]]] = None,
    ):
        self.voice_name = voice_name
        self.model = model
        self.on_message = on_message
        self.is_connected = False
        self.is_speaking = False
        self._current_speech_task: Optional[asyncio.Task] = None
        self._lock = asyncio.Lock()

    async def connect(self):
        """Establish simulated live connection."""
        self.is_connected = True
        logger.info(
            f"Mock Live session connected (Simulating {self.model} with voice '{self.voice_name}')"
        )
        if self.on_message:
            await self.on_message({
                "type": "session_started",
                "session_id": "mock-session-test-001",
                "model": f"{self.model} (MOCK MODE)",
                "voice": self.voice_name,
                "mock": True,
            })
            # Welcome greeting
            await self.speak_phrase(
                f"Hello! I am Teach-R, your AI interactive tutor powered by Gemini Live 3.8. "
                f"Voice mode is set to {self.voice_name}. Feel free to ask any question or interrupt me at any time!",
                visual_cue="Teach-R holographic avatar welcome animation",
            )

    async def send_audio_chunk(self, pcm_bytes: bytes):
        """Simulate receiving audio from user mic."""
        if not self.is_connected:
            return

        # If model is currently speaking and user speaks, trigger barge-in!
        if self.is_speaking:
            logger.info("Barge-in detected via user audio stream!")
            await self.interrupt("barge_in")

    async def send_text_prompt(self, text: str):
        """Process user text prompt / doubt question."""
        if not self.is_connected:
            return

        # Barge-in if currently speaking
        if self.is_speaking:
            await self.interrupt("barge_in")

        # Simulate user speech recognition
        if self.on_message:
            await self.on_message({
                "type": "user_transcript",
                "text": text,
                "finished": True,
            })

        # Generate intelligent educational answer based on query
        lower_q = text.lower()
        if "pulley" in lower_q or "effort" in lower_q:
            answer = (
                "A pulley system reduces effort through mechanical advantage! In a movable pulley system, "
                "the load is supported by two rope segments. Because each segment supports half the total weight, "
                "the effort force you apply is cut in half: Effort = Load / 2. Take a look at the interactive pulley "
                "diagram on your screen showing the tension vectors and load distribution."
            )
            cue = "Interactive Movable Pulley System & Mechanical Advantage"
        elif "photo" in lower_q or "plant" in lower_q:
            answer = (
                "Photosynthesis is how green plants convert sunlight, water, and carbon dioxide "
                "into glucose and oxygen! Inside leaf cells, chloroplasts capture light photons to drive this reaction."
            )
            cue = "3D chloroplast thylakoid membrane animation"
        elif "gravity" in lower_q or "physics" in lower_q:
            answer = (
                "Gravity is the fundamental attractive force between masses. In General Relativity, "
                "Einstein described it as the curvature of spacetime caused by mass and energy."
            )
            cue = "3D spacetime rubber sheet curvature animation"
        elif "cell" in lower_q or "dna" in lower_q:
            answer = (
                "DNA contains the genetic blueprint of life! It forms a double-helix polymer made "
                "of four nucleotide bases: Adenine, Thymine, Guanine, and Cytosine."
            )
            cue = "3D rotating DNA double helix unzipping animation"
        elif "rutherford" in lower_q or "gold foil" in lower_q:
            answer = (
                "[DIAGRAM: rutherford] In 1911, Ernest Rutherford directed a beam of alpha particles at a thin gold foil. "
                "While most particles passed straight through empty space undeflected, a tiny fraction deflected at sharp angles "
                "or bounced backward. This groundbreaking experiment proved that the atom's mass and positive charge are concentrated "
                "in a tiny, dense central core: the atomic nucleus!"
            )
            cue = "3D Rutherford Gold Foil Alpha Particle Scattering"
        elif "covalent" in lower_q or "bond" in lower_q or "atomicity" in lower_q or "molecule" in lower_q:
            answer = (
                "[DIAGRAM: covalent] Atomicity measures the total number of atoms in a molecule! "
                "In a covalent bond, atoms share pairs of valence electrons to achieve stable full octet shells. "
                "For example, oxygen gas O2 is a diatomic molecule (atomicity = 2) with a double bond, while water H2O "
                "is a polyatomic molecule (atomicity = 3) where oxygen shares single bonds with two hydrogen atoms."
            )
            cue = "3D Covalent Molecule and Shared Electron Pairs"
        elif "atom" in lower_q or "electron" in lower_q:
            answer = (
                "[DIAGRAM: atom] An atom consists of a dense central nucleus with protons and neutrons, surrounded "
                "by an electron cloud arranged in discrete quantum energy orbitals."
            )
            cue = "3D Bohr and quantum electron orbital probability cloud animation"
        else:
            answer = (
                f"That's a fantastic question about '{text}'. In Teach-R, we break down complex concepts "
                f"step-by-step with interactive visual diagrams. What specific part would you like to explore?"
            )
            cue = "3D interactive conceptual breakdown map"

        from app.core.diagram_utils import extract_diagram_cue
        from app.core.diagram_generator import generate_educational_diagram
        diagram_info = extract_diagram_cue(text) or extract_diagram_cue(cue)
        if diagram_info and self.on_message:
            topic = diagram_info.get("topic")
            diagram_data = await generate_educational_diagram(topic=topic, query=text)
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


        await self.speak_phrase(answer, visual_cue=cue)



    async def interrupt(self, reason: str = "barge_in"):
        """Handle user interruption (barge-in)."""
        async with self._lock:
            if self._current_speech_task and not self._current_speech_task.done():
                self._current_speech_task.cancel()
                self._current_speech_task = None

            self.is_speaking = False
            logger.info(f"Model speech interrupted ({reason})")
            if self.on_message:
                await self.on_message({
                    "type": "interrupted",
                    "reason": reason,
                    "message": "AI voice speech interrupted by student barge-in",
                })

    async def speak_phrase(self, text: str, visual_cue: Optional[str] = None):
        """Simulate model speaking a response with audio chunking and live transcript."""
        # Cancel any previous speaking task
        async with self._lock:
            if self._current_speech_task and not self._current_speech_task.done():
                self._current_speech_task.cancel()

            self._current_speech_task = asyncio.create_task(
                self._stream_speech_worker(text, visual_cue)
            )

    async def _stream_speech_worker(self, text: str, visual_cue: Optional[str] = None):
        try:
            self.is_speaking = True

            # Emit 3D Visual Cue if present
            if visual_cue and self.on_message:
                await self.on_message({
                    "type": "3d_cue",
                    "description": visual_cue,
                    "cue": f"[3D_CUE: {visual_cue}]",
                })

            # Stream words with simulated transcript and PCM audio chunks
            words = text.split(" ")
            current_transcript = ""

            for i, word in enumerate(words):
                if not self.is_connected or not self.is_speaking:
                    break

                current_transcript += (" " if current_transcript else "") + word
                is_last = i == len(words) - 1

                # Send transcript update
                if self.on_message:
                    await self.on_message({
                        "type": "model_transcript",
                        "text": current_transcript,
                        "word": word,
                        "finished": is_last,
                    })

                # Generate simulated audio chunk (tone modulation)
                freq = 220.0 + (hash(word) % 200)
                tone_chunk = generate_tone_pcm(
                    frequency=freq,
                    duration_sec=0.18,
                    sample_rate=settings.OUTPUT_SAMPLE_RATE,
                    amplitude=0.35,
                )

                if self.on_message:
                    await self.on_message({
                        "type": "audio",
                        "data": pcm_to_base64(tone_chunk),
                        "mimeType": f"audio/pcm;rate={settings.OUTPUT_SAMPLE_RATE}",
                    })

                # Simulate speaking duration per word
                await asyncio.sleep(0.18)

            # Turn complete
            if self.is_speaking and self.on_message:
                await self.on_message({
                    "type": "turn_complete",
                })

        except asyncio.CancelledError:
            logger.info("Simulated speech task was cancelled due to barge-in.")
        finally:
            self.is_speaking = False

    async def close(self):
        """Close simulated session."""
        self.is_connected = False
        if self._current_speech_task and not self._current_speech_task.done():
            self._current_speech_task.cancel()
        logger.info("Mock Live session closed")
