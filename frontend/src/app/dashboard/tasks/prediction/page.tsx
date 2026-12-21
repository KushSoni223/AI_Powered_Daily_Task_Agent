
"use client";

import { useEffect, useState, type FormEvent } from "react";
import Link from "next/link";
import {
  AlertTriangle,
  ArrowLeft,
  BrainCircuit,
  CalendarCheck,
  CheckCircle2,
  Clock,
  RefreshCw,
  Sparkles,
  Target,
} from "lucide-react";

import { getTasks } from "@/src/features/tasks/task.service";
import { predictTaskCompletion } from "@/src/features/ai/ai.service";

import type { Task } from "@/src/types";
import type {
  TaskPredictionResponse,
  TaskPredictionStatus,
} from "@/src/features/ai/ai.types";

function getLocalDate(): string {
  const today = new Date();

  const year = today.getFullYear();
  const month = String(today.getMonth() + 1).padStart(2, "0");
  const day = String(today.getDate()).padStart(2, "0");

  return `${year}-${month}-${day}`;
}

function formatDate(value: string | null): string {
  if (!value) return "Not available";

  return new Date(`${value.slice(0, 10)}T00:00:00`).toLocaleDateString(
    undefined,
    {
      day: "numeric",
      month: "short",
      year: "numeric",
    }
  );
}

function getStatusClasses(status: TaskPredictionStatus): string {
  switch (status) {
    case "completed":
    case "on_track":
      return "bg-green-100 text-green-800";

    case "at_risk":
      return "bg-yellow-100 text-yellow-800";

    case "likely_delayed":
    case "overdue":
      return "bg-red-100 text-red-800";

    default:
      return "bg-gray-100 text-gray-700";
  }
}

export default function TaskPredictionPage() {
  const [tasks, setTasks] = useState<Task[]>([]);
  const [taskId, setTaskId] = useState("");
  const [availableHours, setAvailableHours] = useState("6");
  const [predictionDate, setPredictionDate] = useState(getLocalDate());

  const [result, setResult] = useState<TaskPredictionResponse | null>(null);
  const [loadingTasks, setLoadingTasks] = useState(true);
  const [loadingPrediction, setLoadingPrediction] = useState(false);
  const [error, setError] = useState("");

  useEffect(() => {
    const loadTasks = async () => {
      try {
        setLoadingTasks(true);
        const response = await getTasks();
        setTasks(response);
      } catch (err) {
        console.error("Unable to load tasks:", err);
        setError("Unable to load your tasks. Please try again.");
      } finally {
        setLoadingTasks(false);
      }
    };

    loadTasks();
  }, []);

  const handlePredict = async (event: FormEvent<HTMLFormElement>) => {
    event.preventDefault();

    const hours = Number(availableHours);
    const selectedTaskId = Number(taskId);

    if (!selectedTaskId) {
      setError("Please select a task.");
      return;
    }

    if (!Number.isFinite(hours) || hours <= 0 || hours > 24) {
      setError("Daily available hours must be between 0 and 24.");
      return;
    }

    if (!predictionDate) {
      setError("Please select a prediction date.");
      return;
    }

    try {
      setLoadingPrediction(true);
      setError("");
      setResult(null);

      const response = await predictTaskCompletion({
        task_id: selectedTaskId,
        available_hours_per_day: hours,
        prediction_date: predictionDate,
      });

      setResult(response);
    } catch (err: unknown) {
      console.error("Prediction failed:", err);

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
          : "Unable to predict task completion. Please try again.";

      setError(message);
    } finally {
      setLoadingPrediction(false);
    }
  };

  const selectedTask = tasks.find(
    (task) => task.id === Number(taskId)
  );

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
          <div className="rounded-xl bg-blue-100 p-3">
            <BrainCircuit className="h-7 w-7 text-blue-700" />
          </div>

          <div>
            <h1 className="text-2xl font-bold text-gray-900">
              AI Task Completion Prediction
            </h1>

            <p className="text-sm text-gray-500">
              Predict task completion dates and identify possible delays.
            </p>
          </div>
        </div>
      </div>

      {/* Prediction Form */}
      <section className="rounded-xl border border-gray-200 bg-white p-6 shadow-sm">
        <div className="mb-5 flex items-center gap-2">
          <Sparkles className="h-5 w-5 text-blue-600" />
          <h2 className="text-lg font-semibold text-gray-900">
            Configure Prediction
          </h2>
        </div>

        <form onSubmit={handlePredict} className="space-y-5">
          <div>
            <label
              htmlFor="task"
              className="mb-2 block text-sm font-medium text-gray-700"
            >
              Select Task
            </label>

            <select
              id="task"
              required
              value={taskId}
              disabled={loadingTasks}
              onChange={(event) => {
                setTaskId(event.target.value);
                setResult(null);
              }}
              className="w-full rounded-lg border border-gray-300 px-4 py-2.5 outline-none focus:border-blue-500 focus:ring-2 focus:ring-blue-100"
            >
              <option value="">
                {loadingTasks ? "Loading tasks..." : "Select a task"}
              </option>

              {tasks.map((task) => (
                <option key={task.id} value={task.id}>
                  {task.title} — {task.status}
                </option>
              ))}
            </select>
          </div>

          <div className="grid grid-cols-1 gap-5 md:grid-cols-2">
            <div>
              <label
                htmlFor="availableHours"
                className="mb-2 block text-sm font-medium text-gray-700"
              >
                Available hours per day
              </label>

              <input
                id="availableHours"
                type="number"
                min="0.1"
                max="24"
                step="0.5"
                required
                value={availableHours}
                onChange={(event) => setAvailableHours(event.target.value)}
                className="w-full rounded-lg border border-gray-300 px-4 py-2.5 outline-none focus:border-blue-500 focus:ring-2 focus:ring-blue-100"
              />
            </div>

            <div>
              <label
                htmlFor="predictionDate"
                className="mb-2 block text-sm font-medium text-gray-700"
              >
                Prediction date
              </label>

              <input
                id="predictionDate"
                type="date"
                required
                value={predictionDate}
                onChange={(event) => setPredictionDate(event.target.value)}
                className="w-full rounded-lg border border-gray-300 px-4 py-2.5 outline-none focus:border-blue-500 focus:ring-2 focus:ring-blue-100"
              />
            </div>
          </div>

          {selectedTask && (
            <div className="rounded-lg bg-gray-50 p-4">
              <p className="text-sm font-medium text-gray-800">
                Selected task: {selectedTask.title}
              </p>

              <p className="mt-1 text-xs text-gray-500">
                Estimated: {selectedTask.estimated_hours ?? "Not set"} hours
                {" · "}
                Actual: {selectedTask.actual_hours} hours
              </p>
            </div>
          )}

          {error && (
            <div className="rounded-lg border border-red-200 bg-red-50 p-3 text-sm text-red-700">
              {error}
            </div>
          )}

          <button
            type="submit"
            disabled={loadingTasks || loadingPrediction || tasks.length === 0}
            className="flex items-center justify-center gap-2 rounded-lg bg-blue-600 px-5 py-3 text-sm font-semibold text-white hover:bg-blue-700 disabled:cursor-not-allowed disabled:opacity-60"
          >
            {loadingPrediction ? (
              <>
                <RefreshCw className="h-4 w-4 animate-spin" />
                Predicting...
              </>
            ) : (
              <>
                <Sparkles className="h-4 w-4" />
                Predict Completion
              </>
            )}
          </button>

          {!loadingTasks && tasks.length === 0 && (
            <p className="text-sm text-gray-500">
              No tasks found. Create a task before generating a prediction.
            </p>
          )}
        </form>
      </section>

      {/* Prediction Results */}
      {result && (
        <div className="space-y-5">
          {/* Status */}
          <section className="rounded-xl border border-gray-200 bg-white p-6 shadow-sm">
            <div className="flex flex-col justify-between gap-3 sm:flex-row sm:items-center">
              <div>
                <p className="text-sm text-gray-500">Prediction for</p>
                <h2 className="mt-1 text-xl font-bold text-gray-900">
                  {result.task_title}
                </h2>
              </div>

              <span
                className={`w-fit rounded-full px-4 py-2 text-xs font-semibold uppercase ${getStatusClasses(
                  result.prediction_status
                )}`}
              >
                {result.prediction_status.replaceAll("_", " ")}
              </span>
            </div>
          </section>

          {/* Metrics */}
          <div className="grid grid-cols-1 gap-4 sm:grid-cols-2 xl:grid-cols-4">
            <div className="rounded-xl border border-gray-200 bg-white p-5">
              <CalendarCheck className="h-5 w-5 text-blue-600" />
              <p className="mt-3 text-sm text-gray-500">
                Predicted completion
              </p>
              <p className="mt-2 text-xl font-bold text-gray-900">
                {formatDate(result.predicted_completion_date)}
              </p>
            </div>

            <div className="rounded-xl border border-gray-200 bg-white p-5">
              <Target className="h-5 w-5 text-purple-600" />
              <p className="mt-3 text-sm text-gray-500">
                Completion probability
              </p>
              <p className="mt-2 text-3xl font-bold text-gray-900">
                {result.completion_probability}%
              </p>
            </div>

            <div className="rounded-xl border border-gray-200 bg-white p-5">
              <Clock className="h-5 w-5 text-orange-600" />
              <p className="mt-3 text-sm text-gray-500">
                Remaining estimated work
              </p>
              <p className="mt-2 text-2xl font-bold text-gray-900">
                {result.remaining_estimated_hours} hrs
              </p>
            </div>

            <div className="rounded-xl border border-gray-200 bg-white p-5">
              <AlertTriangle className="h-5 w-5 text-red-600" />
              <p className="mt-3 text-sm text-gray-500">
                Deadline
              </p>
              <p className="mt-2 text-xl font-bold text-gray-900">
                {formatDate(result.deadline)}
              </p>
            </div>
          </div>

          {/* Reasoning */}
          <section className="rounded-xl border border-gray-200 bg-white p-6 shadow-sm">
            <h2 className="mb-3 flex items-center gap-2 text-lg font-semibold text-gray-900">
              <BrainCircuit className="h-5 w-5 text-purple-600" />
              Prediction Reasoning
            </h2>

            <p className="text-sm leading-6 text-gray-700">
              {result.reasoning}
            </p>

            <div className="mt-5 rounded-lg bg-blue-50 p-4">
              <p className="text-sm font-medium text-blue-800">
                Required hours per day
              </p>

              <p className="mt-1 text-2xl font-bold text-blue-900">
                {result.required_hours_per_day !== null
                  ? `${result.required_hours_per_day} hrs`
                  : "Not available"}
              </p>
            </div>
          </section>

          {/* Recommendations */}
          <section className="rounded-xl border border-gray-200 bg-white p-6 shadow-sm">
            <h2 className="mb-4 flex items-center gap-2 text-lg font-semibold text-gray-900">
              <Sparkles className="h-5 w-5 text-purple-600" />
              AI Recommendations
            </h2>

            {result.recommendations.length === 0 ? (
              <p className="text-sm text-gray-500">
                No additional recommendations.
              </p>
            ) : (
              <ul className="space-y-3">
                {result.recommendations.map((recommendation, index) => (
                  <li
                    key={index}
                    className="flex items-start gap-3 text-sm text-gray-700"
                  >
                    <CheckCircle2 className="mt-0.5 h-5 w-5 shrink-0 text-green-600" />
                    {recommendation}
                  </li>
                ))}
              </ul>
            )}
          </section>
        </div>
      )}
    </div>
  );
}
