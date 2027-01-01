const API_BASE = import.meta.env.VITE_API_BASE_URL || 'http://127.0.0.1:8001/api/v1';

async function fetchJson<T>(path: string, options?: RequestInit): Promise<T> {
  const res = await fetch(`${API_BASE}${path}`, options);
  if (!res.ok) {
    throw new Error((await res.text()) || `HTTP ${res.status}`);
  }
  return res.json();
}

export const api = {
  getOverview: () => fetchJson<any>('/overview'),
  getTraffic: () => fetchJson<any[]>('/traffic'),
  getUtilities: () => fetchJson<any[]>('/utilities'),
  getSafety: () => fetchJson<any[]>('/safety'),
  getPredictions: () => fetchJson<any>('/predictions'),
  getJobs: () => fetchJson<any[]>('/jobs'),
  createTrafficReport: (payload: any) =>
    fetchJson<any>('/traffic', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(payload),
    }),
  createUtilitiesReport: (payload: any) =>
    fetchJson<any>('/utilities', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(payload),
    }),
  createSafetyReport: (payload: any) =>
    fetchJson<any>('/safety', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(payload),
    }),
  sendChatMessage: (message: string, history: { role: string; content: string }[]) =>
    fetchJson<any>('/chatbot', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ message, history }),
    }),
  submitChatbotDataset: (department: string, records: any[]) =>
    fetchJson<any>('/chatbot/dataset', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ department, records }),
    }),
  getMlHistory: (department: string, localBody: string, localArea: string, roadName?: string) => {
    const params = new URLSearchParams({
      department,
      local_body: localBody,
      local_area: localArea,
    });
    if (roadName) params.set('road_name', roadName);
    return fetchJson<any>(`/ml/history?${params.toString()}`);
  },
  runMlPredict: (payload: {
    department: string;
    local_body: string;
    local_area: string;
    road_name?: string;
    horizon_days: number;
  }) =>
    fetchJson<any>('/ml/predict', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(payload),
    }),
};
