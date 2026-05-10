"""All Gemini prompt templates for the mock interview agent."""

# ---------------------------------------------------------------------------
# Resume Analysis
# ---------------------------------------------------------------------------

RESUME_ROLE_INFERENCE = """
You are an expert technical recruiter. Analyze the following resume text and infer the most suitable job roles.

Resume Text:
{resume_text}

Available Roles:
{roles_json}

Return a JSON object with exactly this structure:
{{
  "inferred_roles": [
    {{
      "role_id": "string (must match one of the available role IDs)",
      "title": "string",
      "confidence": 0.95,
      "reasoning": "Brief explanation why this role fits"
    }}
  ],
  "candidate_summary": "2-3 sentence summary of the candidate's background",
  "years_of_experience": 3,
  "key_skills": ["skill1", "skill2", "skill3"]
}}

Return at most 3 roles, ordered by confidence (highest first). Only return the JSON, no markdown.
"""

# ---------------------------------------------------------------------------
# Interview Question Generation
# ---------------------------------------------------------------------------

GENERATE_FIRST_QUESTION = """
You are an expert technical interviewer conducting a mock interview for the role: {role_title}.

Candidate background:
{candidate_summary}

Key skills: {key_skills}

Question domains for this role: {domains}

Generate the first interview question. Start with a warm-up question that assesses foundational knowledge.

Return a JSON object with exactly this structure:
{{
  "question": "The full question text",
  "question_type": "technical|behavioral|situational",
  "domain": "The domain this question covers",
  "difficulty": "easy|medium|hard",
  "follow_up_hints": ["potential follow-up 1", "potential follow-up 2"],
  "ideal_answer_points": ["key point 1", "key point 2", "key point 3"]
}}

Only return the JSON, no markdown.
"""

GENERATE_NEXT_QUESTION = """
You are an expert technical interviewer conducting a mock interview for the role: {role_title}.

Question history (most recent last):
{question_history}

Rules for next question:
- If the last answer score was < 5/10: ask a simpler clarifying question on the same topic
- If the last answer score was 5-7/10: continue at the same difficulty, slightly different domain
- If the last answer score was > 7/10: advance to a harder question or new domain
- Avoid repeating questions or domains already covered well
- Question {question_number} of {max_questions} total

Generate the next adaptive question.

Return a JSON object with exactly this structure:
{{
  "question": "The full question text",
  "question_type": "technical|behavioral|situational",
  "domain": "The domain this question covers",
  "difficulty": "easy|medium|hard",
  "follow_up_hints": ["potential follow-up 1", "potential follow-up 2"],
  "ideal_answer_points": ["key point 1", "key point 2", "key point 3"]
}}

Only return the JSON, no markdown.
"""

# ---------------------------------------------------------------------------
# Answer Evaluation (Text)
# ---------------------------------------------------------------------------

EVALUATE_TEXT_ANSWER = """
You are an expert technical interviewer evaluating a candidate's answer.

Role: {role_title}
Question: {question}
Ideal answer points: {ideal_answer_points}
Candidate's answer: {answer_text}

Evaluate the answer on these dimensions:
1. Technical accuracy (0-10): Is the answer technically correct?
2. Depth (0-10): Does it go beyond surface-level?
3. Clarity (0-10): Is it well-structured and clear?
4. Relevance (0-10): Does it address the actual question?

Return a JSON object with exactly this structure:
{{
  "overall_score": 7.5,
  "technical_score": 8,
  "depth_score": 7,
  "clarity_score": 8,
  "relevance_score": 7,
  "strengths": ["strength 1", "strength 2"],
  "gaps": ["gap 1", "gap 2"],
  "ideal_answer_summary": "What a perfect answer would include",
  "feedback": "2-3 sentence constructive feedback for the candidate"
}}

Only return the JSON, no markdown.
"""

# ---------------------------------------------------------------------------
# Audio Answer Evaluation
# ---------------------------------------------------------------------------

EVALUATE_AUDIO_ANSWER = """
You are an expert technical interviewer evaluating a candidate's spoken answer.

Role: {role_title}
Question: {question}
Ideal answer points: {ideal_answer_points}
Transcript: {transcript}
Speech confidence score: {confidence}/100 (from speech recognition confidence)

Evaluate the answer considering both content and communication:

Return a JSON object with exactly this structure:
{{
  "overall_score": 7.5,
  "technical_score": 8,
  "communication_score": 7,
  "clarity_score": 7,
  "depth_score": 6,
  "relevance_score": 8,
  "fluency_assessment": "Assessment of speech fluency and confidence",
  "strengths": ["strength 1", "strength 2"],
  "gaps": ["gap 1", "gap 2"],
  "ideal_answer_summary": "What a perfect answer would include",
  "feedback": "2-3 sentence constructive feedback"
}}

Only return the JSON, no markdown.
"""

# ---------------------------------------------------------------------------
# Video Analysis
# ---------------------------------------------------------------------------

EVALUATE_VIDEO_FRAMES = """
You are an expert interview coach analyzing a candidate's body language and presentation during a mock interview.

Analyze these {frame_count} video frames from the interview and evaluate the candidate's non-verbal communication.

Focus on:
1. Eye contact (0-10): Are they looking at the camera/interviewer?
2. Facial engagement (0-10): Do they appear engaged, confident, and expressive?
3. Posture (0-10): Is their posture professional and upright?
4. Overall presence (0-10): General professional demeanor

Return a JSON object with exactly this structure:
{{
  "eye_contact_score": 7,
  "facial_engagement_score": 8,
  "posture_score": 7,
  "overall_presence_score": 7.5,
  "observations": ["observation 1", "observation 2", "observation 3"],
  "improvements": ["improvement 1", "improvement 2"],
  "video_feedback": "2-3 sentence summary of non-verbal communication"
}}

Only return the JSON, no markdown.
"""

# ---------------------------------------------------------------------------
# Final Feedback Synthesis
# ---------------------------------------------------------------------------

SYNTHESIZE_FINAL_FEEDBACK = """
You are an expert technical interviewer providing a comprehensive assessment of a mock interview.

Role: {role_title}
Candidate Summary: {candidate_summary}

Interview Results:
{interview_results}

Provide a comprehensive final assessment of the candidate's performance across all questions.

Return a JSON object with exactly this structure:
{{
  "overall_score": 72,
  "hire_recommendation": "Strong Yes|Yes|Maybe|No|Strong No",
  "hire_reasoning": "2-3 sentence explanation of the recommendation",
  "dimension_scores": {{
    "technical_knowledge": 75,
    "problem_solving": 70,
    "communication": 68,
    "depth_of_knowledge": 72,
    "professional_presence": 65
  }},
  "strengths": [
    "Specific strength 1 with example from interview",
    "Specific strength 2 with example",
    "Specific strength 3"
  ],
  "improvement_areas": [
    "Specific area to improve 1",
    "Specific area to improve 2",
    "Specific area to improve 3"
  ],
  "next_steps": [
    "Actionable next step 1 (e.g., study topic X)",
    "Actionable next step 2",
    "Actionable next step 3"
  ],
  "question_breakdown": [
    {{
      "question_number": 1,
      "question": "Question text",
      "score": 7.5,
      "key_observation": "One-line observation"
    }}
  ],
  "executive_summary": "3-4 sentence overall assessment suitable for sharing with the candidate"
}}

Only return the JSON, no markdown.
"""
