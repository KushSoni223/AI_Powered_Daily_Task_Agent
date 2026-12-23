
"use client";

import { useCallback, useEffect, useState } from "react";
import Link from "next/link";
import {
  Activity,
  AlertTriangle,
  CheckCircle2,
  Clock3,
  ListTodo,
  RefreshCw,
  Timer,
} from "lucide-react";

import { getTaskAnalytics } from "@/src/features/tasks/task.service";
import type { TaskAnalytics } from "@/src/types";

export default function TaskAnalyticsPage() {
  const [analytics, setAnalytics] = useState<TaskAnalytics | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

 const fetchAnalytics = useCallback(async () => {
  try {
    const data = await getTaskAnalytics();
    setAnalytics(data);
    setError("");
  } catch (err) {
    console.error("Failed to load task analytics:", err);
    setError("Unable to load task analytics. Please try again.");
  } finally {
    setLoading(false);
  }
}, []);

useEffect(() => {
  let cancelled = false;

  const fetchData = async () => {
    try {
      const data = await getTaskAnalytics();

      if (!cancelled) {
        setAnalytics(data);
        setError("");
      }
    } catch (err) {
      if (!cancelled) {
        console.error("Failed to load task analytics:", err);
        setError("Unable to load task analytics. Please try again.");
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

const handleRetry = () => {
  setLoading(true);
  setError("");
  void fetchAnalytics();
};

  const formatHours = (hours: number) => `${hours.toFixed(1)} hrs`;

  const statusItems = analytics
    ? [
        {
          label: "Completed",
          count: analytics.completed_tasks,
          color: "bg-green-500",
        },
        {
          label: "Pending",
          count: analytics.pending_tasks,
          color: "bg-yellow-500",
        },
        {
          label: "In Progress",
          count: analytics.in_progress_tasks,
          color: "bg-blue-500",
        },
        {
          label: "Blocked",
          count: analytics.blocked_tasks,
          color: "bg-red-500",
        },
      ]
    : [];

  const getPercentage = (count: number) => {
    if (!analytics || analytics.total_tasks === 0) return 0;

    return (count / analytics.total_tasks) * 100;
  };

  if (loading) {
    return (
      <div className="flex min-h-[50vh] items-center justify-center">
        <div className="flex items-center gap-3 text-gray-500">
          <RefreshCw className="h-5 w-5 animate-spin" />
          Loading task analytics...
        </div>
      </div>
    );
  }

  if (error || !analytics) {
    return (
      <div className="rounded-xl border border-red-200 bg-red-50 p-6">
        <p className="text-red-700">
          {error || "Analytics data is unavailable."}
        </p>

        <button
          onClick={handleRetry}
          className="mt-4 rounded-lg bg-red-600 px-4 py-2 text-sm font-medium text-white hover:bg-red-700"
        >
          Try Again
        </button>
      </div>
    );
  }

  const summaryCards = [
    {
      title: "Total Tasks",
      value: analytics.total_tasks,
      icon: ListTodo,
      color: "text-blue-600",
      background: "bg-blue-50",
    },
    {
      title: "Completed",
      value: analytics.completed_tasks,
      icon: CheckCircle2,
      color: "text-green-600",
      background: "bg-green-50",
    },
    {
      title: "Overdue",
      value: analytics.overdue_tasks,
      icon: AlertTriangle,
      color: "text-red-600",
      background: "bg-red-50",
    },
    {
      title: "Completion Rate",
      value: `${analytics.completion_rate.toFixed(1)}%`,
      icon: Activity,
      color: "text-purple-600",
      background: "bg-purple-50",
    },
  ];

  return (
    <div className="space-y-8">
      {/* Header */}
      <div className="flex flex-col justify-between gap-4 sm:flex-row sm:items-center">
        <div>
          <h1 className="text-2xl font-bold text-gray-900">
            Task Analytics
          </h1>
          <p className="mt-1 text-sm text-gray-500">
            Monitor task progress and productivity.
          </p>
        </div>

        <div className="flex gap-3">
          <button
            onClick={() => void fetchAnalytics()}
            className="inline-flex items-center gap-2 rounded-lg border border-gray-300 px-4 py-2 text-sm font-medium text-gray-700 hover:bg-gray-50"
          >
            <RefreshCw className="h-4 w-4" />
            Refresh
          </button>

          <Link
            href="/dashboard/tasks"
            className="rounded-lg bg-blue-600 px-4 py-2 text-sm font-medium text-white hover:bg-blue-700"
          >
            View Tasks
          </Link>
        </div>
      </div>

      {/* Summary Cards */}
      <div className="grid grid-cols-1 gap-5 sm:grid-cols-2 xl:grid-cols-4">
        {summaryCards.map((card) => {
          const Icon = card.icon;

          return (
            <div
              key={card.title}
              className="rounded-xl border border-gray-200 bg-white p-5 shadow-sm"
            >
              <div className="flex items-center justify-between">
                <div>
                  <p className="text-sm text-gray-500">
                    {card.title}
                  </p>
                  <h2 className="mt-2 text-2xl font-bold text-gray-900">
                    {card.value}
                  </h2>
                </div>

                <div className={`rounded-lg p-3 ${card.background}`}>
                  <Icon className={`h-6 w-6 ${card.color}`} />
                </div>
              </div>
            </div>
          );
        })}
      </div>

      {/* Task Status Breakdown */}
      <div className="rounded-xl border border-gray-200 bg-white p-6 shadow-sm">
        <div className="mb-6">
          <h2 className="text-lg font-semibold text-gray-900">
            Task Status Breakdown
          </h2>
          <p className="mt-1 text-sm text-gray-500">
            Distribution of tasks by their current status.
          </p>
        </div>

        <div className="space-y-5">
          {statusItems.map((item) => (
            <div key={item.label}>
              <div className="mb-2 flex justify-between text-sm">
                <span className="font-medium text-gray-700">
                  {item.label}
                </span>
                <span className="text-gray-500">
                  {item.count} tasks
                </span>
              </div>

              <div className="h-3 overflow-hidden rounded-full bg-gray-100">
                <div
                  className={`h-full rounded-full ${item.color}`}
                  style={{
                    width: `${getPercentage(item.count)}%`,
                  }}
                />
              </div>
            </div>
          ))}
        </div>
      </div>

      {/* Time Analytics */}
      <div className="grid grid-cols-1 gap-5 md:grid-cols-2">
        <div className="rounded-xl border border-gray-200 bg-white p-6 shadow-sm">
          <div className="flex items-center gap-3">
            <div className="rounded-lg bg-blue-50 p-3">
              <Clock3 className="h-6 w-6 text-blue-600" />
            </div>

            <div>
              <h2 className="font-semibold text-gray-900">
                Estimated Hours
              </h2>
              <p className="text-sm text-gray-500">
                Total planned work time
              </p>
            </div>
          </div>

          <p className="mt-5 text-3xl font-bold text-gray-900">
            {formatHours(analytics.total_estimated_hours)}
          </p>
        </div>

        <div className="rounded-xl border border-gray-200 bg-white p-6 shadow-sm">
          <div className="flex items-center gap-3">
            <div className="rounded-lg bg-purple-50 p-3">
              <Timer className="h-6 w-6 text-purple-600" />
            </div>

            <div>
              <h2 className="font-semibold text-gray-900">
                Actual Hours
              </h2>
              <p className="text-sm text-gray-500">
                Total time spent working
              </p>
            </div>
          </div>

          <p className="mt-5 text-3xl font-bold text-gray-900">
            {formatHours(analytics.total_actual_hours)}
          </p>
        </div>
      </div>

      {/* Productivity Summary */}
      <div className="rounded-xl border border-gray-200 bg-white p-6 shadow-sm">
        <h2 className="text-lg font-semibold text-gray-900">
          Productivity Summary
        </h2>

        <div className="mt-5 grid grid-cols-1 gap-5 sm:grid-cols-3">
          <div>
            <p className="text-sm text-gray-500">Total Tasks</p>
            <p className="mt-1 text-xl font-semibold text-gray-900">
              {analytics.total_tasks}
            </p>
          </div>

          <div>
            <p className="text-sm text-gray-500">Tasks Remaining</p>
            <p className="mt-1 text-xl font-semibold text-gray-900">
              {Math.max(
                0,
                analytics.total_tasks - analytics.completed_tasks
              )}
            </p>
          </div>

          <div>
            <p className="text-sm text-gray-500">Overdue Tasks</p>
            <p className="mt-1 text-xl font-semibold text-red-600">
              {analytics.overdue_tasks}
            </p>
          </div>
        </div>
      </div>
    </div>
  );
}
