"use client";

import { useEffect, useMemo, useState } from "react";
import { fetchLatestYieldCurve, TreasuryRefreshResponse } from "@/lib/api";

function tenorToYears(t: string): number | null {
  if (t.endsWith("Y")) return Number(t.slice(0, -1));
  if (t.endsWith("M")) return Number(t.slice(0, -1)) / 12;
  return null;
}

function interpRate(tenors: Record<string, number>, years: number): number | null {
  const pts = Object.entries(tenors)
    .map(([k, v]) => ({ years: tenorToYears(k), rate: v }))
    .filter((p): p is { years: number; rate: number } =>
      typeof p.years === "number" && Number.isFinite(p.years) && Number.isFinite(p.rate)
    )
    .sort((a, b) => a.years - b.years);

  if (pts.length === 0) return null;
  if (years <= pts[0].years) return pts[0].rate;
  if (years >= pts[pts.length - 1].years) return pts[pts.length - 1].rate;

  for (let i = 0; i < pts.length - 1; i++) {
    const a = pts[i];
    const b = pts[i + 1];
    if (years >= a.years && years <= b.years) {
      const w = (years - a.years) / (b.years - a.years);
      return a.rate + w * (b.rate - a.rate);
    }
  }
  return null;
}

export default function ScenarioExplorerPage() {
  const [data, setData] = useState<TreasuryRefreshResponse | null>(null);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const [maturityDays, setMaturityDays] = useState(90);
  const [rateShockBps, setRateShockBps] = useState(25);

  const load = async (refresh: boolean) => {
    setBusy(true);
    setError(null);
    try {
      const d = await fetchLatestYieldCurve(refresh);
      setData(d);
    } catch (e: any) {
      setError(e.message ?? String(e));
    } finally {
      setBusy(false);
    }
  };

  useEffect(() => {
    load(false);
  }, []);

  const implied = useMemo(() => {
    const curve = data?.curve;
    if (!curve) return null;
    const years = maturityDays / 365;
    const rPct = interpRate(curve.tenors, years);
    if (rPct == null) return null;
    const shockedPct = rPct + rateShockBps / 100;
    return { years, rPct, shockedPct };
  }, [data, maturityDays, rateShockBps]);

  const curve = data?.curve;
  const tenorsSorted = useMemo(() => {
    if (!curve) return [] as Array<[string, number]>;
    return Object.entries(curve.tenors).sort((a, b) => {
      const ay = tenorToYears(a[0]) ?? 0;
      const by = tenorToYears(b[0]) ?? 0;
      return ay - by;
    });
  }, [curve]);

  return (
    <div className="grid gap-6">
      <section className="card p-6">
        <h1 className="text-xl font-semibold">Macro → Rates Scenario Explorer</h1>
        <p className="mt-1 text-sm text-slate-600">
          Pulls the latest US Treasury par yield curve from the Treasury XML feed and caches it in your DB.
        </p>

        {error ? (
          <div className="mt-4 rounded-xl border border-red-200 bg-red-50 p-3 text-sm text-red-800">
            {error}
          </div>
        ) : null}

        <div className="mt-4 flex flex-wrap gap-2">
          <button className="button" onClick={() => load(true)} disabled={busy}>
            Refresh Treasury Curve
          </button>
          <button className="button-secondary" onClick={() => load(false)} disabled={busy}>
            Load Cached
          </button>
        </div>

        <div className="mt-5 grid gap-4 lg:grid-cols-2">
          <div className="card p-5">
            <div className="text-sm text-slate-600">Latest curve</div>
            <div className="mt-1 text-lg font-semibold">
              {curve ? `${curve.curve_date} (${curve.source})` : "—"}
            </div>

            <div className="mt-4 grid gap-3">
              <div>
                <div className="label">Maturity (days)</div>
                <input
                  className="input"
                  type="number"
                  value={maturityDays}
                  onChange={(e) => setMaturityDays(Number(e.target.value))}
                />
              </div>
              <div>
                <div className="label">Rate shock (bps)</div>
                <input
                  className="input"
                  type="number"
                  value={rateShockBps}
                  onChange={(e) => setRateShockBps(Number(e.target.value))}
                />
              </div>

              <div className="rounded-xl border border-slate-200 bg-slate-50 p-3 text-sm">
                {implied ? (
                  <div className="grid gap-1">
                    <div>
                      Interpolated r: <span className="font-semibold">{implied.rPct.toFixed(3)}%</span>
                    </div>
                    <div>
                      Shocked r: <span className="font-semibold">{implied.shockedPct.toFixed(3)}%</span>
                    </div>
                    <div className="text-xs text-slate-600">
                      (Use r/100 in the Deal Builder.)
                    </div>
                  </div>
                ) : (
                  <div className="text-slate-600">No curve loaded yet.</div>
                )}
              </div>
            </div>
          </div>

          <div className="card p-5">
            <div className="text-sm text-slate-600">Tenors</div>
            <div className="mt-3 max-h-[360px] overflow-auto rounded-xl border border-slate-200">
              <table className="w-full text-sm">
                <thead className="sticky top-0 bg-white">
                  <tr className="border-b border-slate-200">
                    <th className="px-3 py-2 text-left font-semibold">Tenor</th>
                    <th className="px-3 py-2 text-right font-semibold">Rate (%)</th>
                  </tr>
                </thead>
                <tbody>
                  {tenorsSorted.length === 0 ? (
                    <tr>
                      <td className="px-3 py-2 text-slate-600" colSpan={2}>
                        —
                      </td>
                    </tr>
                  ) : (
                    tenorsSorted.map(([k, v]) => (
                      <tr key={k} className="border-b border-slate-100">
                        <td className="px-3 py-2">{k}</td>
                        <td className="px-3 py-2 text-right">{v.toFixed(3)}</td>
                      </tr>
                    ))
                  )}
                </tbody>
              </table>
            </div>

            <div className="mt-3 text-xs text-slate-500">
              Next: Use this curve directly inside the pricing engine so your option deals are priced off a versioned curve.
            </div>
          </div>
        </div>
      </section>

      <section className="card p-6">
        <h2 className="text-lg font-semibold">What you’ll add next (to look desk-real)</h2>
        <ul className="mt-2 list-disc pl-6 text-slate-700">
          <li>Curve versions + scenario packs (parallel shift, twist, steepener)</li>
          <li>Reprice a saved Run ID under scenarios (store a scenario-run set)</li>
          <li>FX: domestic/foreign curves + forwards from interest parity</li>
        </ul>
      </section>
    </div>
  );
}
