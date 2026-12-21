"use client";

import { FormEvent, useState } from "react";
import { CalendarCheck, RefreshCw } from "lucide-react";
import { generateDailyPlan } from "@/src/features/ai/ai.service";
import type { DailyPlanResponse } from "@/src/features/ai/ai.types";

function today() {
  const date = new Date();
  return `${date.getFullYear()}-${String(date.getMonth() + 1).padStart(2, "0")}-${String(date.getDate()).padStart(2, "0")}`;
}

export default function PlanningPage() {
  const [date, setDate] = useState(today());
  const [hours, setHours] = useState("8");
  const [startTime, setStartTime] = useState("09:00");
  const [result, setResult] = useState<DailyPlanResponse | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  const submit = async (event: FormEvent) => {
    event.preventDefault();
    setLoading(true);
    setError("");
    try {
      setResult(await generateDailyPlan({
        planning_date: date,
        available_hours: Number(hours),
        work_start_time: startTime,
      }));
    } catch {
      setError("Unable to generate your daily plan.");
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="space-y-6">
      <div>
        <p className="text-sm font-medium text-blue-600">AI PLANNING</p>
        <h1 className="mt-2 text-2xl font-bold text-slate-900">Daily Plan</h1>
      </div>
      <form onSubmit={submit} className="grid gap-4 rounded-xl border border-slate-200 bg-white p-5 shadow-sm sm:grid-cols-4">
        <label className="text-sm font-medium text-slate-700">Planning date<input type="date" value={date} onChange={(e) => setDate(e.target.value)} className="mt-2 w-full rounded-lg border border-slate-300 px-3 py-2.5" /></label>
        <label className="text-sm font-medium text-slate-700">Available hours<input type="number" min="0.1" max="24" step="0.5" value={hours} onChange={(e) => setHours(e.target.value)} className="mt-2 w-full rounded-lg border border-slate-300 px-3 py-2.5" /></label>
        <label className="text-sm font-medium text-slate-700">Start time<input type="time" value={startTime} onChange={(e) => setStartTime(e.target.value)} className="mt-2 w-full rounded-lg border border-slate-300 px-3 py-2.5" /></label>
        <button disabled={loading} className="mt-6 inline-flex h-10 items-center justify-center gap-2 rounded-lg bg-blue-600 text-sm font-medium text-white">
          {loading ? <RefreshCw className="h-4 w-4 animate-spin" /> : <CalendarCheck className="h-4 w-4" />} Generate
        </button>
      </form>
      {error && <div className="rounded-lg border border-red-200 bg-red-50 p-3 text-sm text-red-700">{error}</div>}
      {result && (
        <section className="space-y-4">
          <div className="rounded-xl border border-slate-200 bg-white p-5">
            <p className="text-sm text-slate-500">{result.planned_hours} of {result.available_hours} hours planned</p>
            <p className="mt-2 text-sm leading-6 text-slate-700">{result.summary}</p>
          </div>
          {result.tasks.map((task) => (
            <div key={task.task_id} className="rounded-xl border border-slate-200 bg-white p-5">
              <div className="flex justify-between gap-4"><h2 className="font-semibold text-slate-900">{task.title}</h2><span className="text-sm text-blue-700">{task.start_time} - {task.end_time}</span></div>
              <p className="mt-2 text-sm text-slate-600">{task.reason}</p>
            </div>
          ))}
        </section>
      )}
    </div>
  );
}
