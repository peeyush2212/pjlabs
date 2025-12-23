export const API_BASE =
  process.env.NEXT_PUBLIC_API_BASE_URL ?? "http://localhost:8000";

export type OptionType = "call" | "put";

export interface Greeks {
  delta: number;
  gamma: number;
  vega: number;
  theta: number;
  rho: number;
}

export interface VanillaOptionResponse {
  price: number;
  greeks: Greeks;
  model: string;
}

export interface RunRecord {
  id: string;
  created_at: string;
  kind: string;
  input_payload: any;
  output_payload: any;
}

export interface RunCreatedResponse {
  run: RunRecord;
}

export interface YieldCurve {
  curve_date: string;
  tenors: Record<string, number>;
  source: string;
}

export interface TreasuryRefreshResponse {
  status: string;
  curve?: YieldCurve;
}

async function reqJSON<T>(path: string, init?: RequestInit): Promise<T> {
  const res = await fetch(`${API_BASE}${path}`, {
    ...init,
    headers: {
      "Content-Type": "application/json",
      ...(init?.headers ?? {}),
    },
    cache: "no-store",
  });

  if (!res.ok) {
    const text = await res.text();
    throw new Error(`API ${res.status}: ${text}`);
  }

  return (await res.json()) as T;
}

export function priceVanilla(payload: {
  option_type: OptionType;
  spot: number;
  strike: number;
  maturity_days: number;
  r: number;
  q: number;
  vol: number;
}): Promise<RunCreatedResponse> {
  return reqJSON<RunCreatedResponse>("/pricing/vanilla", {
    method: "POST",
    body: JSON.stringify({ kind: "vanilla_option", ...payload }),
  });
}

export function priceCallSpread(payload: {
  spot: number;
  maturity_days: number;
  r: number;
  q: number;
  vol: number;
  long_strike: number;
  short_strike: number;
}): Promise<RunCreatedResponse> {
  return reqJSON<RunCreatedResponse>("/pricing/call-spread", {
    method: "POST",
    body: JSON.stringify({ kind: "call_spread", ...payload }),
  });
}

export function scenarioReprice(payload: {
  base: {
    option_type: OptionType;
    spot: number;
    strike: number;
    maturity_days: number;
    r: number;
    q: number;
    vol: number;
  };
  scenario: {
    spot_shift_pct?: number;
    r_shift_bps?: number;
    vol_shift_pct?: number;
  };
}): Promise<RunCreatedResponse> {
  return reqJSON<RunCreatedResponse>("/pricing/scenario/reprice", {
    method: "POST",
    body: JSON.stringify(payload),
  });
}

export function listRuns(limit = 20, kind?: string): Promise<RunRecord[]> {
  const qs = new URLSearchParams({ limit: String(limit) });
  if (kind) qs.set("kind", kind);
  return reqJSON<RunRecord[]>(`/runs?${qs.toString()}`);
}

export function fetchLatestYieldCurve(refresh = false): Promise<TreasuryRefreshResponse> {
  const qs = new URLSearchParams({ refresh: String(refresh) });
  return reqJSON<TreasuryRefreshResponse>(`/macro/treasury/yield-curve/latest?${qs.toString()}`);
}
