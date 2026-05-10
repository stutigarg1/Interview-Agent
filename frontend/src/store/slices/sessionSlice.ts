import { createSlice, PayloadAction } from '@reduxjs/toolkit';
import {
  ResumeUploadResponse,
  InferredRole,
  QuestionResponse,
  SubmitAnswerResponse,
  FeedbackResponse,
} from '../../types';

interface SessionState {
  sessionId: string | null;
  candidateSummary: string;
  keySkills: string[];
  yearsOfExperience: number;
  inferredRoles: InferredRole[];
  selectedRoleId: string | null;
  selectedRoleTitle: string | null;

  currentQuestion: QuestionResponse | null;
  questionNumber: number;
  totalQuestions: number;
  isInterviewComplete: boolean;

  lastEvaluation: Record<string, unknown> | null;
  feedback: FeedbackResponse | null;

  // Loading states
  isUploading: boolean;
  isStarting: boolean;
  isSubmitting: boolean;
  isFetchingFeedback: boolean;

  error: string | null;
}

const initialState: SessionState = {
  sessionId: null,
  candidateSummary: '',
  keySkills: [],
  yearsOfExperience: 0,
  inferredRoles: [],
  selectedRoleId: null,
  selectedRoleTitle: null,

  currentQuestion: null,
  questionNumber: 0,
  totalQuestions: 5,
  isInterviewComplete: false,

  lastEvaluation: null,
  feedback: null,

  isUploading: false,
  isStarting: false,
  isSubmitting: false,
  isFetchingFeedback: false,

  error: null,
};

const sessionSlice = createSlice({
  name: 'session',
  initialState,
  reducers: {
    setUploading(state, action: PayloadAction<boolean>) {
      state.isUploading = action.payload;
    },
    setResumeData(state, action: PayloadAction<ResumeUploadResponse>) {
      state.sessionId = action.payload.session_id;
      state.candidateSummary = action.payload.candidate_summary;
      state.keySkills = action.payload.key_skills;
      state.yearsOfExperience = action.payload.years_of_experience;
      state.inferredRoles = action.payload.inferred_roles;
      state.error = null;
    },
    setSelectedRole(state, action: PayloadAction<{ roleId: string; roleTitle: string }>) {
      state.selectedRoleId = action.payload.roleId;
      state.selectedRoleTitle = action.payload.roleTitle;
    },
    setStarting(state, action: PayloadAction<boolean>) {
      state.isStarting = action.payload;
    },
    setCurrentQuestion(state, action: PayloadAction<QuestionResponse>) {
      state.currentQuestion = action.payload;
      state.questionNumber = action.payload.question_number;
      state.totalQuestions = action.payload.total_questions;
    },
    setSubmitting(state, action: PayloadAction<boolean>) {
      state.isSubmitting = action.payload;
    },
    setAnswerResult(state, action: PayloadAction<SubmitAnswerResponse>) {
      state.lastEvaluation = action.payload.evaluation;
      state.isInterviewComplete = action.payload.is_complete;
      if (action.payload.next_question) {
        state.currentQuestion = action.payload.next_question;
        state.questionNumber = action.payload.next_question.question_number;
      }
    },
    setFetchingFeedback(state, action: PayloadAction<boolean>) {
      state.isFetchingFeedback = action.payload;
    },
    setFeedback(state, action: PayloadAction<FeedbackResponse>) {
      state.feedback = action.payload;
    },
    setError(state, action: PayloadAction<string | null>) {
      state.error = action.payload;
    },
    resetSession() {
      return initialState;
    },
  },
});

export const {
  setUploading,
  setResumeData,
  setSelectedRole,
  setStarting,
  setCurrentQuestion,
  setSubmitting,
  setAnswerResult,
  setFetchingFeedback,
  setFeedback,
  setError,
  resetSession,
} = sessionSlice.actions;

export default sessionSlice.reducer;
