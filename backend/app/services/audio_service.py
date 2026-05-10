import json
import re
import time
import os
import numpy as np
import whisper
import google.genai as genai

from app.core.config import get_settings
from app.core.prompts import EVALUATE_AUDIO_ANSWER

settings = get_settings()
_whisper_model = None
_last_gemini_call = 0.0


def _rate_limit():
    global _last_gemini_call
    elapsed = time.time() - _last_gemini_call
    if elapsed < 4.0:
        time.sleep(4.0 - elapsed)
    _last_gemini_call = time.time()


def parse_gemini_json(text: str) -> dict:
    cleaned = re.sub(r'^```(?:json)?\n?', '', text.strip(), flags=re.MULTILINE)
    cleaned = re.sub(r'\n?```$', '', cleaned.strip(), flags=re.MULTILINE)
    return json.loads(cleaned.strip())


def load_whisper_model():
    """Load Whisper model (called at startup)."""
    global _whisper_model
    if _whisper_model is None:
        print(f"Loading Whisper '{settings.whisper_model}' model...")
        _whisper_model = whisper.load_model(settings.whisper_model)
        print("Whisper model loaded.")
    return _whisper_model


def get_whisper_model():
    global _whisper_model
    if _whisper_model is None:
        return load_whisper_model()
    return _whisper_model


def _compute_confidence(segments: list) -> float:
    """Convert Whisper avg_logprob to 0-100 confidence score."""
    if not segments:
        return 0.0
    avg_logprob = float(np.mean([s.get("avg_logprob", -1.0) for s in segments]))
    normalized = max(0.0, min(1.0, (avg_logprob + 2.0) / 2.0))
    return round(normalized * 100, 1)


async def transcribe_and_score(
    audio_file_path: str,
    question: str,
    role_title: str,
    ideal_answer_points: list[str],
) -> dict:
    """Transcribe audio with Whisper, then score with Gemini."""
    model = get_whisper_model()

    result = model.transcribe(audio_file_path, language="en")
    transcript = result.get("text", "").strip()
    segments = result.get("segments", [])

    confidence = _compute_confidence(segments)
    duration = segments[-1]["end"] if segments else 0.0
    word_count = len(transcript.split()) if transcript else 0

    client = genai.Client(api_key=settings.gemini_api_key)
    prompt = EVALUATE_AUDIO_ANSWER.format(
        role_title=role_title,
        question=question,
        ideal_answer_points=json.dumps(ideal_answer_points),
        transcript=transcript[:2000],
        confidence=confidence,
    )

    _rate_limit()
    response = client.models.generate_content(model=settings.gemini_model, contents=prompt)
    evaluation = parse_gemini_json(response.text)

    return {
        "transcript": transcript,
        "confidence": confidence,
        "duration_seconds": duration,
        "word_count": word_count,
        "evaluation": evaluation,
    }
