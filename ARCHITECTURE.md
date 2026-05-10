# Architecture Document - Intelligent Mock Interview Agent

## 1. Problem Summary and User Journey

**Problem:** Candidates preparing for technical interviews lack personalized, adaptive practice that mirrors real interview conditions - with role-specific questions, multimodal feedback on communication, and actionable coaching.

**User Journey:**

```
Upload Resume (PDF)
       |
       v
Resume Parsing + Role Inference (Gemini)
       |
       +---> [Job Discovery] Crawl Adzuna + Remotive, score by resume match
       |
       v
Select Role + Start Interview
       |
       v
Answer Q1 (text / audio / video)
       |
   [Audio] Whisper STT -> Gemini scoring
   [Video] OpenCV frame extraction -> Gemini vision scoring
       |
       v
Adaptive Engine evaluates answer (score 0-10)
  score < 5  -> clarifying follow-up, same topic
  score 5-7  -> continue at same difficulty
  score > 7  -> harder question, new domain
       |
       v
Repeat for Q2...Q5
       |
       v
Final Feedback Synthesis (single Gemini call)
       |
       v
Feedback Report: radar chart, hire recommendation, next steps
```

---

## 2. High-Level Architecture

```
Browser (React + Redux)
    |
    | HTTP (Vite proxy /api -> :8000)
    v
FastAPI Backend (:8000)
    |
    +-- POST /resume/upload       -> ResumeService -> Gemini (role inference)
    +-- POST /interview/start     -> InterviewService -> Gemini (Q generation)
    +-- POST /interview/*/submit  -> InterviewService -> Gemini (eval + next Q)
    +-- POST /analysis/audio      -> AudioService -> Whisper + Gemini
    +-- POST /analysis/video      -> VideoService -> OpenCV + Gemini vision
    +-- GET  /feedback/*          -> FeedbackService -> Gemini (synthesis)
    +-- GET  /jobs/*              -> JobsService -> Adzuna/Remotive + Gemini scoring
    |
    +-- In-Memory SESSION_STORE (dict[uuid -> InterviewSession])
```

### Module Interactions

| Module | Input | Output |
|--------|-------|--------|
| ResumeService | PDF bytes | Session with inferred roles |
| InterviewService | Session + answer history | Next adaptive question |
| AudioService | WebM blob | Transcript + confidence + eval scores |
| VideoService | WebM blob | Eye contact, posture, engagement scores |
| FeedbackService | Full session history | Structured report with hire recommendation |
| JobsService | Session resume profile | Ranked job listings with match scores |

---

## 3. Key Design Choices and Trade-offs

### In-Memory Session Store (no database)
- **Choice:** Python dict keyed by UUID
- **Pro:** Zero setup, instant reads/writes, demo-friendly
- **Con:** Sessions lost on server restart; no horizontal scaling
- **Trade-off accepted for hackathon.** Production would use Redis or PostgreSQL.

### Single LLM (Gemini 2.5 Flash Lite) for All AI Tasks
- **Choice:** One model for role inference, question generation, answer evaluation, video scoring, feedback synthesis, and job scoring
- **Pro:** Single API key, consistent quality, no model orchestration overhead
- **Con:** Each call is sequential (rate-limit guard adds ~4s between calls)
- **Trade-off:** Slightly slower per-question flow in exchange for simplicity.

### Whisper Base Model (Local, CPU)
- **Choice:** `openai-whisper` base model loaded at startup (~74MB)
- **Pro:** No additional API key, offline STT, free
- **Con:** ~3-5s startup, CPU inference is slower than cloud STT
- **Trade-off:** Self-contained demo over speed.

### Adaptive Question Logic via Prompt (not rule engine)
- **Choice:** Full question history sent to Gemini, which adapts based on scores
- **Pro:** Nuanced adaptation, handles edge cases naturally, easier to tune via prompt
- **Con:** Uses more tokens per call
- **Trade-off:** Richer adaptation over token efficiency.

### OpenCV + ffmpeg Frame Extraction
- **Choice:** Extract 8 evenly-spaced frames from video, resize to 480x360
- **Pro:** Works with any video format supported by OpenCV; ffmpeg fallback for WebM on Windows
- **Con:** Static frame analysis misses temporal patterns (microexpressions)
- **Trade-off:** Lightweight CV analysis vs. full video model deployment.

### Job Discovery: Dual Source
- **Choice:** Adzuna (global, free tier) + Remotive (fully free, remote-only)
- **Pro:** No single point of failure; Remotive needs no API key for demo
- **Con:** Adzuna requires registration; Remotive limited to remote tech roles
- **Trade-off:** Adzuna optional; Remotive ensures jobs always show up.

---

## 4. Scoring Approach

### Per-Answer Score (0-10)
Each answer is scored across four dimensions by Gemini:
- **Technical accuracy** - correctness of the answer
- **Depth** - beyond surface-level explanation
- **Clarity** - structured, articulate response
- **Relevance** - directly addresses the question

If audio was recorded: **communication score** and **fluency assessment** replace text-only clarity.
If video was recorded: **eye contact**, **facial engagement**, and **posture** scores are appended.

**Overall per-answer score** = weighted average (technical: 40%, depth: 25%, clarity: 20%, relevance: 15%).

### Final Report Score (0-100)
Five aggregate dimensions synthesized from all answers:

| Dimension | Sources |
|-----------|---------|
| Technical Knowledge | Technical + depth scores across all questions |
| Problem Solving | Depth + relevance, especially for hard questions |
| Communication | Clarity + fluency (audio) |
| Depth of Knowledge | Consistency of depth score across topics |
| Professional Presence | Video presence scores (if available) |

### Job Match Score (0-100)
Gemini scores each job against the candidate profile in a single batch call:
- Skills overlap (required vs. candidate skills)
- Experience level alignment
- Domain match (role taxonomy)
- Seniority signals from resume vs. job description

---

## 5. Limitations, Assumptions, and Next Steps

### Limitations
- Sessions are in-memory; server restart loses all data
- Whisper base model transcription quality degrades with strong accents or background noise
- Video analysis is frame-based; temporal cues like nervous fidgeting are not detected
- Gemini free-tier rate limit (15 RPM) causes ~4s delays between AI calls
- Job listings from Remotive are remote-only; Adzuna coverage varies by region

### Assumptions
- PDF resumes contain selectable text (not scanned images)
- Browser is Chrome or Firefox (Safari WebM not supported for recording)
- Internet connection available for Gemini API and job board APIs

### Next Steps (Production Roadmap)
1. **Persistence** - Replace SESSION_STORE with PostgreSQL + Redis session cache
2. **Real-time video** - Use WebRTC for live video analysis instead of batch upload
3. **Richer audio** - Add tone/pitch analysis (pyAudioAnalysis or AssemblyAI emotion API)
4. **More job sources** - LinkedIn Jobs, Indeed, Glassdoor via official APIs or aggregators
5. **Coding round** - Integrate a sandboxed code editor with test-case evaluation
6. **Auth + history** - User accounts with historical interview performance tracking
7. **Fine-tuned scoring** - Domain-specific rubrics per role (ML vs. frontend vs. DevOps)
