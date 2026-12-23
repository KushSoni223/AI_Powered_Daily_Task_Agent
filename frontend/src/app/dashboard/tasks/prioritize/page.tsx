"use client";

import { useEffect, useState } from "react";
import Link from "next/link";
import { AlertCircle, ArrowLeft, RefreshCw } from "lucide-react";
import { getPrioritizedTasks } from "@/src/features/ai/ai.service";
import type { AITaskPrioritizationResponse } from "@/src/features/ai/ai.types";

export default function PrioritizeTasksPage() {
  const [result, setResult] = useState<AITaskPrioritizationResponse | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  const fetchPrioritizedTasks = async () => {
  try {
    const data = await getPrioritizedTasks();
    setResult(data);
    setError("");
  } catch {
    setError("Unable to prioritize tasks.");
  } finally {
    setLoading(false);
  }
};

const handleRefresh = async () => {
  setLoading(true);
  setError("");
  await fetchPrioritizedTasks();
};

useEffect(() => {
  let cancelled = false;

  const fetchData = async () => {
    try {
      const data = await getPrioritizedTasks();

      if (!cancelled) {
        setResult(data);
        setError("");
      }
    } catch {
      if (!cancelled) {
        setError("Unable to prioritize tasks.");
      }
    } finally {
      if (!cancelled) {
        setLoading(false);
      }
    }
  };

  void fetchData();

  return () => {
    cancelled = true;
  };
}, []);

  return (
    <div className="space-y-6">
      <Link href="/dashboard/tasks" className="inline-flex items-center gap-2 text-sm text-slate-500"><ArrowLeft className="h-4 w-4" />Back to Tasks</Link>
      <div className="flex items-center justify-between gap-4">
        <div><p className="text-sm font-medium text-purple-600">AI PRIORITIZATION</p><h1 className="mt-2 text-2xl font-bold text-slate-900">Prioritized Tasks</h1></div>
        <button onClick={handleRefresh} disabled={loading} className="inline-flex items-center gap-2 rounded-lg border border-slate-300 px-4 py-2 text-sm"><RefreshCw className={`h-4 w-4 ${loading ? "animate-spin" : ""}`} />Refresh</button>
      </div>
      {error && <div className="flex items-center gap-2 rounded-lg border border-red-200 bg-red-50 p-3 text-sm text-red-700"><AlertCircle className="h-4 w-4" />{error}</div>}
      {loading ? <div className="rounded-xl border border-slate-200 bg-white p-12 text-center text-sm text-slate-500">Prioritizing tasks...</div> : result && (
        <div className="space-y-4">
          <div className="rounded-xl border border-slate-200 bg-white p-5"><p className="text-sm text-slate-500">{result.total_tasks} tasks analyzed</p><p className="mt-2 text-sm text-slate-700">{result.summary}</p></div>
          {result.recommendations.map((item) => (
            <Link key={item.task_id} href={`/dashboard/tasks/${item.task_id}`} className="block rounded-xl border border-slate-200 bg-white p-5 hover:border-purple-300">
              <div className="flex items-start justify-between gap-4"><div><span className="text-xs font-semibold text-purple-700">ORDER {item.suggested_order}</span><h2 className="mt-1 font-semibold text-slate-900">{item.title}</h2></div><span className="rounded-full bg-purple-100 px-3 py-1 text-xs font-semibold text-purple-700">{item.recommended_priority}</span></div>
              <p className="mt-3 text-sm text-slate-600">{item.reasoning}</p>
            </Link>
          ))}
        </div>
      )}
    </div>
  );
}
