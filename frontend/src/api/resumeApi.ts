import client from './client';
import { ResumeUploadResponse } from '../types';

export async function uploadResume(file: File): Promise<ResumeUploadResponse> {
  const formData = new FormData();
  formData.append('file', file);
  // Do NOT set Content-Type manually - let browser set it with boundary
  const response = await client.post<ResumeUploadResponse>('/resume/upload', formData);
  return response.data;
}
