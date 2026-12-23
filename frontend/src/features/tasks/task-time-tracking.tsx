
"use client";

import { FormEvent, useCallback, useEffect, useState } from "react";
import axios from "axios";
import {
  Clock,
  CalendarDays,
  Trash2,
  Plus,
  RefreshCw,
  AlertCircle,
  TrendingUp,
  Timer,
} from "lucide-react";

import {
  TaskTimeEntry,
  TaskTimeAnalysis,
} from "@/src/types";

import {
  logTaskTime,
  getTaskTimeEntries,
  analyzeTaskTime,
  deleteTaskTimeEntry,
} from "./task.service";

interface Props {
  taskId: number;
}

function getToday(): string {
  const today = new Date();

  const year = today.getFullYear();
  const month = String(today.getMonth() + 1).padStart(2, "0");
  const day = String(today.getDate()).padStart(2, "0");

  return `${year}-${month}-${day}`;
}

export default function TaskTimeTracking({ taskId }: Props) {
  const [entries, setEntries] = useState<TaskTimeEntry[]>([]);
  const [analysis, setAnalysis] = useState<TaskTimeAnalysis | null>(null);

  const [hours, setHours] = useState("");
  const [description, setDescription] = useState("");
  const [workDate, setWorkDate] = useState(getToday());

  const [isLoading, setIsLoading] = useState(true);
  const [isSubmitting, setIsSubmitting] = useState(false);
  const [deletingId, setDeletingId] = useState<number | null>(null);

  const [error, setError] = useState("");
  const [success, setSuccess] = useState("");

 const fetchTimeData = useCallback(async () => {
  try {
    const [entryData, analysisData] = await Promise.all([
      getTaskTimeEntries(taskId),
      analyzeTaskTime(taskId),
    ]);

    setEntries(entryData);
    setAnalysis(analysisData);
    setError("");
  } catch {
    setError("Unable to load time-tracking information.");
  } finally {
    setIsLoading(false);
  }
}, [taskId]);

useEffect(() => {
  let cancelled = false;

  const fetchData = async () => {
    try {
      const [entryData, analysisData] = await Promise.all([
        getTaskTimeEntries(taskId),
        analyzeTaskTime(taskId),
      ]);

      if (!cancelled) {
        setEntries(entryData);
        setAnalysis(analysisData);
        setError("");
      }
    } catch {
      if (!cancelled) {
        setError("Unable to load time-tracking information.");
      }
    } finally {
      if (!cancelled) {
        setIsLoading(false);
      }
    }
  };

  void fetchData();

  return () => {
    cancelled = true;
  };
}, [taskId]);

  const handleSubmit = async (
    event: FormEvent<HTMLFormElement>
  ) => {
    event.preventDefault();

    setError("");
    setSuccess("");

    const parsedHours = Number(hours);

    if (!Number.isFinite(parsedHours) || parsedHours <= 0 || parsedHours > 24) {
      setError("Hours must be greater than 0 and no more than 24.");
      return;
    }

    if (!workDate) {
      setError("Please select a work date.");
      return;
    }

    try {
      setIsSubmitting(true);

      await logTaskTime(taskId, {
        hours: parsedHours,
        description: description.trim() || null,
        work_date: workDate,
      });

      setHours("");
      setDescription("");
      setWorkDate(getToday());

      setSuccess("Time entry added successfully.");

      await fetchTimeData();
    } catch (err) {
      if (axios.isAxiosError(err)) {
        const detail = err.response?.data?.detail;

        setError(
          typeof detail === "string"
            ? detail
            : "Unable to save time entry."
        );
      } else {
        setError("Something went wrong while saving time.");
      }
    } finally {
      setIsSubmitting(false);
    }
  };

  const handleDelete = async (entryId: number) => {
    const confirmed = window.confirm(
      "Are you sure you want to delete this time entry?"
    );

    if (!confirmed) return;

    setError("");
    setSuccess("");

    try {
      setDeletingId(entryId);

      await deleteTaskTimeEntry(taskId, entryId);

      setSuccess("Time entry deleted successfully.");

      await fetchTimeData();
    } catch {
      setError("Unable to delete this time entry.");
    } finally {
      setDeletingId(null);
    }
  };

  const formatDate = (value: string) => {
    return new Date(`${value}T00:00:00`).toLocaleDateString(
      "en-IN",
      {
        day: "numeric",
        month: "short",
        year: "numeric",
      }
    );
  };

  const percentage = analysis?.time_usage_percentage;

  const progressWidth =
    percentage === null || percentage === undefined
      ? 0
      : Math.max(0, Math.min(100, percentage));

  return (
    <div className="space-y-6">

      {/* Time Analysis */}
      <section className="rounded-xl border border-slate-200 bg-white p-6 shadow-sm">
        <div className="flex items-center gap-2">
          <TrendingUp className="h-5 w-5 text-blue-600" />

          <h2 className="text-lg font-semibold text-slate-900">
            Time Analysis
          </h2>
        </div>

        {isLoading ? (
          <div className="flex items-center gap-2 py-8 text-sm text-slate-500">
            <RefreshCw className="h-4 w-4 animate-spin" />
            Loading time analysis...
          </div>
        ) : analysis ? (
          <div className="mt-5 space-y-5">

            <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
              <MetricCard
                label="Estimated Hours"
                value={
                  analysis.estimated_hours !== null
                    ? `${analysis.estimated_hours} hrs`
                    : "Not set"
                }
              />

              <MetricCard
                label="Actual Hours"
                value={`${analysis.actual_hours} hrs`}
              />

              <MetricCard
                label="Remaining Hours"
                value={
                  analysis.remaining_hours !== null
                    ? `${analysis.remaining_hours} hrs`
                    : "—"
                }
              />

              <MetricCard
                label="Overrun Hours"
                value={
                  analysis.overrun_hours !== null
                    ? `${analysis.overrun_hours} hrs`
                    : "—"
                }
              />
            </div>

            <div>
              <div className="mb-2 flex items-center justify-between">
                <span className="text-sm font-medium text-slate-700">
                  Time Usage
                </span>

                <span className="text-sm font-semibold text-slate-900">
                  {percentage !== null && percentage !== undefined
                    ? `${percentage.toFixed(1)}%`
                    : "Not available"}
                </span>
              </div>

              <div className="h-3 overflow-hidden rounded-full bg-slate-100">
                <div
                  className={`h-full rounded-full transition-all ${
                    analysis.is_over_estimate
                      ? "bg-red-500"
                      : "bg-blue-600"
                  }`}
                  style={{
                    width: `${progressWidth}%`,
                  }}
                />
              </div>
            </div>

            {analysis.is_over_estimate && (
              <div className="flex items-center gap-2 rounded-lg bg-red-50 p-3 text-sm text-red-700">
                <AlertCircle className="h-5 w-5 shrink-0" />
                This task has exceeded its estimated time.
              </div>
            )}

          </div>
        ) : (
          <p className="mt-4 text-sm text-slate-500">
            Time analysis is currently unavailable.
          </p>
        )}
      </section>

      {/* Log Time Form */}
      <section className="rounded-xl border border-slate-200 bg-white p-6 shadow-sm">
        <div className="flex items-center gap-2">
          <Plus className="h-5 w-5 text-blue-600" />

          <h2 className="text-lg font-semibold text-slate-900">
            Log Working Hours
          </h2>
        </div>

        <p className="mt-1 text-sm text-slate-500">
          Record the time spent working on this task.
        </p>

        <form onSubmit={handleSubmit} className="mt-5 space-y-4">

          <div className="grid gap-4 sm:grid-cols-2">
            <div>
              <label
                htmlFor="hours"
                className="mb-2 block text-sm font-medium text-slate-700"
              >
                Hours Worked *
              </label>

              <input
                id="hours"
                type="number"
                min="0.01"
                max="24"
                step="0.01"
                value={hours}
                onChange={(event) => setHours(event.target.value)}
                required
                disabled={isSubmitting}
                placeholder="Example: 2.5"
                className="w-full rounded-lg border border-slate-300 px-3 py-2.5 text-sm focus:border-blue-500 focus:outline-none"
              />
            </div>

            <div>
              <label
                htmlFor="work_date"
                className="mb-2 block text-sm font-medium text-slate-700"
              >
                Work Date *
              </label>

              <input
                id="work_date"
                type="date"
                value={workDate}
                onChange={(event) => setWorkDate(event.target.value)}
                required
                disabled={isSubmitting}
                className="w-full rounded-lg border border-slate-300 px-3 py-2.5 text-sm focus:border-blue-500 focus:outline-none"
              />
            </div>
          </div>

          <div>
            <label
              htmlFor="work_description"
              className="mb-2 block text-sm font-medium text-slate-700"
            >
              Work Description
            </label>

            <textarea
              id="work_description"
              rows={3}
              maxLength={1000}
              value={description}
              onChange={(event) =>
                setDescription(event.target.value)
              }
              disabled={isSubmitting}
              placeholder="Example: Implemented authentication API and fixed validation errors."
              className="w-full rounded-lg border border-slate-300 px-3 py-2.5 text-sm focus:border-blue-500 focus:outline-none"
            />
          </div>

          {error && (
            <div className="flex items-center gap-2 rounded-lg border border-red-200 bg-red-50 p-3 text-sm text-red-700">
              <AlertCircle className="h-4 w-4 shrink-0" />
              {error}
            </div>
          )}

          {success && (
            <div className="rounded-lg border border-green-200 bg-green-50 p-3 text-sm text-green-700">
              {success}
            </div>
          )}

          <button
            type="submit"
            disabled={isSubmitting}
            className="inline-flex items-center gap-2 rounded-lg bg-blue-600 px-5 py-2.5 text-sm font-medium text-white hover:bg-blue-700 disabled:opacity-50"
          >
            {isSubmitting ? (
              <>
                <RefreshCw className="h-4 w-4 animate-spin" />
                Saving...
              </>
            ) : (
              <>
                <Clock className="h-4 w-4" />
                Log Time
              </>
            )}
          </button>

        </form>
      </section>

      {/* Time Entry History */}
      <section className="rounded-xl border border-slate-200 bg-white p-6 shadow-sm">
        <div className="flex flex-col gap-3 sm:flex-row sm:items-center sm:justify-between">
          <div className="flex items-center gap-2">
            <Timer className="h-5 w-5 text-blue-600" />

            <h2 className="text-lg font-semibold text-slate-900">
              Time Entry History
            </h2>
          </div>

          <span className="text-sm text-slate-500">
            {entries.length} entries
          </span>
        </div>

        {isLoading ? (
          <div className="py-8 text-center text-sm text-slate-500">
            Loading time entries...
          </div>
        ) : entries.length === 0 ? (
          <div className="py-10 text-center">
            <Clock className="mx-auto h-9 w-9 text-slate-300" />

            <p className="mt-3 text-sm text-slate-500">
              No time entries recorded yet.
            </p>
          </div>
        ) : (
          <div className="mt-5 overflow-x-auto">
            <table className="w-full min-w-[550px] text-left">
              <thead>
                <tr className="border-b border-slate-200 text-xs uppercase text-slate-500">
                  <th className="px-3 py-3">Work Date</th>
                  <th className="px-3 py-3">Hours</th>
                  <th className="px-3 py-3">Description</th>
                  <th className="px-3 py-3 text-right">Action</th>
                </tr>
              </thead>

              <tbody>
                {entries.map((entry) => (
                  <tr
                    key={entry.id}
                    className="border-b border-slate-100 last:border-0"
                  >
                    <td className="px-3 py-4 text-sm text-slate-700">
                      <span className="inline-flex items-center gap-2">
                        <CalendarDays className="h-4 w-4 text-slate-400" />
                        {formatDate(entry.work_date)}
                      </span>
                    </td>

                    <td className="px-3 py-4 text-sm font-semibold text-slate-900">
                      {entry.hours} hrs
                    </td>

                    <td className="max-w-xs px-3 py-4 text-sm text-slate-500">
                      {entry.description || "No description"}
                    </td>

                    <td className="px-3 py-4 text-right">
                      <button
                        onClick={() => handleDelete(entry.id)}
                        disabled={deletingId === entry.id}
                        aria-label={`Delete time entry ${entry.id}`}
                        className="rounded-lg p-2 text-red-600 hover:bg-red-50 disabled:opacity-50"
                      >
                        {deletingId === entry.id ? (
                          <RefreshCw className="h-4 w-4 animate-spin" />
                        ) : (
                          <Trash2 className="h-4 w-4" />
                        )}
                      </button>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </section>

    </div>
  );
}

function MetricCard({
  label,
  value,
}: {
  label: string;
  value: string;
}) {
  return (
    <div className="rounded-lg bg-slate-50 p-4">
      <p className="text-xs text-slate-500">{label}</p>

      <p className="mt-2 text-xl font-bold text-slate-900">
        {value}
      </p>
    </div>
  );
}
