"use client";

import { FormEvent, useState } from "react";
import { AlertTriangle, RefreshCw } from "lucide-react";
import { analyzeTaskRisks } from "@/src/features/ai/ai.service";
import type { TaskRiskResponse } from "@/src/features/ai/ai.types";

function today() {
  const date = new Date();
  return `${date.getFullYear()}-${String(date.getMonth() + 1).padStart(2, "0")}-${String(date.getDate()).padStart(2, "0")}`;
}

const colors = {
  low: "bg-green-100 text-green-700",
  medium: "bg-yellow-100 text-yellow-700",
  high: "bg-orange-100 text-orange-700",
  critical: "bg-red-100 text-red-700",
};

export default function RiskPage() {
  const [date, setDate] = useState(today());
  const [includeCompleted, setIncludeCompleted] = useState(false);
  const [result, setResult] = useState<TaskRiskResponse | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  const submit = async (event: FormEvent) => {
    event.preventDefault();
    setLoading(true);
    setError("");
    try {
      setResult(await analyzeTaskRisks({ analysis_date: date, include_completed: includeCompleted }));
    } catch {
      setError("Unable to analyze task risks.");
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="space-y-6">
      <div><p className="text-sm font-medium text-red-600">AI RISK DETECTION</p><h1 className="mt-2 text-2xl font-bold text-slate-900">Task Risk Analysis</h1></div>
      <form onSubmit={submit} className="flex flex-wrap items-end gap-4 rounded-xl border border-slate-200 bg-white p-5">
        <label className="text-sm font-medium text-slate-700">Analysis date<input type="date" value={date} onChange={(e) => setDate(e.target.value)} className="mt-2 block rounded-lg border border-slate-300 px-3 py-2.5" /></label>
        <label className="mb-2 flex items-center gap-2 text-sm text-slate-700"><input type="checkbox" checked={includeCompleted} onChange={(e) => setIncludeCompleted(e.target.checked)} />Include completed tasks</label>
        <button disabled={loading} className="mb-0 inline-flex h-10 items-center gap-2 rounded-lg bg-red-600 px-4 text-sm font-medium text-white">{loading ? <RefreshCw className="h-4 w-4 animate-spin" /> : <AlertTriangle className="h-4 w-4" />}Analyze</button>
      </form>
      {error && <div className="rounded-lg border border-red-200 bg-red-50 p-3 text-sm text-red-700">{error}</div>}
      {result && (
        <div className="space-y-5">
          <section className="rounded-xl border border-slate-200 bg-white p-6"><p className="text-sm text-slate-500">{result.total_tasks_analyzed} tasks analyzed</p><p className="mt-3 text-sm leading-7 text-slate-700">{result.overall_risk_summary}</p></section>
          {result.risky_tasks.map((task) => (
            <div key={task.task_id} className="rounded-xl border border-slate-200 bg-white p-5">
              <div className="flex flex-wrap items-center justify-between gap-3"><h2 className="font-semibold text-slate-900">{task.task_title}</h2><span className={`rounded-full px-3 py-1 text-xs font-semibold ${colors[task.risk_level]}`}>{task.risk_level} · {task.risk_score}</span></div>
              <p className="mt-3 text-sm text-slate-600">{task.reasoning}</p>
              {task.recommended_actions.length > 0 && <p className="mt-3 text-xs font-medium text-blue-700">Actions: {task.recommended_actions.join("; ")}</p>}
            </div>
          ))}
        </div>
      )}
    </div>
  );
}
