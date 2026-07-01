// Centralized API client for the BOM Generator backend.
const BASE_URL = import.meta.env.VITE_API_URL || "http://localhost:8000";

export async function uploadPdf(file) {
  const form = new FormData();
  form.append("file", file);
  const res = await fetch(`${BASE_URL}/jobs`, {
    method: "POST",
    body: form,
  });
  if (!res.ok) {
    const msg = await safeError(res);
    throw new Error(msg);
  }
  return res.json(); // { job_id }
}

export async function getJob(jobId) {
  const res = await fetch(`${BASE_URL}/jobs/${jobId}`);
  if (!res.ok) throw new Error(`Job not found (status ${res.status}).`);
  return res.json();
}

export function downloadUrl(jobId) {
  return `${BASE_URL}/jobs/${jobId}/download`;
}

async function safeError(res) {
  try {
    const data = await res.json();
    return data.detail || `Request failed (status ${res.status}).`;
  } catch {
    return `Request failed (status ${res.status}).`;
  }
}
