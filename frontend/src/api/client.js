const BASE = "/api";

let token = localStorage.getItem("token") || null;

export function setToken(t) {
  token = t;
  if (t) localStorage.setItem("token", t);
  else localStorage.removeItem("token");
}

export function getToken() {
  return token;
}

async function request(path, options = {}) {
  const headers = { ...(options.headers || {}) };
  if (token) headers.Authorization = `Bearer ${token}`;
  if (options.body && !(options.body instanceof FormData)) {
    headers["Content-Type"] = "application/json";
    options.body = JSON.stringify(options.body);
  }
  const res = await fetch(`${BASE}${path}`, { ...options, headers });
  if (!res.ok) {
    const err = await res.json().catch(() => ({ detail: res.statusText }));
    throw new Error(err.detail || "Error de servidor");
  }
  return res.json();
}

export const api = {
  registro: (datos) => request("/auth/registro", { method: "POST", body: datos }),
  login: (datos) => request("/auth/login", { method: "POST", body: datos }),
  lotes: () => request("/lotes"),
  crearLote: (datos) => request("/lotes", { method: "POST", body: datos }),
  vuelos: (loteId) => request(`/lotes/${loteId}/vuelos`),
  crearVuelo: (loteId, datos) =>
    request(`/lotes/${loteId}/vuelos`, { method: "POST", body: datos }),
  subirArchivo: (loteId, vueloId, archivo) => {
    const form = new FormData();
    form.append("archivo", archivo);
    return request(`/ingesta/lotes/${loteId}/vuelos/${vueloId}/upload`, {
      method: "POST",
      body: form,
    });
  },
  analizar: (vueloId, indice) =>
    request(`/ingesta/vuelos/${vueloId}/analizar?indice=${indice}`, { method: "POST" }),
  estado: (analisisId) => request(`/ingesta/analisis/${analisisId}/estado`),
  diagnostico: (analisisId) => request(`/diagnostico/analisis/${analisisId}`),
  geojsonUrl: (analisisId) => request(`/reportes/analisis/${analisisId}/geojson`),
};
