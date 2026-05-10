import json
import re
import time
import google.genai as genai

from app.core.config import get_settings
from app.core.prompts import SYNTHESIZE_FINAL_FEEDBACK
from app.models.session import get_session

settings = get_settings()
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


async def generate_feedback(session_id: str) -> dict:
    """Synthesize final feedback from all question records."""
    session = get_session(session_id)
    if not session:
        raise ValueError(f"Session {session_id} not found")

    if session["status"] != "completed":
        raise ValueError("Interview is not yet complete")

    if session["feedback"]:
        return session["feedback"]

    interview_results = []
    for qr in session["question_history"]:
        record = {
            "question_number": qr["question_number"],
            "question": qr["question"],
            "domain": qr["domain"],
            "difficulty": qr["difficulty"],
            "overall_score": qr.get("overall_score", 0),
            "answer_text": (qr.get("answer_text") or qr.get("transcript") or "No answer recorded")[:500],
        }
        if qr.get("evaluation"):
            ev = qr["evaluation"]
            record["evaluation_summary"] = {
                "strengths": ev.get("strengths", []),
                "gaps": ev.get("gaps", []),
                "feedback": ev.get("feedback", ""),
            }
        if qr.get("video_result"):
            vr = qr["video_result"]
            record["video_scores"] = {
                "eye_contact": vr.get("eye_contact_score"),
                "facial_engagement": vr.get("facial_engagement_score"),
                "posture": vr.get("posture_score"),
            }
        interview_results.append(record)

    client = genai.Client(api_key=settings.gemini_api_key)
    prompt = SYNTHESIZE_FINAL_FEEDBACK.format(
        role_title=session["selected_role_title"],
        candidate_summary=session["candidate_summary"],
        interview_results=json.dumps(interview_results, indent=2),
    )

    _rate_limit()
    response = client.models.generate_content(model=settings.gemini_model, contents=prompt)
    feedback = parse_gemini_json(response.text)
    feedback["session_id"] = session_id

    session["feedback"] = feedback
    return feedback
