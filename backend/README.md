# Teach-R Backend: Gemini Live 3.8 Audio Engine with Barge-In

The backend for **Teach-R** provides an ultra-low latency, bidirectional voice tutoring experience powered by **Gemini Live 3.8**. It enables students to have natural, real-time voice conversations to clear any doubts across any academic subject, with full support for:

- **Gemini Live 3.8** bidirectional audio streaming
- **Live Text-to-Speech (TTS)** output at 24kHz PCM
- **Real-Time Voice Recognition (Dual Transcription)** for both student speech and teacher speech
- **Instant Barge-In Interruption** (AI stops speaking immediately when the student interrupts)
- **Voice Persona Customization** (Puck, Charon, Aoede, Fenrir, Kore, Zephyr, etc.)
- **3D Animation Cues** (`[3D_CUE: ...]` visual tags for Teach-R's 3D engine)
- **Interactive Web Audio Playground** served directly at `http://localhost:8000/`

---

## Architecture Overview

```
                      ┌────────────────────────────────────────┐
                      │              Teach-R Client            │
                      │  (Browser / 3D Canvas / Mobile App)    │
                      └──────────────────┬─────────────────────┘
                                         │
                   WebSocket /ws/live    │ 16kHz PCM Audio Stream
                   (Bidirectional JSON   │ 24kHz PCM Output Audio
                    & Binary Frames)     │ Barge-In & Transcripts
                                         │
                      ┌──────────────────▼─────────────────────┐
                      │             Teach-R Backend            │
                      │            (FastAPI & Uvicorn)         │
                      │                                        │
                      │  • live_ws.py (WebSocket Gateway)      │
                      │  • audio_utils.py (PCM/WAV/RMS)        │
                      │  • gemini_live.py (Session Manager)    │
                      │  • mock_live.py (Local Fallback)       │
                      └──────────────────┬─────────────────────┘
                                         │
                    Gemini Live 3.8 API  │ BidiGenerateContent
                                         │ Persistent WebSocket
                                         │
                      ┌──────────────────▼─────────────────────┐
                      │        Google Gemini Live 3.8          │
                      │  Native Speech-to-Speech & VAD Engine  │
                      └────────────────────────────────────────┘
```

---

## Supported Voice Modes

Gemini Live provides expressive, natural voice personas:

| Voice Name | Gender | Tone | Description |
|---|---|---|---|
| **Puck** (Default) | Neutral | Upbeat & Enthusiastic | Energetic and engaging, ideal for dynamic tutoring |
| **Charon** | Masculine | Informative & Steady | Calm, measured, and academic |
| **Aoede** | Feminine | Breezy & Thoughtful | Crystal-clear, great for humanities and language |
| **Fenrir** | Masculine | Excitable & Vivid | High energy, great for problem solving |
| **Kore** | Feminine | Firm & Confident | Structured, authoritative mentor |
| **Zephyr** | Neutral | Warm & Reassuring | Gentle, calming explanations |
| **Orus** | Masculine | Articulate & Sharp | Dynamic and focused |
| **Leda** | Feminine | Crisp & Modern | Polished clarity |

---

## Barge-In Mechanism

**Barge-in** allows students to interrupt the AI tutor mid-sentence naturally:
1. When the student speaks into their microphone, the 16kHz PCM stream is sent to Gemini Live.
2. Gemini's native Voice Activity Detection (VAD) detects user speech and immediately stops generation.
3. The server catches the `interrupted: true` signal and broadcasts an interruption event to the client:
   ```json
   {
     "type": "interrupted",
     "reason": "barge_in",
     "message": "Model speech was interrupted by user voice"
   }
   ```
4. The client's audio player immediately flushes its audio buffer, silencing the previous response so the student is heard clearly.
5. Gemini processes the student's interruption and answers the follow-up doubt seamlessly.

---

## WebSocket Protocol (`/ws/live`)

### Connection URL
```text
ws://localhost:8000/ws/live?voice=Puck&model=gemini-3.8-live
```

### Inbound Messages (Client &rarr; Server)
- **Binary PCM Frame:** Raw 16-bit 16kHz linear PCM audio buffer from user's microphone.
- **Audio JSON Frame:**
  ```json
  { "type": "audio", "data": "<base64_encoded_pcm_16000_bytes>" }
  ```
- **Text Question Frame:**
  ```json
  { "type": "text", "text": "Can you explain how photosynthesis works?" }
  ```
- **Manual Interrupt Frame (Client Barge-In):**
  ```json
  { "type": "interrupt", "reason": "manual_barge_in" }
  ```
- **Ping:**
  ```json
  { "type": "ping" }
  ```

### Outbound Messages (Server &rarr; Client)
- **Session Started:**
  ```json
  { "type": "session_started", "session_id": "...", "model": "gemini-3.8-live", "voice": "Puck" }
  ```
- **Spoken Audio Chunk (24kHz PCM):**
  ```json
  { "type": "audio", "data": "<base64_pcm_24000_bytes>", "mimeType": "audio/pcm;rate=24000" }
  ```
- **Barge-In Interruption Signal:**
  ```json
  { "type": "interrupted", "reason": "barge_in", "message": "Model speech was interrupted by user voice" }
  ```
- **Student Voice Recognition (STT):**
  ```json
  { "type": "user_transcript", "text": "What is gravity?", "finished": true }
  ```
- **Teacher Spoken Transcript:**
  ```json
  { "type": "model_transcript", "text": "Gravity is the curvature of spacetime...", "finished": false }
  ```
- **3D Animation Cue:**
  ```json
  { "type": "3d_cue", "description": "3D chloroplast thylakoid membrane animation" }
  ```
- **Turn Complete:**
  ```json
  { "type": "turn_complete" }
  ```

---

## Quick Start & Running the Server

### 1. Prerequisites
- Python 3.10+
- (Optional) Gemini API Key from [Google AI Studio](https://aistudio.google.com/app/apikey)
  *(If no API key is provided, the backend automatically runs in Mock Fallback mode for local testing).*

### 2. Configure Environment
Copy `.env.example` to `.env`:
```bash
cp .env.example .env
```
Add your key in `.env`:
```ini
GEMINI_API_KEY=AIzaSy...
GEMINI_LIVE_MODEL=gemini-3.8-live
DEFAULT_VOICE=Puck
```

### 3. Install Dependencies
```bash
pip install -r requirements.txt
```

### 4. Run Server
```bash
python run_server.py
```
Or with Uvicorn:
```bash
uvicorn app.main:app --reload --port 8000
```

### 5. Open Interactive Live Studio
Open your browser to:
[http://localhost:8000/](http://localhost:8000/)

Here you can:
- Test real-time microphone audio streaming
- Try live audio playback
- Experience instant **Barge-In** interruption
- Switch voice personas dynamically
- Watch dual live transcriptions

---

## Running Automated Tests

Run the test suite with pytest:
```bash
python -m pytest tests -v
```
All 13 unit and integration tests verify config loading, audio conversion, REST endpoints, and WebSocket barge-in interruption.
