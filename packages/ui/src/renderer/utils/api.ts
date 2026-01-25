export const BACKEND_URL = 'http://127.0.0.1:8000';
export const WS_URL = 'ws://127.0.0.1:8000/ws/events';

export async function apiFetch(path: string, options: RequestInit = {}) {
  const url = path.startsWith('http') ? path : `${BACKEND_URL}${path.startsWith('/') ? '' : '/'}${path}`;
  
  try {
    const response = await fetch(url, options);
    if (!response.ok) {
      const errorData = await response.json().catch(() => ({}));
      console.warn(`API Error [${response.status}] at ${path}:`, errorData);
      return { data: null, error: `Error ${response.status}`, ok: false };
    }
    const data = await response.json();
    return { data, error: null, ok: true };
  } catch (err: any) {
    console.error(`Network Error at ${path}:`, err.message);
    return { data: null, error: 'Network Error', ok: false };
  }
}
