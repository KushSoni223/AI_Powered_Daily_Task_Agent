"use client";

import { FormEvent, useState } from "react";
import { RefreshCw, Sun } from "lucide-react";
import { generateStandup } from "@/src/features/ai/ai.service";
import type { StandupResponse } from "@/src/features/ai/ai.types";

function today() {
  const date = new Date();
  return `${date.getFullYear()}-${String(date.getMonth() + 1).padStart(2, "0")}-${String(date.getDate()).padStart(2, "0")}`;
}

export default function StandupPage() {
  const [date, setDate] = useState(today());
  const [includeOverdue, setIncludeOverdue] = useState(true);
  const [result, setResult] = useState<StandupResponse | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  const submit = async (event: FormEvent) => {
    event.preventDefault();
    setLoading(true);
    setError("");
    try {
      setResult(await generateStandup({ standup_date: date, include_overdue: includeOverdue }));
    } catch {
      setError("Unable to generate the standup.");
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="space-y-6">
      <div><p className="text-sm font-medium text-blue-600">AI DAILY UPDATE</p><h1 className="mt-2 text-2xl font-bold text-slate-900">Daily Standup</h1></div>
      <form onSubmit={submit} className="flex flex-wrap items-end gap-4 rounded-xl border border-slate-200 bg-white p-5">
        <label className="text-sm font-medium text-slate-700">Date<input type="date" value={date} onChange={(e) => setDate(e.target.value)} className="mt-2 block rounded-lg border border-slate-300 px-3 py-2.5" /></label>
        <label className="mb-2 flex items-center gap-2 text-sm text-slate-700"><input type="checkbox" checked={includeOverdue} onChange={(e) => setIncludeOverdue(e.target.checked)} />Include overdue tasks</label>
        <button disabled={loading} className="mb-0 inline-flex h-10 items-center gap-2 rounded-lg bg-blue-600 px-4 text-sm font-medium text-white">{loading ? <RefreshCw className="h-4 w-4 animate-spin" /> : <Sun className="h-4 w-4" />}Generate</button>
      </form>
      {error && <div className="rounded-lg border border-red-200 bg-red-50 p-3 text-sm text-red-700">{error}</div>}
      {result && (
        <div className="space-y-5">
          <section className="grid gap-4 sm:grid-cols-4">{[
            ["Completed", result.total_completed], ["Focus", result.total_focus_tasks], ["Blocked", result.total_blocked], ["Overdue", result.total_overdue],
          ].map(([label, value]) => <div key={String(label)} className="rounded-xl border border-slate-200 bg-white p-5"><p className="text-sm text-slate-500">{label}</p><p className="mt-2 text-2xl font-bold text-slate-900">{value}</p></div>)}</section>
          <section className="rounded-xl border border-slate-200 bg-white p-6"><h2 className="font-semibold text-slate-900">Summary</h2><p className="mt-3 text-sm leading-7 text-slate-600">{result.standup_summary}</p></section>
          {result.recommendations.length > 0 && <section className="rounded-xl border border-slate-200 bg-white p-6"><h2 className="font-semibold text-slate-900">Recommendations</h2><ul className="mt-3 list-disc space-y-2 pl-5 text-sm text-slate-600">{result.recommendations.map((item) => <li key={item}>{item}</li>)}</ul></section>}
        </div>
      )}
    </div>
  );
}
