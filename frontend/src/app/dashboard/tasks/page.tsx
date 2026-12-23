"use client";

import { useEffect, useState } from "react";
import Link from "next/link";
import { Sparkles, Brain } from "lucide-react";

import {
  Plus,
  ListTodo,
  CalendarDays,
  Clock,
  AlertCircle,
  Trash2,
  Eye,
  RefreshCw,
  BrainCircuit,
} from "lucide-react";

import { Task } from "@/src/types";

import {
  getTasks,
  deleteTask,
  getOverdueTasks,
  getDueTodayTasks,
  getUpcomingTasks,
  getSmartOrderedTasks,
} from "@/src/features/tasks/task.service";

type TaskFilter =
  | "all"
  | "pending"
  | "in_progress"
  | "completed"
  | "blocked"
  | "overdue"
  | "due_today"
  | "upcoming"
  | "smart_order";

const filters: {
  label: string;
  value: TaskFilter;
}[] = [
  { label: "All Tasks", value: "all" },
  { label: "Pending", value: "pending" },
  { label: "In Progress", value: "in_progress" },
  { label: "Completed", value: "completed" },
  { label: "Blocked", value: "blocked" },
  { label: "Overdue", value: "overdue" },
  { label: "Due Today", value: "due_today" },
  { label: "Upcoming", value: "upcoming" },
  { label: "Smart Order", value: "smart_order" },
];

const statusStyles: Record<string, string> = {
  pending: "bg-slate-100 text-slate-700",
  in_progress: "bg-blue-100 text-blue-700",
  completed: "bg-green-100 text-green-700",
  blocked: "bg-red-100 text-red-700",
};

const priorityStyles: Record<string, string> = {
  low: "bg-slate-100 text-slate-600",
  medium: "bg-yellow-100 text-yellow-700",
  high: "bg-orange-100 text-orange-700",
  urgent: "bg-red-100 text-red-700",
};

export default function TasksPage() {
  const [tasks, setTasks] = useState<Task[]>([]);
  const [selectedFilter, setSelectedFilter] =
    useState<TaskFilter>("all");

  const [isLoading, setIsLoading] = useState(true);
  const [error, setError] = useState("");
  const [deletingId, setDeletingId] = useState<number | null>(null);
  const [refreshKey, setRefreshKey] = useState(0);

  useEffect(() => {
  let cancelled = false;

  const fetchData = async () => {
    try {
      let data: Task[] = [];

      switch (selectedFilter) {
        case "pending":
        case "in_progress":
        case "completed":
        case "blocked": {
          const allTasks = await getTasks();

          data = allTasks.filter(
            (task) => task.status === selectedFilter
          );
          break;
        }

        case "overdue":
          data = await getOverdueTasks();
          break;

        case "due_today":
          data = await getDueTodayTasks();
          break;

        case "upcoming":
          data = await getUpcomingTasks();
          break;

        case "smart_order":
          data = await getSmartOrderedTasks();
          break;

        default:
          data = await getTasks();
      }

      if (!cancelled) {
        setTasks(data);
        setError("");
      }
    } catch {
      if (!cancelled) {
        setError("Unable to load tasks. Please try again.");
        setTasks([]);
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
}, [selectedFilter, refreshKey]);

  const handleRefresh = () => {
  setIsLoading(true);
  setError("");
  setRefreshKey((value) => value + 1);
};

const handleFilterChange = (filter: TaskFilter) => {
  if (filter === selectedFilter) return;

  setIsLoading(true);
  setError("");
  setSelectedFilter(filter);
};

  const handleDelete = async (taskId: number) => {
    const confirmed = window.confirm(
      "Are you sure you want to delete this task?"
    );

    if (!confirmed) return;

    try {
      setDeletingId(taskId);
      setError("");

      await deleteTask(taskId);

      setTasks((currentTasks) =>
        currentTasks.filter((task) => task.id !== taskId)
      );
    } catch {
      setError("Unable to delete this task. Please try again.");
    } finally {
      setDeletingId(null);
    }
  };

  const formatDate = (value: string | null) => {
    if (!value) return "No due date";

    return new Date(`${value}T00:00:00`).toLocaleDateString(
      "en-IN",
      {
        day: "numeric",
        month: "short",
        year: "numeric",
      }
    );
  };

  const getPageTitle = () => {
    return filters.find(
      (filter) => filter.value === selectedFilter
    )?.label ?? "Tasks";
  };

  return (
    <div className="space-y-6">

      {/* Page heading */}
      <div className="flex flex-col gap-4 sm:flex-row sm:items-center sm:justify-between">
        <div>
          <div className="flex items-center gap-2">
            <ListTodo className="h-7 w-7 text-blue-600" />

            <h1 className="text-2xl font-bold text-slate-900">
              Task Management
            </h1>
          </div>

          <p className="mt-1 text-sm text-slate-500">
            Organize, prioritize, and track your development tasks.
          </p>
        </div>

        <div className="flex gap-2">
          <button
            onClick={handleRefresh}
            disabled={isLoading}
            className="inline-flex items-center gap-2 rounded-lg border border-slate-200 px-4 py-2 text-sm font-medium hover:bg-slate-100 disabled:opacity-50"
          >
            <RefreshCw className="h-4 w-4" />
            Refresh
          </button>

          <Link
            href="/dashboard/tasks/new"
            className="inline-flex items-center gap-2 rounded-lg bg-blue-600 px-4 py-2 text-sm font-medium text-white hover:bg-blue-700"
          >
            <Plus className="h-4 w-4" />
            Create Task
          </Link>

          <Link
            href="/dashboard/tasks/recommendations"
            className="rounded-lg border border-purple-600 px-4 py-2 text-sm font-medium text-purple-700 hover:bg-purple-50"
          >
            <span className="inline-flex items-center gap-2">
              <Sparkles className="h-4 w-4" />
              AI Recommendations
            </span>
          </Link>

          <Link
            href="/dashboard/tasks/prediction"
            className="rounded-lg border border-blue-600 px-4 py-2 text-sm font-medium text-blue-700 hover:bg-blue-50"
          >
            AI Prediction
          </Link>

          <Link
            href="/dashboard/tasks/estimation"
            className="inline-flex items-center gap-2 rounded-lg border border-indigo-200 bg-indigo-50 px-4 py-2 text-sm font-medium text-indigo-700 transition hover:bg-indigo-100"
          >
            <Brain className="h-4 w-4" />
            Task Estimation
          </Link>

          <Link
            href="/dashboard/tasks/prioritize"
            className="inline-flex items-center gap-2 rounded-lg border border-purple-200 bg-purple-50 px-4 py-2 text-sm font-medium text-purple-700 transition hover:bg-purple-100"
          >
            <Sparkles className="h-4 w-4" />
            AI Prioritize
          </Link>

          <Link
            href="/dashboard/tasks/breakdown"
            className="inline-flex items-center gap-2 rounded-lg border border-indigo-200 bg-indigo-50 px-4 py-2 text-sm font-medium text-indigo-700 transition hover:bg-indigo-100"
          >
            <Brain className="h-4 w-4" />
            Task Breakdown
          </Link>
        </div>
      </div>

      {/* Filters */}
      <div className="rounded-xl border border-slate-200 bg-white p-4 shadow-sm">
        <div className="mb-3 flex items-center gap-2">
          <BrainCircuit className="h-5 w-5 text-blue-600" />

          <h2 className="text-sm font-semibold text-slate-800">
            Task Views
          </h2>
        </div>

        <div className="flex flex-wrap gap-2">
          {filters.map((filter) => (
            <button
              key={filter.value}
              onClick={() => handleFilterChange(filter.value)}
              className={`rounded-lg px-3 py-2 text-sm font-medium transition ${
                selectedFilter === filter.value
                  ? "bg-blue-600 text-white"
                  : "bg-slate-100 text-slate-600 hover:bg-slate-200"
              }`}
            >
              {filter.label}
            </button>
          ))}
        </div>
      </div>

      {/* Summary */}
      {!isLoading && !error && (
        <div className="rounded-xl border border-slate-200 bg-white p-5 shadow-sm">
          <p className="text-sm text-slate-500">
            {getPageTitle()}
          </p>

          <p className="mt-1 text-2xl font-bold text-slate-900">
            {tasks.length}
          </p>

          <p className="mt-1 text-xs text-slate-500">
            {tasks.length === 1 ? "task found" : "tasks found"}
          </p>
        </div>
      )}

      {/* Error */}
      {error && (
        <div className="flex items-center gap-3 rounded-lg border border-red-200 bg-red-50 p-4 text-sm text-red-700">
          <AlertCircle className="h-5 w-5 shrink-0" />
          <p>{error}</p>

          <button
            onClick={handleRefresh}
            className="ml-auto font-semibold underline"
          >
            Retry
          </button>
        </div>
      )}

      {/* Loading */}
      {isLoading && (
        <div className="rounded-xl border border-slate-200 bg-white p-10 text-center">
          <RefreshCw className="mx-auto h-7 w-7 animate-spin text-blue-600" />

          <p className="mt-3 text-sm text-slate-500">
            Loading tasks...
          </p>
        </div>
      )}

      {/* Empty state */}
      {!isLoading && !error && tasks.length === 0 && (
        <div className="rounded-xl border border-dashed border-slate-300 bg-white p-12 text-center">
          <ListTodo className="mx-auto h-12 w-12 text-slate-300" />

          <h2 className="mt-4 text-lg font-semibold text-slate-800">
            No tasks found
          </h2>

          <p className="mt-2 text-sm text-slate-500">
            There are no tasks matching this view.
          </p>

          {selectedFilter !== "all" && (
            <button
              onClick={() => setSelectedFilter("all")}
              className="mt-4 text-sm font-medium text-blue-600 hover:underline"
            >
              View all tasks
            </button>
          )}
        </div>
      )}

      {/* Task list */}
      {!isLoading && !error && tasks.length > 0 && (
        <div className="space-y-4">
          {tasks.map((task) => (
            <div
              key={task.id}
              className="rounded-xl border border-slate-200 bg-white p-5 shadow-sm transition hover:shadow-md"
            >
              <div className="flex flex-col gap-4 lg:flex-row lg:items-start lg:justify-between">
                <div className="min-w-0 flex-1">

                  {/* Title and badges */}
                  <div className="flex flex-wrap items-center gap-2">
                    <h2 className="text-lg font-semibold text-slate-900">
                      {task.title}
                    </h2>

                    <span
                      className={`rounded-full px-3 py-1 text-xs font-medium ${
                        statusStyles[task.status] ??
                        "bg-slate-100 text-slate-700"
                      }`}
                    >
                      {task.status.replace("_", " ")}
                    </span>

                    <span
                      className={`rounded-full px-3 py-1 text-xs font-medium ${
                        priorityStyles[task.priority] ??
                        "bg-slate-100 text-slate-700"
                      }`}
                    >
                      {task.priority}
                    </span>
                  </div>

                  <p className="mt-2 text-sm text-slate-500">
                    {task.description || "No description provided."}
                  </p>

                  {/* Task metadata */}
                  <div className="mt-4 flex flex-wrap gap-x-5 gap-y-2 text-xs text-slate-500">
                    <span className="inline-flex items-center gap-1">
                      <ListTodo className="h-4 w-4" />
                      Project #{task.project_id}
                    </span>

                    <span className="inline-flex items-center gap-1">
                      <CalendarDays className="h-4 w-4" />
                      {formatDate(task.due_date)}
                    </span>

                    <span className="inline-flex items-center gap-1">
                      <Clock className="h-4 w-4" />
                      Estimated: {task.estimated_hours ?? "—"} hrs
                    </span>

                    <span className="inline-flex items-center gap-1">
                      <Clock className="h-4 w-4" />
                      Actual: {task.actual_hours} hrs
                    </span>
                  </div>
                </div>

                {/* Actions */}
                <div className="flex shrink-0 items-center gap-2">
                  <Link
                    href={`/dashboard/tasks/${task.id}`}
                    className="inline-flex items-center gap-2 rounded-lg border border-slate-200 px-3 py-2 text-sm font-medium text-slate-700 hover:bg-slate-50"
                  >
                    <Eye className="h-4 w-4" />
                    View
                  </Link>

                  <button
                    onClick={() => handleDelete(task.id)}
                    disabled={deletingId === task.id}
                    className="inline-flex items-center gap-2 rounded-lg border border-red-200 px-3 py-2 text-sm font-medium text-red-600 hover:bg-red-50 disabled:opacity-50"
                  >
                    <Trash2 className="h-4 w-4" />
                    {deletingId === task.id
                      ? "Deleting..."
                      : "Delete"}
                  </button>
                </div>
              </div>
            </div>
          ))}
        </div>
      )}
    </div>
  );
}
