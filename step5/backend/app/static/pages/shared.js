export const UI_VERSION = "0.5";

export function fmt(x, decimals = 6) {
  if (typeof x !== "number" || !Number.isFinite(x)) return "—";
  const abs = Math.abs(x);
  if (abs >= 1000) return x.toFixed(2);
  if (abs >= 1) return x.toFixed(4);
  return x.toFixed(decimals);
}

export function setActiveNav(pathname) {
  document.querySelectorAll(".nav-link").forEach((a) => {
    const href = a.getAttribute("href");
    a.classList.toggle("active", href === pathname);
  });
}

export async function checkHealth() {
  const apiStatus = document.getElementById("apiStatus");
  try {
    const r = await fetch("/health");
    if (!r.ok) throw new Error("health not ok");
    const j = await r.json();
    if (j.status !== "ok") throw new Error("unexpected health payload");

    apiStatus.textContent = "API: online";
    apiStatus.style.borderColor = "rgba(122, 168, 255, 0.42)";
    apiStatus.style.color = "rgba(255,255,255,0.80)";
  } catch (e) {
    apiStatus.textContent = "API: offline";
    apiStatus.style.borderColor = "rgba(255, 90, 122, 0.55)";
    apiStatus.style.color = "rgba(255,255,255,0.80)";
  }
}

export function setLoading(btnEl, isLoading) {
  if (!btnEl) return;
  if (isLoading) {
    btnEl.classList.add("loading");
    btnEl.disabled = true;
  } else {
    btnEl.classList.remove("loading");
    btnEl.disabled = false;
  }
}

export function showError(boxEl, message) {
  if (!boxEl) return;
  boxEl.hidden = false;
  boxEl.textContent = message;
}

export function clearError(boxEl) {
  if (!boxEl) return;
  boxEl.hidden = true;
  boxEl.textContent = "";
}

export async function postJson(url, payload) {
  const resp = await fetch(url, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(payload),
  });

  const data = await resp.json().catch(() => null);
  if (!resp.ok) {
    const msg = data?.detail ? String(data.detail) : `HTTP ${resp.status}`;
    throw new Error(msg);
  }
  return data;
}


export async function putJson(url, payload) {
  const res = await fetch(url, {
    method: "PUT",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(payload),
  });
  if (!res.ok) {
    const txt = await res.text();
    throw new Error(`${res.status} ${res.statusText}: ${txt}`);
  }
  return await res.json();
}

export function mountHtml(viewEl, html) {
  viewEl.innerHTML = html;
}


export async function getJson(url) {
  const resp = await fetch(url, { method: "GET" });
  const data = await resp.json().catch(() => null);
  if (!resp.ok) {
    const msg = data?.detail ? String(data.detail) : `HTTP ${resp.status}`;
    throw new Error(msg);
  }
  return data;
}

export async function uploadFile(url, file) {
  const form = new FormData();
  form.append("file", file);

  const resp = await fetch(url, { method: "POST", body: form });
  const data = await resp.json().catch(() => null);
  if (!resp.ok) {
    const msg = data?.detail ? String(data.detail) : `HTTP ${resp.status}`;
    throw new Error(msg);
  }
  return data;
}
