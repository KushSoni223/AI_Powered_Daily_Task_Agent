"use client";

import { FormEvent, useState } from "react";
import { AlertCircle, BarChart3, RefreshCw, Target } from "lucide-react";
import {
  getProductivityInsights,
  ProductivityInsightsResponse,
} from "@/src/features/productivity/productivity.service";

function localDate(offsetDays = 0): string {
  const date = new Date();
  date.setDate(date.getDate() + offsetDays);
  return `${date.getFullYear()}-${String(date.getMonth() + 1).padStart(2, "0")}-${String(date.getDate()).padStart(2, "0")}`;
}

export default function ProductivityPage() {
  const [startDate, setStartDate] = useState(localDate(-6));
  const [endDate, setEndDate] = useState(localDate());
  const [result, setResult] = useState<ProductivityInsightsResponse | null>(null);
  const [isLoading, setIsLoading] = useState(false);
  const [error, setError] = useState("");

  const loadInsights = async (event?: FormEvent<HTMLFormElement>) => {
    event?.preventDefault();
    if (startDate > endDate) {
      setError("Start date cannot be after the end date.");
      return;
    }

    setIsLoading(true);
    setError("");

    try {
      setResult(
        await getProductivityInsights({
          start_date: startDate,
          end_date: endDate,
        })
      );
    } catch {
      setError("Unable to generate productivity insights.");
    } finally {
      setIsLoading(false);
    }
  };

  return (
    <div className="space-y-6">
      <div>
        <p className="text-sm font-medium text-blue-600">WORK PERFORMANCE</p>
        <h1 className="mt-2 text-2xl font-bold text-slate-900">Productivity</h1>
        <p className="mt-1 text-sm text-slate-500">
          Review progress and generate insights for a selected date range.
        </p>
      </div>

      <form onSubmit={loadInsights} className="rounded-xl border border-slate-200 bg-white p-5 shadow-sm">
        <div className="grid gap-4 sm:grid-cols-[1fr_1fr_auto] sm:items-end">
          <div>
            <label className="mb-2 block text-sm font-medium text-slate-700">Start date</label>
            <input type="date" value={startDate} onChange={(event) => setStartDate(event.target.value)} className="w-full rounded-lg border border-slate-300 px-3 py-2.5 text-sm" />
          </div>
          <div>
            <label className="mb-2 block text-sm font-medium text-slate-700">End date</label>
            <input type="date" value={endDate} onChange={(event) => setEndDate(event.target.value)} className="w-full rounded-lg border border-slate-300 px-3 py-2.5 text-sm" />
          </div>
          <button type="submit" disabled={isLoading} className="inline-flex h-10 items-center justify-center gap-2 rounded-lg bg-blue-600 px-4 text-sm font-medium text-white hover:bg-blue-700 disabled:opacity-50">
            {isLoading ? <RefreshCw className="h-4 w-4 animate-spin" /> : <BarChart3 className="h-4 w-4" />}
            Generate
          </button>
        </div>
      </form>

      {error && (
        <div className="flex items-center gap-2 rounded-lg border border-red-200 bg-red-50 p-4 text-sm text-red-700">
          <AlertCircle className="h-4 w-4" />
          {error}
        </div>
      )}

      {!result && !isLoading ? (
        <div className="rounded-xl border border-dashed border-slate-300 bg-white p-12 text-center">
          <Target className="mx-auto h-10 w-10 text-slate-300" />
          <p className="mt-3 text-sm text-slate-500">Choose a date range and generate your report.</p>
        </div>
      ) : isLoading ? (
        <div className="rounded-xl border border-slate-200 bg-white p-12 text-center text-sm text-slate-500">
          <RefreshCw className="mx-auto h-7 w-7 animate-spin text-blue-600" />
          <p className="mt-3">Analyzing your work...</p>
        </div>
      ) : result ? (
        <div className="space-y-5">
          <section className="grid gap-4 sm:grid-cols-2 xl:grid-cols-4">
            {[
              ["Total Tasks", result.total_tasks],
              ["Completed", result.completed_tasks],
              ["Pending", result.pending_tasks],
              ["Completion Rate", `${result.completion_rate.toFixed(1)}%`],
              ["Hours Logged", `${result.total_hours_logged.toFixed(1)} hrs`],
              ["Average / Task", `${result.average_hours_per_task.toFixed(1)} hrs`],
            ].map(([label, value]) => (
              <div key={String(label)} className="rounded-xl border border-slate-200 bg-white p-5 shadow-sm">
                <p className="text-sm text-slate-500">{label}</p>
                <p className="mt-2 text-2xl font-bold text-slate-900">{value}</p>
              </div>
            ))}
          </section>

          <section className="rounded-xl border border-slate-200 bg-white p-6 shadow-sm">
            <h2 className="font-semibold text-slate-900">Summary</h2>
            <p className="mt-3 text-sm leading-7 text-slate-600">{result.summary}</p>
          </section>

          {result.recommendations.length > 0 && (
            <section className="rounded-xl border border-slate-200 bg-white p-6 shadow-sm">
              <h2 className="font-semibold text-slate-900">Recommendations</h2>
              <div className="mt-4 grid gap-4 md:grid-cols-2">
                {result.recommendations.map((item) => (
                  <div key={item.title} className="rounded-lg border border-slate-200 p-4">
                    <p className="font-medium text-slate-900">{item.title}</p>
                    <p className="mt-2 text-sm text-slate-600">{item.description}</p>
                    <p className="mt-3 text-xs font-medium text-blue-700">Action: {item.action}</p>
                  </div>
                ))}
              </div>
            </section>
          )}
        </div>
      ) : null}
    </div>
  );
}
