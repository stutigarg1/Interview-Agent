export interface InferredRole {
  role_id: string;
  title: string;
  confidence: number;
  reasoning: string;
}

export interface ResumeUploadResponse {
  session_id: string;
  candidate_summary: string;
  years_of_experience: number;
  key_skills: string[];
  inferred_roles: InferredRole[];
}

export interface QuestionResponse {
  session_id: string;
  question_number: number;
  total_questions: number;
  question: string;
  question_type: string;
  domain: string;
  difficulty: string;
  is_last: boolean;
}

export interface AudioAnalysisResponse {
  transcript: string;
  confidence: number;
  duration_seconds: number | null;
  word_count: number;
  evaluation: Record<string, unknown>;
}

export interface VideoAnalysisResponse {
  frames_analyzed: number;
  eye_contact_score: number;
  facial_engagement_score: number;
  posture_score: number;
  overall_presence_score: number;
  observations: string[];
  improvements: string[];
  video_feedback: string;
}

export interface SubmitAnswerResponse {
  session_id: string;
  question_number: number;
  evaluation: Record<string, unknown>;
  is_complete: boolean;
  next_question: QuestionResponse | null;
}

export interface DimensionScores {
  technical_knowledge: number;
  problem_solving: number;
  communication: number;
  depth_of_knowledge: number;
  professional_presence: number;
}

export interface QuestionBreakdown {
  question_number: number;
  question: string;
  score: number;
  key_observation: string;
}

export interface FeedbackResponse {
  session_id: string;
  overall_score: number;
  hire_recommendation: string;
  hire_reasoning: string;
  dimension_scores: DimensionScores;
  strengths: string[];
  improvement_areas: string[];
  next_steps: string[];
  question_breakdown: QuestionBreakdown[];
  executive_summary: string;
}

export interface JobListing {
  job_index: number;
  title: string;
  company: string;
  location: string;
  url: string;
  description_snippet: string;
  source: string;
  match_score: number;
  match_level: string;
  match_reasons: string[];
  gaps: string[];
  recommendation: string;
}

export interface JobDiscoveryResponse {
  session_id: string;
  total_found: number;
  jobs: JobListing[];
}
