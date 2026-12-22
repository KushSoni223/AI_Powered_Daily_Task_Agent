
"use client";

import { FormEvent, useState } from "react";
import Link from "next/link";
import {
  AlertCircle,
  ArrowLeft,
  BrainCircuit,
  Clock,
  ListTodo,
  RefreshCw,
  Sparkles,
  Target,
} from "lucide-react";

import { getTaskRecommendations } from "@/src/features/ai/ai.service";

import type {
  RecommendationPriority,
  TaskRecommendationResponse,
} from "@/src/features/ai/ai.types";

function getLocalDate(): string {
  const today = new Date();
  const year = today.getFullYear();
  const month = String(today.getMonth() + 1).padStart(2, "0");
  const day = String(today.getDate()).padStart(2, "0");

  return `${year}-${month}-${day}`;
}

function getPriorityClasses(priority: RecommendationPriority) {
  switch (priority) {
    case "urgent":
      return "bg-red-100 text-red-700";

    case "high":
      return "bg-orange-100 text-orange-700";

    case "medium":
      return "bg-yellow-100 text-yellow-700";

    case "low":
      return "bg-green-100 text-green-700";

    default:
      return "bg-gray-100 text-gray-700";
  }
}

export default function TaskRecommendationsPage() {
  const [availableHours, setAvailableHours] = useState("8");
  const [planningDate, setPlanningDate] = useState(getLocalDate());
  const [includeInProgress, setIncludeInProgress] = useState(true);

  const [result, setResult] =
    useState<TaskRecommendationResponse | null>(null);

  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  const handleGenerate = async (event: FormEvent<HTMLFormElement>) => {
    event.preventDefault();

    const hours = Number(availableHours);

    if (!Number.isFinite(hours) || hours <= 0 || hours > 24) {
      setError("Available hours must be greater than 0 and no more than 24.");
      return;
    }

    if (!planningDate) {
      setError("Please select a planning date.");
      return;
    }

    try {
      setLoading(true);
      setError("");
      setResult(null);

      const response = await getTaskRecommendations({
        available_hours: hours,
        planning_date: planningDate,
        include_in_progress: includeInProgress,
      });

      setResult(response);
    } catch (err: unknown) {
      console.error("AI recommendation error:", err);

      const message =
        typeof err === "object" &&
        err !== null &&
        "response" in err &&
        typeof err.response === "object" &&
        err.response !== null &&
        "data" in err.response &&
        typeof err.response.data === "object" &&
        err.response.data !== null &&
        "detail" in err.response.data &&
        typeof err.response.data.detail === "string"
          ? err.response.data.detail
          : "Unable to generate recommendations. Please try again.";

      setError(message);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="space-y-6">
      {/* Header */}
      <div>
        <Link
          href="/dashboard/tasks"
          className="mb-4 inline-flex items-center gap-2 text-sm text-gray-500 hover:text-blue-600"
        >
          <ArrowLeft className="h-4 w-4" />
          Back to Tasks
        </Link>

        <div className="flex items-center gap-3">
          <div className="rounded-xl bg-purple-100 p-3">
            <BrainCircuit className="h-7 w-7 text-purple-700" />
          </div>

          <div>
            <h1 className="text-2xl font-bold text-gray-900">
              AI Task Recommendations
            </h1>

            <p className="text-sm text-gray-500">
              Let AI analyze your tasks and suggest what to work on.
            </p>
          </div>
        </div>
      </div>

      {/* Planning Form */}
      <section className="rounded-xl border border-gray-200 bg-white p-6 shadow-sm">
        <div className="mb-5 flex items-center gap-2">
          <Sparkles className="h-5 w-5 text-purple-600" />

          <h2 className="text-lg font-semibold text-gray-900">
            Generate Daily Plan
          </h2>
        </div>

        <form onSubmit={handleGenerate} className="space-y-5">
          <div className="grid grid-cols-1 gap-5 md:grid-cols-2">
            <div>
              <label
                htmlFor="availableHours"
                className="mb-2 block text-sm font-medium text-black"
              >
                Available working hours
              </label>

              <input
                id="availableHours"
                type="number"
                min="0.1"
                max="24"
                step="0.5"
                required
                value={availableHours}
                onChange={(event) =>
                  setAvailableHours(event.target.value)
                }
                placeholder="e.g. 8"
                className="scheme-light w-full rounded-lg border border-gray-300 px-4 py-2.5 text-black placeholder:text-black outline-none focus:border-purple-500 focus:ring-2 focus:ring-purple-100"
              />

              <p className="mt-1 text-xs text-black">
                Enter a value between 0 and 24 hours.
              </p>
            </div>

            <div>
              <label
                htmlFor="planningDate"
                className="mb-2 block text-sm font-medium text-black"
              >
                Planning date
              </label>

              <input
                id="planningDate"
                type="date"
                required
                value={planningDate}
                onChange={(event) =>
                  setPlanningDate(event.target.value)
                }
                className="scheme-light w-full rounded-lg border border-gray-300 px-4 py-2.5 text-black placeholder:text-black outline-none focus:border-purple-500 focus:ring-2 focus:ring-purple-100"
              />
            </div>
          </div>

          <label className="flex cursor-pointer items-center gap-3">
            <input
              type="checkbox"
              checked={includeInProgress}
              onChange={(event) =>
                setIncludeInProgress(event.target.checked)
              }
              className="h-4 w-4 rounded border-gray-300 text-purple-600 focus:ring-purple-500"
            />

            <span className="text-sm text-black">
              Include tasks that are already in progress
            </span>
          </label>

          {error && (
            <div className="flex items-start gap-2 rounded-lg border border-red-200 bg-red-50 p-3 text-sm text-red-700">
              <AlertCircle className="mt-0.5 h-4 w-4 shrink-0" />
              {error}
            </div>
          )}

          <button
            type="submit"
            disabled={loading}
            className="flex items-center justify-center gap-2 rounded-lg bg-purple-600 px-5 py-3 text-sm font-semibold text-white hover:bg-purple-700 disabled:cursor-not-allowed disabled:opacity-60"
          >
            {loading ? (
              <>
                <RefreshCw className="h-4 w-4 animate-spin" />
                Generating plan...
              </>
            ) : (
              <>
                <Sparkles className="h-4 w-4" />
                Generate Recommendations
              </>
            )}
          </button>
        </form>
      </section>

      {/* Results */}
      {result && (
        <div className="space-y-5">
          {/* Summary */}
          <section className="rounded-xl border border-purple-200 bg-purple-50 p-6">
            <div className="mb-3 flex items-center gap-2">
              <BrainCircuit className="h-5 w-5 text-purple-700" />

              <h2 className="text-lg font-semibold text-purple-900">
                AI Planning Summary
              </h2>
            </div>

            <p className="text-sm leading-6 text-purple-900">
              {result.summary}
            </p>
          </section>

          {/* Metrics */}
          <div className="grid grid-cols-1 gap-4 sm:grid-cols-3">
            <div className="rounded-xl border border-gray-200 bg-white p-5">
              <div className="flex items-center gap-2 text-gray-500">
                <ListTodo className="h-5 w-5" />
                <span className="text-sm">Recommended Tasks</span>
              </div>

              <p className="mt-3 text-3xl font-bold text-gray-900">
                {result.total_recommendations}
              </p>
            </div>

            <div className="rounded-xl border border-gray-200 bg-white p-5">
              <div className="flex items-center gap-2 text-gray-500">
                <Clock className="h-5 w-5" />
                <span className="text-sm">Available Hours</span>
              </div>

              <p className="mt-3 text-3xl font-bold text-gray-900">
                {result.available_hours} hrs
              </p>
            </div>

            <div className="rounded-xl border border-gray-200 bg-white p-5">
              <div className="flex items-center gap-2 text-gray-500">
                <Target className="h-5 w-5" />
                <span className="text-sm">Planning Date</span>
              </div>

              <p className="mt-3 text-xl font-bold text-gray-900">
                {result.planning_date}
              </p>
            </div>
          </div>

          {/* Recommendation Cards */}
          <section>
            <div className="mb-4 flex items-center justify-between">
              <h2 className="text-lg font-semibold text-gray-900">
                Recommended Task Order
              </h2>

              <span className="text-sm text-gray-500">
                {result.total_recommendations} recommendations
              </span>
            </div>

            {result.recommendations.length === 0 ? (
              <div className="rounded-xl border border-gray-200 bg-white p-8 text-center">
                <ListTodo className="mx-auto mb-3 h-8 w-8 text-gray-400" />

                <p className="font-medium text-gray-800">
                  No eligible tasks found
                </p>

                <p className="mt-1 text-sm text-gray-500">
                  There are currently no tasks available for recommendations.
                </p>
              </div>
            ) : (
              <div className="space-y-4">
                {result.recommendations.map((task) => (
                  <article
                    key={task.task_id}
                    className="rounded-xl border border-gray-200 bg-white p-5 shadow-sm"
                  >
                    <div className="flex flex-col gap-4 sm:flex-row sm:items-start sm:justify-between">
                      <div className="flex gap-3">
                        <div className="flex h-10 w-10 shrink-0 items-center justify-center rounded-lg bg-purple-100 font-bold text-purple-700">
                          #{task.recommendation_rank}
                        </div>

                        <div>
                          <Link
                            href={`/dashboard/tasks/${task.task_id}`}
                            className="font-semibold text-gray-900 hover:text-blue-600"
                          >
                            {task.title}
                          </Link>

                          <p className="mt-1 text-xs text-gray-500">
                            Task ID: {task.task_id}
                          </p>
                        </div>
                      </div>

                      <span
                        className={`w-fit rounded-full px-3 py-1 text-xs font-semibold uppercase ${getPriorityClasses(
                          task.recommended_priority
                        )}`}
                      >
                        {task.recommended_priority} priority
                      </span>
                    </div>

                    <div className="mt-5 grid grid-cols-2 gap-4 sm:grid-cols-3">
                      <div>
                        <p className="text-xs text-gray-500">
                          Recommended time
                        </p>

                        <p className="mt-1 font-semibold text-gray-900">
                          {task.recommended_hours} hrs
                        </p>
                      </div>

                      <div>
                        <p className="text-xs text-gray-500">
                          Urgency score
                        </p>

                        <p className="mt-1 font-semibold text-gray-900">
                          {task.urgency_score}/100
                        </p>
                      </div>

                      <div>
                        <p className="text-xs text-gray-500">
                          Recommendation rank
                        </p>

                        <p className="mt-1 font-semibold text-gray-900">
                          #{task.recommendation_rank}
                        </p>
                      </div>
                    </div>

                    <div className="mt-4 rounded-lg bg-gray-50 p-4">
                      <p className="text-xs font-semibold uppercase tracking-wide text-gray-500">
                        AI Reasoning
                      </p>

                      <p className="mt-2 text-sm leading-6 text-gray-700">
                        {task.reasoning}
                      </p>
                    </div>

                    <div className="mt-3 rounded-lg border border-blue-100 bg-blue-50 p-4">
                      <p className="text-xs font-semibold uppercase tracking-wide text-blue-700">
                        Suggested Action
                      </p>

                      <p className="mt-2 text-sm leading-6 text-blue-900">
                        {task.suggested_action}
                      </p>
                    </div>
                  </article>
                ))}
              </div>
            )}
          </section>
        </div>
      )}
    </div>
  );
}
