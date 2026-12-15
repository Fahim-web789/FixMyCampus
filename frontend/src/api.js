// Single place that knows where the API lives.
//
// The bundled app (nginx) talks to /api on the same origin, so there is no CORS
// and no hard-coded localhost port. For `npm run dev`, vite.config.js proxies
// /api to http://localhost:8000.
const API_BASE = (import.meta.env.VITE_API_BASE || "/api").replace(/\/+$/, "");

async function request(url, options) {
  let res;
  try {
    res = await fetch(url, options);
  } catch (err) {
    throw new Error("Cannot reach the server. Is the backend running?");
  }

  const text = await res.text();
  let data = null;
  if (text) {
    try {
      data = JSON.parse(text);
    } catch {
      data = text;
    }
  }

  if (!res.ok) {
    const detail =
      data && typeof data === "object" && data.detail
        ? typeof data.detail === "string"
          ? data.detail
          : JSON.stringify(data.detail)
        : `Request failed (${res.status})`;
    throw new Error(detail);
  }

  return data;
}

export const api = {
  base: API_BASE,

  listTickets: () => request(`${API_BASE}/tickets`),

  searchTickets: (query, mode = "semantic") =>
    request(
      `${API_BASE}/tickets/search?q=${encodeURIComponent(query)}&mode=${mode}`
    ),

  createTicket: (payload) =>
    request(`${API_BASE}/tickets`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(payload),
    }),

  findDuplicates: ({ text, campus, apartment, buildingNo }) => {
    const params = new URLSearchParams({ text });
    if (campus) params.set("campus", campus);
    if (apartment) params.set("apartment", apartment);
    if (buildingNo) params.set("building_no", String(buildingNo));
    return request(`${API_BASE}/tickets/search-duplicates?${params.toString()}`);
  },
};
