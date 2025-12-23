(function () {
  const apiStatus = document.getElementById("apiStatus");
  const form = document.getElementById("pricingForm");
  const runBtn = document.getElementById("runBtn");
  const errorBox = document.getElementById("errorBox");
  const emptyState = document.getElementById("emptyState");
  const results = document.getElementById("results");
  const rawJson = document.getElementById("rawJson");

  const fields = {
    optionType: document.getElementById("optionType"),
    quantity: document.getElementById("quantity"),
    spot: document.getElementById("spot"),
    strike: document.getElementById("strike"),
    rate: document.getElementById("rate"),
    dividend: document.getElementById("dividend"),
    vol: document.getElementById("vol"),
    tte: document.getElementById("tte"),
  };

  const out = {
    runId: document.getElementById("runId"),
    pricePerUnit: document.getElementById("pricePerUnit"),
    priceTotal: document.getElementById("priceTotal"),
    gDelta: document.getElementById("gDelta"),
    gGamma: document.getElementById("gGamma"),
    gVega: document.getElementById("gVega"),
    gTheta: document.getElementById("gTheta"),
    gRho: document.getElementById("gRho"),
  };

  let lastPayload = null;

  function fmt(x, decimals = 6) {
    if (typeof x !== "number" || !Number.isFinite(x)) return "—";
    const abs = Math.abs(x);
    if (abs >= 1000) return x.toFixed(2);
    if (abs >= 1) return x.toFixed(4);
    return x.toFixed(decimals);
  }

  function showError(msg) {
    errorBox.hidden = false;
    errorBox.textContent = msg;
  }

  function clearError() {
    errorBox.hidden = true;
    errorBox.textContent = "";
  }

  async function checkHealth() {
    try {
      const r = await fetch("/health");
      if (!r.ok) throw new Error("Health check failed");
      const j = await r.json();
      if (j.status !== "ok") throw new Error("Unexpected health status");
      apiStatus.textContent = "API: online";
      apiStatus.style.borderColor = "rgba(122, 168, 255, 0.42)";
      apiStatus.style.color = "rgba(255,255,255,0.80)";
    } catch (e) {
      apiStatus.textContent = "API: offline";
      apiStatus.style.borderColor = "rgba(255, 90, 122, 0.55)";
      apiStatus.style.color = "rgba(255,255,255,0.80)";
    }
  }

  function setLoading(isLoading) {
    if (isLoading) {
      runBtn.classList.add("loading");
      runBtn.disabled = true;
    } else {
      runBtn.classList.remove("loading");
      runBtn.disabled = false;
    }
  }

  function readNumber(el) {
    const v = parseFloat(el.value);
    if (Number.isNaN(v)) return null;
    return v;
  }

  function buildRequest() {
    const req = {
      option_type: fields.optionType.value,
      quantity: readNumber(fields.quantity),
      spot: readNumber(fields.spot),
      strike: readNumber(fields.strike),
      rate: readNumber(fields.rate),
      dividend_yield: readNumber(fields.dividend),
      vol: readNumber(fields.vol),
      time_to_expiry: readNumber(fields.tte),
    };

    // Basic client-side validation (server validates too)
    for (const [k, v] of Object.entries(req)) {
      if (v === null && k !== "option_type") {
        throw new Error(`Missing or invalid number: ${k}`);
      }
    }

    return req;
  }

  function render(responseJson) {
    lastPayload = responseJson;

    emptyState.hidden = true;
    results.hidden = false;

    out.runId.textContent = responseJson.run_id;
    out.pricePerUnit.textContent = fmt(responseJson.price_per_unit);
    out.priceTotal.textContent = fmt(responseJson.price_total);

    const g = responseJson.greeks;
    out.gDelta.textContent = fmt(g.delta);
    out.gGamma.textContent = fmt(g.gamma);
    out.gVega.textContent = fmt(g.vega);
    out.gTheta.textContent = fmt(g.theta);
    out.gRho.textContent = fmt(g.rho);

    rawJson.textContent = JSON.stringify(responseJson, null, 2);
  }

  async function runPricing() {
    clearError();
    setLoading(true);

    try {
      const req = buildRequest();
      const resp = await fetch("/api/v1/pricing/vanilla", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(req),
      });

      const data = await resp.json().catch(() => null);
      if (!resp.ok) {
        const msg = data?.detail ? String(data.detail) : `HTTP ${resp.status}`;
        throw new Error(msg);
      }

      render(data);
    } catch (e) {
      showError(e?.message ? String(e.message) : "Something went wrong");
    } finally {
      setLoading(false);
    }
  }

  form.addEventListener("submit", (e) => {
    e.preventDefault();
    runPricing();
  });

  document.getElementById("exampleBtn").addEventListener("click", () => {
    fields.optionType.value = "call";
    fields.quantity.value = "10";
    fields.spot.value = "100";
    fields.strike.value = "105";
    fields.rate.value = "0.04";
    fields.dividend.value = "0.00";
    fields.vol.value = "0.22";
    fields.tte.value = "0.75";
    clearError();
  });

  document.getElementById("copyBtn").addEventListener("click", async () => {
    if (!lastPayload) return;
    try {
      await navigator.clipboard.writeText(JSON.stringify(lastPayload, null, 2));
      apiStatus.textContent = "Copied output";
      setTimeout(checkHealth, 900);
    } catch (e) {
      showError("Copy failed (clipboard permissions)");
    }
  });

  checkHealth();
})();
