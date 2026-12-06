# Teach-R

**Teach-R** is an Advanced AI teaching tool that helps students clear their doubts and understand concepts more easily through 3D animations and Advanced Teaching methods.

---

## Features

- **Gemini Live 3.8 Integration:** Native speech-to-speech conversational tutor with bidirectional low-latency streaming.
- **Live TTS & Voice Modes:** Rich prebuilt voice profiles (Puck, Charon, Aoede, Fenrir, Kore, Zephyr, etc.).
- **Instant Barge-In Interruption:** Interrupt the AI tutor mid-sentence naturally via microphone or button; audio buffers flush instantaneously.
- **Real-Time Voice Recognition (Dual Transcription):** Instant speech-to-text transcription of student queries and AI responses.
- **3D Animation Visualization Hooks:** Structured visual cue tags (`[3D_CUE: ...]`) emitted during spoken explanations to drive 3D interactive models.
- **Interactive Live Studio:** Built-in web playground for microphone streaming, voice mode switching, and barge-in testing.

---

## Project Structure

```
Teach-R/
├── backend/
│   ├── app/
│   │   ├── main.py              # FastAPI server, CORS, routers, static mounts
│   │   ├── config.py            # Environment & voice profile settings
│   │   ├── core/
│   │   │   ├── gemini_live.py   # Gemini Live 3.8 bidi streaming session manager
│   │   │   ├── audio_utils.py   # PCM 16kHz/24kHz, base64, RMS, WAV helpers
│   │   │   └── mock_live.py     # Local fallback & testing simulation
│   │   ├── routers/
│   │   │   ├── live_ws.py       # WebSocket /ws/live for audio & barge-in
│   │   │   └── api.py           # REST endpoints (/api/health, /api/voices, etc.)
│   │   └── static/
│   │       └── index.html       # Interactive Live Voice & Barge-In Playground
│   ├── tests/                   # 100% passing unit & integration tests
│   ├── requirements.txt         # Dependencies
│   ├── .env.example             # Configuration template
│   ├── run_server.py            # Server launcher
│   └── README.md                # Comprehensive backend documentation
├── LICENSE
└── README.md
```

---

## Getting Started (Backend)

1. Navigate to the `backend/` directory:
   ```bash
   cd backend
   ```
2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
3. Set up your Gemini API key in `.env` (optional, fallback mock mode available):
   ```bash
   cp .env.example .env
   ```
4. Start the server:
   ```bash
   python run_server.py
   ```
5. Open [http://localhost:8000/](http://localhost:8000/) to access the Teach-R Live Studio.

To run the test suite:
```bash
python -m pytest backend/tests -v
```
