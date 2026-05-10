import logging
from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.v1.router import api_router
from app.core.config import get_settings

logging.basicConfig(level=logging.INFO, format="%(levelname)s %(name)s: %(message)s")
settings = get_settings()


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Startup: warm up Whisper model. Shutdown: cleanup."""
    print("Starting Mock Interview Agent...")
    try:
        from app.services.audio_service import load_whisper_model
        load_whisper_model()
    except Exception as e:
        print(f"Warning: Whisper model load failed: {e}. Audio features will be unavailable.")
    yield
    print("Shutting down Mock Interview Agent...")


app = FastAPI(
    title="Mock Interview Agent",
    description="AI-powered mock interview platform with resume parsing, adaptive questions, and scored feedback",
    version="1.0.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://localhost:3000", "http://127.0.0.1:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(api_router, prefix="/api/v1")


@app.get("/health")
async def health_check():
    return {"status": "ok", "service": "mock-interview-agent"}
