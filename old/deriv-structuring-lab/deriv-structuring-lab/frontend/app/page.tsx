import Link from "next/link";

export default function Home() {
  return (
    <div className="grid gap-6">
      <section className="card p-6">
        <h1 className="text-2xl font-bold">Desk-style pricing and scenario workbench</h1>
        <p className="mt-2 text-slate-700">
          This app stores every run with a Run ID so you can reproduce results, export a report,
          and compare scenarios.
        </p>
        <div className="mt-4 flex flex-wrap gap-2">
          <Link className="button" href="/deal-builder">
            Open Deal Builder
          </Link>
          <Link className="button-secondary" href="/scenario-explorer">
            Open Scenario Explorer
          </Link>
        </div>
      </section>

      <section className="card p-6">
        <h2 className="text-xl font-semibold">What’s in v1</h2>
        <ul className="mt-2 list-disc pl-6 text-slate-700">
          <li>Vanilla option pricing + Greeks (stored as runs)</li>
          <li>Call spread pricing (two-leg structure)</li>
          <li>Treasury yield curve fetch + cache (for macro context)</li>
          <li>Scenario repricing (spot / rates / vol shocks)</li>
        </ul>
        <p className="mt-3 text-sm text-slate-600">
          Next: add curve interpolation → pick the rate from the Treasury curve based on maturity,
          term-sheet PDF, and a lifecycle cashflow view.
        </p>
      </section>
    </div>
  );
}
