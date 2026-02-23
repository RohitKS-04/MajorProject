// Vite dev proxy rewrites /api → http://localhost:8000 to avoid CORS
const API_BASE = '/api';

export async function extractFromAudio(file) {
  const formData = new FormData();
  formData.append('audio', file);   // backend expects the field named "audio"
  const res = await fetch(`${API_BASE}/extract`, {
    method: 'POST',
    body: formData,
  });
  if (!res.ok) {
    const err = await res.json().catch(() => ({ detail: res.statusText }));
    // Backend returns { detail, code } — surface the message
    throw new Error(err.detail || err.message || 'Extraction failed');
  }
  return res.json();
}

export async function getHealth() {
  const res = await fetch(`${API_BASE}/health`, { method: 'GET' });
  if (!res.ok) throw new Error('Health check failed');
  return res.json();
}

export async function getModelStatus() {
  const res = await fetch(`${API_BASE}/model-status`, { method: 'GET' });
  if (!res.ok) throw new Error('Model status check failed');
  return res.json();
}
