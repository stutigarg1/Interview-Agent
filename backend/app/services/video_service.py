import json
import re
import time
import os
import subprocess
import tempfile
import io
import google.genai as genai
from google.genai import types
from PIL import Image

from app.core.config import get_settings
from app.core.prompts import EVALUATE_VIDEO_FRAMES

settings = get_settings()
_last_gemini_call = 0.0

NUM_FRAMES = 8
FRAME_WIDTH = 480
FRAME_HEIGHT = 360
JPEG_QUALITY = 70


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


def _extract_frames_opencv(video_path: str) -> list[Image.Image]:
    """Extract NUM_FRAMES evenly spaced frames using OpenCV."""
    import cv2
    cap = cv2.VideoCapture(video_path)
    if not cap.isOpened():
        raise RuntimeError("OpenCV could not open video file")

    total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
    if total_frames <= 0:
        raise RuntimeError("No frames found in video")

    frame_indices = [int(i * total_frames / NUM_FRAMES) for i in range(NUM_FRAMES)]

    frames = []
    for idx in frame_indices:
        cap.set(cv2.CAP_PROP_POS_FRAMES, idx)
        ret, frame = cap.read()
        if ret:
            frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            img = Image.fromarray(frame_rgb)
            img = img.resize((FRAME_WIDTH, FRAME_HEIGHT), Image.LANCZOS)
            frames.append(img)

    cap.release()
    return frames


def _extract_frames_ffmpeg(video_path: str) -> list[Image.Image]:
    """Fallback: extract frames using ffmpeg subprocess."""
    with tempfile.TemporaryDirectory() as tmp_dir:
        output_pattern = os.path.join(tmp_dir, "frame_%03d.jpg")
        cmd = [
            "ffmpeg", "-i", video_path,
            "-vf", f"fps=1,scale={FRAME_WIDTH}:{FRAME_HEIGHT}",
            "-frames:v", str(NUM_FRAMES),
            "-q:v", "5",
            output_pattern,
            "-y", "-loglevel", "error"
        ]
        result = subprocess.run(cmd, capture_output=True, timeout=30)
        if result.returncode != 0:
            raise RuntimeError(f"ffmpeg failed: {result.stderr.decode()}")

        frames = []
        for i in range(1, NUM_FRAMES + 1):
            frame_path = os.path.join(tmp_dir, f"frame_{i:03d}.jpg")
            if os.path.exists(frame_path):
                frames.append(Image.open(frame_path).copy())

        return frames


def extract_frames(video_path: str) -> list[Image.Image]:
    """Extract frames, trying OpenCV first then ffmpeg."""
    try:
        frames = _extract_frames_opencv(video_path)
        if frames:
            return frames
    except Exception:
        pass

    try:
        return _extract_frames_ffmpeg(video_path)
    except Exception:
        return []


async def analyze_video(video_file_path: str) -> dict:
    """Extract frames and score non-verbal communication via Gemini vision."""
    frames = extract_frames(video_file_path)

    if not frames:
        return {
            "frames_analyzed": 0,
            "eye_contact_score": 5.0,
            "facial_engagement_score": 5.0,
            "posture_score": 5.0,
            "overall_presence_score": 5.0,
            "observations": ["Could not extract frames from video"],
            "improvements": [],
            "video_feedback": "Video analysis was not available for this submission.",
        }

    # Build image parts for the new SDK
    image_parts = []
    for img in frames:
        buf = io.BytesIO()
        img.save(buf, format="JPEG", quality=JPEG_QUALITY)
        buf.seek(0)
        image_parts.append(
            types.Part.from_bytes(data=buf.getvalue(), mime_type="image/jpeg")
        )

    prompt_text = EVALUATE_VIDEO_FRAMES.format(frame_count=len(frames))
    image_parts.append(types.Part.from_text(text=prompt_text))

    client = genai.Client(api_key=settings.gemini_api_key)
    _rate_limit()
    response = client.models.generate_content(
        model=settings.gemini_model,
        contents=image_parts,
    )
    result = parse_gemini_json(response.text)

    return {
        "frames_analyzed": len(frames),
        "eye_contact_score": result.get("eye_contact_score", 5.0),
        "facial_engagement_score": result.get("facial_engagement_score", 5.0),
        "posture_score": result.get("posture_score", 5.0),
        "overall_presence_score": result.get("overall_presence_score", 5.0),
        "observations": result.get("observations", []),
        "improvements": result.get("improvements", []),
        "video_feedback": result.get("video_feedback", ""),
    }
