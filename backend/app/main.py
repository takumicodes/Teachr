"""Main application module for Teach-R Backend."""

from contextlib import asynccontextmanager
from pathlib import Path
import logging
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse

from app.config import settings
from app.routers.api import router as api_router
from app.routers.live_ws import router as live_ws_router

# Setup logging
logging.basicConfig(
    level=logging.INFO if not settings.DEBUG else logging.DEBUG,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
)
logger = logging.getLogger("teachr.main")


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Lifecycle manager for startup and shutdown events."""
    logger.info("=" * 60)
    logger.info("🚀 Starting Teach-R Backend")
    logger.info(f"   Model: {settings.GEMINI_LIVE_MODEL}")
    logger.info(f"   Default Voice: {settings.DEFAULT_VOICE}")
    logger.info(f"   Gemini API Key Configured: {bool(settings.GEMINI_API_KEY)}")
    logger.info(f"   Mock Fallback Enabled: {settings.ALLOW_MOCK_FALLBACK}")
    logger.info("=" * 60)
    yield
    logger.info("🛑 Shutting down Teach-R Backend")


app = FastAPI(
    title="Teach-R Live Backend",
    description="Interactive AI Tutor Backend powered by Gemini Live 3.8 with Real-time Speech & Barge-In",
    version="1.0.0",
    lifespan=lifespan,
)

# Enable CORS for all frontend origins
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Mount Routers
app.include_router(api_router)
app.include_router(live_ws_router)

# Mount Static Files and Playground UI
STATIC_DIR = Path(__file__).resolve().parent / "static"
if STATIC_DIR.exists():
    app.mount("/static", StaticFiles(directory=str(STATIC_DIR)), name="static")

    @app.get("/", include_in_schema=False)
    async def serve_playground():
        return FileResponse(STATIC_DIR / "index.html")
