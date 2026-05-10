import client from './client';
import { QuestionResponse, SubmitAnswerResponse, AudioAnalysisResponse, VideoAnalysisResponse } from '../types';

export async function startInterview(sessionId: string, roleId: string): Promise<QuestionResponse> {
  const response = await client.post<QuestionResponse>('/interview/start', {
    session_id: sessionId,
    role_id: roleId,
  });
  return response.data;
}

export async function submitAnswer(
  sessionId: string,
  answerText?: string,
  audioResult?: Record<string, unknown>,
  videoResult?: Record<string, unknown>,
): Promise<SubmitAnswerResponse> {
  const response = await client.post<SubmitAnswerResponse>(
    `/interview/${sessionId}/submit-answer`,
    {
      session_id: sessionId,
      answer_text: answerText,
      audio_result: audioResult,
      video_result: videoResult,
    }
  );
  return response.data;
}

export async function analyzeAudio(
  sessionId: string,
  audioBlob: Blob,
): Promise<AudioAnalysisResponse> {
  const formData = new FormData();
  formData.append('file', audioBlob, 'recording.webm');
  formData.append('session_id', sessionId);
  const response = await client.post<AudioAnalysisResponse>('/analysis/audio', formData);
  return response.data;
}

export async function analyzeVideo(
  sessionId: string,
  videoBlob: Blob,
): Promise<VideoAnalysisResponse> {
  const formData = new FormData();
  formData.append('file', videoBlob, 'recording.webm');
  formData.append('session_id', sessionId);
  const response = await client.post<VideoAnalysisResponse>('/analysis/video', formData);
  return response.data;
}
