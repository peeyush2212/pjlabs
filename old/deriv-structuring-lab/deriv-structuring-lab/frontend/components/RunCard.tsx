import { RunRecord } from "@/lib/api";

export function RunCard({ run }: { run: RunRecord }) {
  return (
    <div className="card p-4">
      <div className="flex flex-wrap items-center justify-between gap-2">
        <div>
          <div className="text-sm text-slate-600">Run ID</div>
          <div className="font-mono text-xs break-all">{run.id}</div>
        </div>
        <div className="text-right">
          <div className="text-sm font-semibold">{run.kind}</div>
          <div className="text-xs text-slate-600">
            {new Date(run.created_at).toLocaleString()}
          </div>
        </div>
      </div>

      <div className="mt-3 grid gap-2">
        <div className="text-xs text-slate-600">Output</div>
        <pre className="overflow-auto rounded-xl bg-slate-950 p-3 text-xs text-slate-100">
          {JSON.stringify(run.output_payload, null, 2)}
        </pre>
      </div>
    </div>
  );
}
