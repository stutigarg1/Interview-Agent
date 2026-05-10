import axios, { AxiosError } from 'axios';

const client = axios.create({
  baseURL: '/api/v1',
  timeout: 60000,
});

// Intercept errors so the actual API detail is surfaced, not just the HTTP status message
client.interceptors.response.use(
  (res) => res,
  (error: AxiosError<{ detail: string | { msg: string }[] }>) => {
    const detail = error.response?.data?.detail;
    if (detail) {
      const message =
        typeof detail === 'string'
          ? detail
          : Array.isArray(detail)
          ? detail.map((d) => (typeof d === 'object' ? d.msg : d)).join(', ')
          : String(detail);
      return Promise.reject(new Error(message));
    }
    return Promise.reject(error);
  }
);

export default client;
