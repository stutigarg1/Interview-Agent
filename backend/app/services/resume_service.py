import json
import re
import time
import pdfplumber
from pathlib import Path
import google.genai as genai

from app.core.config import get_settings
from app.core.prompts import RESUME_ROLE_INFERENCE
from app.models.session import create_session, InterviewSession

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
    try:
        return json.loads(cleaned.strip())
    except json.JSONDecodeError as e:
        raise ValueError(f"Gemini returned malformed JSON: {e}. Raw: {text[:200]}")


def extract_text_from_pdf(file_path: str) -> str:
    text_parts = []
    try:
        with pdfplumber.open(file_path) as pdf:
            for page in pdf.pages:
                try:
                    extracted = page.extract_text()
                    if extracted:
                        text_parts.append(extracted)
                except Exception:
                    pass
    except Exception as e:
        raise ValueError(f"Could not open PDF: {e}. Make sure the file is a valid, unencrypted PDF.")
    return "\n".join(text_parts)


def load_role_taxonomy() -> dict:
    taxonomy_path = Path(__file__).parent.parent / "data" / "role_taxonomy.json"
    with open(taxonomy_path, "r") as f:
        return json.load(f)


async def process_resume(file_path: str) -> InterviewSession:
    """Extract text, infer roles via Gemini, create session."""
    resume_text = extract_text_from_pdf(file_path)
    if not resume_text.strip():
        raise ValueError("Could not extract text from the PDF. Ensure the PDF is not scanned/image-only.")

    taxonomy = load_role_taxonomy()
    roles_summary = [
        {"id": r["id"], "title": r["title"], "keywords": r["keywords"][:5]}
        for r in taxonomy["roles"]
    ]

    client = genai.Client(api_key=settings.gemini_api_key)

    prompt = RESUME_ROLE_INFERENCE.format(
        resume_text=resume_text[:4000],
        roles_json=json.dumps(roles_summary, indent=2),
    )

    _rate_limit()
    response = client.models.generate_content(
        model=settings.gemini_model,
        contents=prompt,
    )
    result = parse_gemini_json(response.text)

    session = create_session(
        resume_text=resume_text,
        candidate_summary=result.get("candidate_summary") or "",
        key_skills=result.get("key_skills") or [],
        years_of_experience=int(result.get("years_of_experience") or 0),
        inferred_roles=result.get("inferred_roles") or [],
    )

    return session
