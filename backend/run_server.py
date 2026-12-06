"""Server execution script for Teach-R Backend."""

import sys
import uvicorn
from app.config import settings

if __name__ == "__main__":
    print("\n" + "=" * 65)
    print("   🎓 TEACH-R BACKEND SERVER - GEMINI LIVE 3.8")
    print("   Live TTS | Barge-In Interruption | Real-Time Voice Recognition")
    print("=" * 65)
    print(f"   Server running at:  http://localhost:{settings.PORT}")
    print(f"   API Documentation:  http://localhost:{settings.PORT}/docs")
    print(f"   Live Playground:    http://localhost:{settings.PORT}/")
    print(f"   WebSocket Endpoint: ws://localhost:{settings.PORT}/ws/live")
    print("=" * 65 + "\n")

    uvicorn.run(
        "app.main:app",
        host=settings.HOST,
        port=settings.PORT,
        reload=settings.DEBUG,
    )
