# Mock Interview Agent

AI-powered mock interview platform: resume parsing → adaptive questions → scored feedback.

## Stack
- **Frontend**: React 18 + Vite + TypeScript + Tailwind CSS + Redux Toolkit + Recharts
- **Backend**: Python 3.11+ + FastAPI + Pydantic
- **AI**: Gemini 1.5 Flash (LLM + vision), Whisper `base` (STT), OpenCV (frame extraction)

---

## Setup

### 1. Add your Gemini API key

```bash
cd backend
cp .env.example .env
# Edit .env and set GEMINI_API_KEY=your_key_here
```

Get a free key at: https://aistudio.google.com/app/apikey

### 2. Backend

```bash
cd backend
py -3 -m venv venv
# Windows:
venv\Scripts\pip install -r requirements.txt
venv\Scripts\uvicorn app.main:app --reload
```

Server starts at http://localhost:8000
API docs at http://localhost:8000/docs

### 3. Frontend

```bash
cd frontend
npm install
npm run dev
```

App opens at http://localhost:5173

---

## API Endpoints

| Method | Path | Purpose |
|--------|------|---------|
| POST | `/api/v1/resume/upload` | Upload PDF → session_id + inferred roles |
| POST | `/api/v1/interview/start` | Set role → first question |
| GET | `/api/v1/interview/{id}/next-question` | Next adaptive question |
| POST | `/api/v1/interview/{id}/submit-answer` | Submit answer → evaluation + next Q |
| POST | `/api/v1/analysis/audio` | Whisper transcription + scoring |
| POST | `/api/v1/analysis/video` | OpenCV frame extraction + Gemini vision |
| GET | `/api/v1/feedback/{session_id}` | Final synthesis report |
| GET | `/api/v1/session/{session_id}` | Debug: full session state |

---

## Interview Flow

1. **Upload** → drop your resume PDF → AI infers up to 3 matching roles
2. **Select role** → click Start Interview
3. **Answer questions** → choose text / audio / video mode for each answer
4. **Adaptive engine** → if score < 5: clarifying follow-up; if score > 7: harder question
5. **After 5 questions** → Feedback page with radar chart, hire recommendation, next steps

---

## Notes

- **Rate limiting**: Gemini free tier = 15 RPM. Built-in 4s guard between calls.
- **Whisper**: Loads `base` model (~74MB) at startup. First start takes ~5s.
- **Video on Windows**: OpenCV may not decode WebM without codecs. ffmpeg fallback is included - install ffmpeg and add to PATH if needed.
- **Safari**: WebM not supported. Use Chrome or Firefox for audio/video recording.
- **Session storage**: In-memory only. Restarting the server clears all sessions.
