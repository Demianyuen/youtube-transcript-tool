const API_BASE =
  process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000";

export async function fetchTranscript(videoId, lang = null) {
  const params = lang ? `?lang=${encodeURIComponent(lang)}` : "";
  const url = `${API_BASE}/api/transcript/${videoId}${params}`;

  const res = await fetch(url);
  const json = await res.json();

  if (!res.ok) {
    const detail = json.detail || json;
    throw detail;
  }

  return json;
}

export async function fetchLanguages(videoId) {
  const url = `${API_BASE}/api/languages/${videoId}`;

  const res = await fetch(url);
  const json = await res.json();

  if (!res.ok) {
    const detail = json.detail || json;
    throw detail;
  }

  return json;
}

export function getExportUrl(videoId, format, lang = null) {
  const params = new URLSearchParams({ format });
  if (lang) params.set("lang", lang);
  return `${API_BASE}/api/export/${videoId}?${params.toString()}`;
}
