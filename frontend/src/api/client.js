/**
 * The API lives on the same origin under /api (Vercel Function in production,
 * Vite dev proxy locally), so all paths are relative.
 */
const REQUEST_TIMEOUT_MS = 90_000;

export function apiUrl(path) {
  return path.startsWith("/") ? path : `/${path}`;
}

async function fetchWithTimeout(url, options = {}, timeoutMs) {
  const ctrl = new AbortController();
  const t = setTimeout(() => ctrl.abort(), timeoutMs);
  try {
    return await fetch(url, { ...options, signal: ctrl.signal });
  } finally {
    clearTimeout(t);
  }
}

async function parseError(res) {
  try {
    const j = await res.json();
    if (j.detail) {
      return typeof j.detail === "string" ? j.detail : JSON.stringify(j.detail);
    }
  } catch {
    /* ignore */
  }
  return res.statusText || "Request failed";
}

function isAbort(e) {
  return e?.name === "AbortError";
}

async function request(path, options = {}) {
  let res;
  try {
    res = await fetchWithTimeout(apiUrl(path), options, REQUEST_TIMEOUT_MS);
  } catch (e) {
    if (isAbort(e)) throw new Error("Request timed out. Please try again.");
    throw e;
  }
  if (!res.ok) throw new Error(await parseError(res));
  return res.json();
}

export async function createSession(payload) {
  return request("/api/sessions", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(payload),
  });
}

export async function submitAnswer(sessionId, questionOrder, audioBlob, filename = "answer.webm") {
  const fd = new FormData();
  fd.append("question_order", String(questionOrder));
  fd.append("audio", audioBlob, filename);
  return request(`/api/sessions/${sessionId}/answers`, { method: "POST", body: fd });
}

export async function submitAnswerText(sessionId, questionOrder, transcript) {
  return request(`/api/sessions/${sessionId}/answers-text`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ question_order: questionOrder, transcript }),
  });
}

export async function listSessions() {
  return request("/api/sessions");
}

export async function getSession(sessionId) {
  return request(`/api/sessions/${sessionId}`);
}

export async function getSessionFullSummary(sessionId) {
  return request(`/api/sessions/${sessionId}/summary`);
}

export async function getImprovementSeries() {
  return request("/api/sessions/improvement-series");
}
