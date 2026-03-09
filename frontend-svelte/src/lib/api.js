/** Base URL for backend REST API (BFF). Use proxy in dev or env in prod. */
export const API_BASE =
  typeof import.meta.env !== 'undefined' && import.meta.env?.VITE_API_BASE
    ? import.meta.env.VITE_API_BASE
    : '';

export async function api(path, options = {}) {
  const url = path.startsWith('http') ? path : `${API_BASE}${path}`;
  const res = await fetch(url, {
    ...options,
    headers: {
      'Content-Type': 'application/json',
      ...options.headers,
    },
  });
  if (!res.ok) throw new Error(await res.text().catch(() => res.statusText));
  return res.json();
}

export function apiPost(path, body) {
  return api(path, { method: 'POST', body: JSON.stringify(body) });
}
