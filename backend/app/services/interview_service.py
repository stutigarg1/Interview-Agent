import json
import re
import time
from pathlib import Path
import google.genai as genai

from app.core.config import get_settings
from app.core.prompts import GENERATE_FIRST_QUESTION, GENERATE_NEXT_QUESTION, EVALUATE_TEXT_ANSWER
from app.models.session import SESSION_STORE, InterviewSession, QuestionRecord, get_session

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


def load_role_taxonomy() -> dict:
    taxonomy_path = Path(__file__).parent.parent / "data" / "role_taxonomy.json"
    with open(taxonomy_path, "r") as f:
        return json.load(f)


def _gemini_client() -> genai.Client:
    return genai.Client(api_key=settings.gemini_api_key)


def start_interview(session_id: str, role_id: str) -> dict:
    """Set the selected role and generate the first question."""
    session = get_session(session_id)
    if not session:
        raise ValueError(f"Session {session_id} not found")

    taxonomy = load_role_taxonomy()
    role_data = next((r for r in taxonomy["roles"] if r["id"] == role_id), None)
    if not role_data:
        raise ValueError(f"Role {role_id} not found in taxonomy")

    session["selected_role_id"] = role_id
    session["selected_role_title"] = role_data["title"]
    session["role_domains"] = role_data["domains"]
    session["status"] = "in_progress"

    client = _gemini_client()
    prompt = GENERATE_FIRST_QUESTION.format(
        role_title=role_data["title"],
        candidate_summary=session["candidate_summary"],
        key_skills=", ".join(session["key_skills"]),
        domains=", ".join(role_data["domains"]),
    )

    _rate_limit()
    response = client.models.generate_content(model=settings.gemini_model, contents=prompt)
    q_data = parse_gemini_json(response.text)

    question_record: QuestionRecord = {
        "question_number": 1,
        "question": q_data["question"],
        "question_type": q_data.get("question_type", "technical"),
        "domain": q_data.get("domain", "general"),
        "difficulty": q_data.get("difficulty", "medium"),
        "ideal_answer_points": q_data.get("ideal_answer_points", []),
        "answer_text": None,
        "transcript": None,
        "audio_result": None,
        "video_result": None,
        "evaluation": None,
        "overall_score": None,
    }
    session["question_history"].append(question_record)
    session["current_question_index"] = 0

    return {
        "session_id": session_id,
        "question_number": 1,
        "total_questions": settings.max_questions,
        "question": q_data["question"],
        "question_type": q_data.get("question_type", "technical"),
        "domain": q_data.get("domain", "general"),
        "difficulty": q_data.get("difficulty", "medium"),
        "is_last": settings.max_questions == 1,
    }


def get_next_question(session_id: str) -> dict:
    """Generate the next adaptive question."""
    session = get_session(session_id)
    if not session:
        raise ValueError(f"Session {session_id} not found")

    current_index = session["current_question_index"]
    question_number = current_index + 2

    if question_number > settings.max_questions:
        raise ValueError("Interview is already complete")

    history_summary = []
    for qr in session["question_history"]:
        history_summary.append({
            "question_number": qr["question_number"],
            "question": qr["question"],
            "domain": qr["domain"],
            "difficulty": qr["difficulty"],
            "score": qr.get("overall_score", 5),
            "answer_summary": (qr.get("answer_text") or qr.get("transcript") or "")[:200],
        })

    client = _gemini_client()
    prompt = GENERATE_NEXT_QUESTION.format(
        role_title=session["selected_role_title"],
        question_history=json.dumps(history_summary, indent=2),
        question_number=question_number,
        max_questions=settings.max_questions,
    )

    _rate_limit()
    response = client.models.generate_content(model=settings.gemini_model, contents=prompt)
    q_data = parse_gemini_json(response.text)

    question_record: QuestionRecord = {
        "question_number": question_number,
        "question": q_data["question"],
        "question_type": q_data.get("question_type", "technical"),
        "domain": q_data.get("domain", "general"),
        "difficulty": q_data.get("difficulty", "medium"),
        "ideal_answer_points": q_data.get("ideal_answer_points", []),
        "answer_text": None,
        "transcript": None,
        "audio_result": None,
        "video_result": None,
        "evaluation": None,
        "overall_score": None,
    }
    session["question_history"].append(question_record)
    session["current_question_index"] = current_index + 1

    is_last = question_number >= settings.max_questions

    return {
        "session_id": session_id,
        "question_number": question_number,
        "total_questions": settings.max_questions,
        "question": q_data["question"],
        "question_type": q_data.get("question_type", "technical"),
        "domain": q_data.get("domain", "general"),
        "difficulty": q_data.get("difficulty", "medium"),
        "is_last": is_last,
    }


def submit_answer(
    session_id: str,
    answer_text: str | None,
    audio_result: dict | None,
    video_result: dict | None,
) -> dict:
    """Evaluate the current answer and update session state."""
    session = get_session(session_id)
    if not session:
        raise ValueError(f"Session {session_id} not found")

    current_index = session["current_question_index"]
    current_q = session["question_history"][current_index]

    text_to_evaluate = answer_text or ""
    transcript = None
    if audio_result:
        transcript = audio_result.get("transcript", "")
        if transcript:
            text_to_evaluate = transcript

    current_q["answer_text"] = answer_text
    current_q["transcript"] = transcript
    current_q["audio_result"] = audio_result
    current_q["video_result"] = video_result

    client = _gemini_client()
    prompt = EVALUATE_TEXT_ANSWER.format(
        role_title=session["selected_role_title"],
        question=current_q["question"],
        ideal_answer_points=json.dumps(current_q["ideal_answer_points"]),
        answer_text=text_to_evaluate[:2000],
    )

    _rate_limit()
    response = client.models.generate_content(model=settings.gemini_model, contents=prompt)
    evaluation = parse_gemini_json(response.text)

    if video_result:
        evaluation["video_scores"] = {
            "eye_contact": video_result.get("eye_contact_score", 0),
            "facial_engagement": video_result.get("facial_engagement_score", 0),
            "posture": video_result.get("posture_score", 0),
            "overall_presence": video_result.get("overall_presence_score", 0),
        }

    current_q["evaluation"] = evaluation
    current_q["overall_score"] = evaluation.get("overall_score", 5.0)

    is_complete = current_index + 1 >= settings.max_questions
    if is_complete:
        session["status"] = "completed"

    next_question = None
    if not is_complete:
        next_question = get_next_question(session_id)

    return {
        "session_id": session_id,
        "question_number": current_q["question_number"],
        "evaluation": evaluation,
        "is_complete": is_complete,
        "next_question": next_question,
    }
