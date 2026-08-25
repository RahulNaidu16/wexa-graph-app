const API_BASE = import.meta.env.VITE_API_BASE || "http://localhost:8000/api";

class ApiError extends Error {
  constructor(message, status) {
    super(message);
    this.status = status;
  }
}

async function request(path, params = {}) {
  const url = new URL(`${API_BASE}${path}`);
  Object.entries(params).forEach(([k, v]) => {
    if (v !== undefined && v !== null && v !== "") url.searchParams.set(k, v);
  });

  let res;
  try {
    res = await fetch(url.toString());
  } catch (err) {
    throw new ApiError(
      "Can't reach the backend API. Is the Django server running?",
      0
    );
  }

  const body = await res.json().catch(() => ({}));

  if (res.status === 503) {
    throw new ApiError(
      body.error || body.detail || "CognoDB is unreachable right now.",
      503
    );
  }
  if (!res.ok) {
    throw new ApiError(body.error || `Request failed (${res.status})`, res.status);
  }
  return body;
}

export const api = {
  health: () => request("/health/"),
  stats: () => request("/stats/"),
  graphSample: (limit) => request("/graph-sample/", { limit }),
  students: (q) => request("/students/", { q }),
  alumni: (q, company_id) => request("/alumni/", { q, company_id }),
  companies: () => request("/companies/"),
  referralCandidates: (student_id, company_id) =>
    request("/referral-candidates/", { student_id, company_id }),
  referralPath: (student_id, company_id) =>
    request("/referral-path/", { student_id, company_id }),
  skillGap: (student_id, role_id) => request("/skill-gap/", { student_id, role_id }),
  interviewExperiences: (role_id) => request("/interview-experiences/", { role_id }),
};

export { ApiError };
