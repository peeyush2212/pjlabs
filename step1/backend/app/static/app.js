function toNumber(value) {
  const n = Number(value);
  if (Number.isNaN(n)) {
    return null;
  }
  return n;
}

function fmt(x) {
  if (x === null || x === undefined) return '—';
  if (typeof x !== 'number') return String(x);
  return x.toFixed(6);
}

async function price(payload) {
  const res = await fetch('/api/v1/pricing/vanilla', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(payload),
  });

  const text = await res.text();
  let json;
  try { json = JSON.parse(text); } catch (_) {
    throw new Error('Non-JSON response:\n' + text);
  }

  if (!res.ok) {
    const msg = json?.detail ? JSON.stringify(json.detail) : JSON.stringify(json);
    throw new Error(msg);
  }

  return json;
}

function setText(id, v) {
  const el = document.getElementById(id);
  if (el) el.textContent = v;
}

function setStatus(msg) {
  setText('status', msg);
}

document.addEventListener('DOMContentLoaded', () => {
  const form = document.getElementById('pricing-form');
  const btn = document.getElementById('run-btn');

  form.addEventListener('submit', async (e) => {
    e.preventDefault();

    const fd = new FormData(form);

    const payload = {
      spot: toNumber(fd.get('spot')),
      strike: toNumber(fd.get('strike')),
      rate: toNumber(fd.get('rate')),
      dividend_yield: toNumber(fd.get('dividend_yield')),
      volatility: toNumber(fd.get('volatility')),
      time_to_maturity_years: toNumber(fd.get('time_to_maturity_years')),
      option_type: String(fd.get('option_type')),
      quantity: toNumber(fd.get('quantity')),
    };

    // Basic client-side validation
    for (const [k, v] of Object.entries(payload)) {
      if (v === null || v === '' || v === undefined) {
        setStatus(`Missing/invalid field: ${k}`);
        return;
      }
    }

    btn.disabled = true;
    setStatus('Running...');

    try {
      const out = await price(payload);

      setText('premium-unit', fmt(out.premium_per_unit));
      setText('premium-total', fmt(out.premium_total));
      setText('run-id', out.run_id);

      setText('g-delta', fmt(out.greeks.delta));
      setText('g-gamma', fmt(out.greeks.gamma));
      setText('g-vega', fmt(out.greeks.vega));
      setText('g-theta', fmt(out.greeks.theta));
      setText('g-rho', fmt(out.greeks.rho));

      setText('raw', JSON.stringify(out, null, 2));
      setStatus(`Done. Created at ${out.created_at_utc}`);
    } catch (err) {
      setStatus('Error: ' + String(err.message || err));
      setText('raw', String(err.stack || err));
    } finally {
      btn.disabled = false;
    }
  });
});
