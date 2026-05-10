import client from './client';
import { FeedbackResponse } from '../types';

export async function getFeedback(sessionId: string): Promise<FeedbackResponse> {
  const response = await client.get<FeedbackResponse>(`/feedback/${sessionId}`);
  return response.data;
}
