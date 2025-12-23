"use client";

import { useEffect, useMemo, useState } from "react";
import {
  listRuns,
  priceCallSpread,
  priceVanilla,
  RunRecord,
  scenarioReprice,
} from "@/lib/api";
import { RunCard } from "@/components/RunCard";

function num(x: string): number {
  const v = Number(x);
  return Number.isFinite(v) ? v : 0;
}

export default function DealBuilderPage() {
  const [vanilla, setVanilla] = useState({
    option_type: "call" as const,
    spot: 100,
    strike: 100,
    maturity_days: 90,
    r: 0.05,
    q: 0.0,
    vol: 0.2,
  });

  const [spread, setSpread] = useState({
    spot: 100,
    maturity_days: 90,
    r: 0.05,
    q: 0.0,
    vol: 0.2,
    long_strike: 95,
    short_strike: 110,
  });

  const [scenario, setScenario] = useState({
    spot_shift_pct: -5,
    r_shift_bps: 25,
    vol_shift_pct: 10,
  });

  const [runs, setRuns] = useState<RunRecord[]>([]);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const refreshRuns = async () => {
    try {
      const r = await listRuns(10);
      setRuns(r);
    } catch (e: any) {
      setError(e.message ?? String(e));
    }
  };

  useEffect(() => {
    refreshRuns();
  }, []);

  const submitVanilla = async () => {
    setError(null);
    setBusy(true);
    try {
      await priceVanilla(vanilla);
      await refreshRuns();
    } catch (e: any) {
      setError(e.message ?? String(e));
    } finally {
      setBusy(false);
    }
  };

  const submitSpread = async () => {
    setError(null);
    setBusy(true);
    try {
      await priceCallSpread(spread);
      await refreshRuns();
    } catch (e: any) {
      setError(e.message ?? String(e));
    } finally {
      setBusy(false);
    }
  };

  const submitScenario = async () => {
    setError(null);
    setBusy(true);
    try {
      await scenarioReprice({
        base: vanilla,
        scenario,
      });
      await refreshRuns();
    } catch (e: any) {
      setError(e.message ?? String(e));
    } finally {
      setBusy(false);
    }
  };

  return (
    <div className="grid gap-6">
      <section className="card p-6">
        <h1 className="text-xl font-semibold">Deal Builder</h1>
        <p className="mt-1 text-sm text-slate-600">
          Enter deal inputs → run pricing → store an auditable Run ID.
        </p>

        {error ? (
          <div className="mt-4 rounded-xl border border-red-200 bg-red-50 p-3 text-sm text-red-800">
            {error}
          </div>
        ) : null}

        <div className="mt-6 grid gap-6 lg:grid-cols-2">
          <div className="card p-5">
            <div className="flex items-center justify-between">
              <h2 className="text-lg font-semibold">Vanilla Option</h2>
              <button className="button" disabled={busy} onClick={submitVanilla}>
                Price + Save Run
              </button>
            </div>

            <div className="mt-4 grid gap-4 sm:grid-cols-2">
              <div>
                <div className="label">Option Type</div>
                <select
                  className="input"
                  value={vanilla.option_type}
                  onChange={(e) =>
                    setVanilla((s) => ({
                      ...s,
                      option_type: e.target.value as any,
                    }))
                  }
                >
                  <option value="call">Call</option>
                  <option value="put">Put</option>
                </select>
              </div>
              <div>
                <div className="label">Maturity (days)</div>
                <input
                  className="input"
                  type="number"
                  value={vanilla.maturity_days}
                  onChange={(e) =>
                    setVanilla((s) => ({ ...s, maturity_days: num(e.target.value) }))
                  }
                />
              </div>

              <div>
                <div className="label">Spot</div>
                <input
                  className="input"
                  type="number"
                  value={vanilla.spot}
                  onChange={(e) => setVanilla((s) => ({ ...s, spot: num(e.target.value) }))}
                />
              </div>
              <div>
                <div className="label">Strike</div>
                <input
                  className="input"
                  type="number"
                  value={vanilla.strike}
                  onChange={(e) => setVanilla((s) => ({ ...s, strike: num(e.target.value) }))}
                />
              </div>

              <div>
                <div className="label">r (risk-free, decimal)</div>
                <input
                  className="input"
                  type="number"
                  step="0.0001"
                  value={vanilla.r}
                  onChange={(e) => setVanilla((s) => ({ ...s, r: num(e.target.value) }))}
                />
              </div>
              <div>
                <div className="label">q (dividend/foreign, decimal)</div>
                <input
                  className="input"
                  type="number"
                  step="0.0001"
                  value={vanilla.q}
                  onChange={(e) => setVanilla((s) => ({ ...s, q: num(e.target.value) }))}
                />
              </div>

              <div className="sm:col-span-2">
                <div className="label">Vol (decimal)</div>
                <input
                  className="input"
                  type="number"
                  step="0.0001"
                  value={vanilla.vol}
                  onChange={(e) => setVanilla((s) => ({ ...s, vol: num(e.target.value) }))}
                />
              </div>
            </div>

            <div className="mt-4 text-xs text-slate-500">
              Tip: Use your Scenario Explorer to source r from the Treasury curve (v2).
            </div>
          </div>

          <div className="card p-5">
            <div className="flex items-center justify-between">
              <h2 className="text-lg font-semibold">Call Spread</h2>
              <button className="button" disabled={busy} onClick={submitSpread}>
                Price + Save Run
              </button>
            </div>

            <div className="mt-4 grid gap-4 sm:grid-cols-2">
              <div>
                <div className="label">Spot</div>
                <input
                  className="input"
                  type="number"
                  value={spread.spot}
                  onChange={(e) => setSpread((s) => ({ ...s, spot: num(e.target.value) }))}
                />
              </div>
              <div>
                <div className="label">Maturity (days)</div>
                <input
                  className="input"
                  type="number"
                  value={spread.maturity_days}
                  onChange={(e) => setSpread((s) => ({ ...s, maturity_days: num(e.target.value) }))}
                />
              </div>

              <div>
                <div className="label">Long Strike (K1)</div>
                <input
                  className="input"
                  type="number"
                  value={spread.long_strike}
                  onChange={(e) =>
                    setSpread((s) => ({ ...s, long_strike: num(e.target.value) }))
                  }
                />
              </div>
              <div>
                <div className="label">Short Strike (K2)</div>
                <input
                  className="input"
                  type="number"
                  value={spread.short_strike}
                  onChange={(e) =>
                    setSpread((s) => ({ ...s, short_strike: num(e.target.value) }))
                  }
                />
              </div>

              <div>
                <div className="label">r</div>
                <input
                  className="input"
                  type="number"
                  step="0.0001"
                  value={spread.r}
                  onChange={(e) => setSpread((s) => ({ ...s, r: num(e.target.value) }))}
                />
              </div>
              <div>
                <div className="label">q</div>
                <input
                  className="input"
                  type="number"
                  step="0.0001"
                  value={spread.q}
                  onChange={(e) => setSpread((s) => ({ ...s, q: num(e.target.value) }))}
                />
              </div>

              <div className="sm:col-span-2">
                <div className="label">Vol</div>
                <input
                  className="input"
                  type="number"
                  step="0.0001"
                  value={spread.vol}
                  onChange={(e) => setSpread((s) => ({ ...s, vol: num(e.target.value) }))}
                />
              </div>
            </div>

            <div className="mt-4 text-xs text-slate-500">
              v1 assumes same vol for both strikes. v2: vol surface input.
            </div>
          </div>
        </div>

        <div className="mt-6 card p-5">
          <div className="flex items-center justify-between">
            <h2 className="text-lg font-semibold">Scenario Reprice (for the vanilla)</h2>
            <button className="button" disabled={busy} onClick={submitScenario}>
              Run Scenario + Save
            </button>
          </div>

          <div className="mt-4 grid gap-4 sm:grid-cols-3">
            <div>
              <div className="label">Spot shift (%)</div>
              <input
                className="input"
                type="number"
                value={scenario.spot_shift_pct}
                onChange={(e) =>
                  setScenario((s) => ({ ...s, spot_shift_pct: num(e.target.value) }))
                }
              />
            </div>
            <div>
              <div className="label">Rate shift (bps)</div>
              <input
                className="input"
                type="number"
                value={scenario.r_shift_bps}
                onChange={(e) =>
                  setScenario((s) => ({ ...s, r_shift_bps: num(e.target.value) }))
                }
              />
            </div>
            <div>
              <div className="label">Vol shift (%)</div>
              <input
                className="input"
                type="number"
                value={scenario.vol_shift_pct}
                onChange={(e) =>
                  setScenario((s) => ({ ...s, vol_shift_pct: num(e.target.value) }))
                }
              />
            </div>
          </div>

          <div className="mt-3 text-xs text-slate-500">
            Saves base vs shocked outputs and deltas as a run.
          </div>
        </div>
      </section>

      <section className="grid gap-3">
        <div className="flex items-center justify-between">
          <h2 className="text-lg font-semibold">Recent Runs</h2>
          <button className="button-secondary" onClick={refreshRuns} disabled={busy}>
            Refresh
          </button>
        </div>
        <div className="grid gap-3">
          {runs.length === 0 ? (
            <div className="text-sm text-slate-600">No runs yet.</div>
          ) : (
            runs.map((r) => <RunCard key={r.id} run={r} />)
          )}
        </div>
      </section>
    </div>
  );
}
