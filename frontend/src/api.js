// API client. All requests are same-origin under /reservation/api/* via CloudFront.
const BASE = '/reservation/api';

async function request(path, options = {}) {
  const res = await fetch(`${BASE}${path}`, {
    headers: { 'Content-Type': 'application/json', ...(options.headers || {}) },
    ...options,
  });
  const text = await res.text();
  const body = text ? JSON.parse(text) : null;
  if (!res.ok) {
    const message = body?.detail || body?.error || `Request failed: ${res.status}`;
    throw new Error(message);
  }
  return body;
}

export const api = {
  health: () => request('/health'),
  listFlights: (params = {}) => {
    const q = new URLSearchParams(
      Object.entries(params).filter(([, v]) => v !== '' && v != null),
    ).toString();
    return request(`/flights${q ? `?${q}` : ''}`);
  },
  createReservation: (payload) =>
    request('/reservations', { method: 'POST', body: JSON.stringify(payload) }),
  listReservations: () => request('/reservations'),
  cancelReservation: (id) => request(`/reservations/${id}`, { method: 'DELETE' }),
};
