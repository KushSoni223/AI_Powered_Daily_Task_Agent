
"use client";

import { useEffect, useState } from "react";
import { useParams, useRouter } from "next/navigation";
import TaskTimeTracking from "@/src/features/tasks/task-time-tracking";
import Link from "next/link";

import {
  ArrowLeft,
  Pencil,
  Trash2,
  CalendarDays,
  Clock,
  FolderKanban,
  AlertCircle,
  RefreshCw,
} from "lucide-react";

import { Task } from "@/src/types";
import {
  getTaskById,
  deleteTask,
} from "@/src/features/tasks/task.service";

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

export default function TaskDetailsPage() {
  const params = useParams();
  const router = useRouter();

  const taskId = Number(params.taskId);

  const [task, setTask] = useState<Task | null>(null);
const [loadedTaskId, setLoadedTaskId] = useState<number | null>(null);

const isValidTaskId = Number.isInteger(taskId) && taskId > 0;
  const [error, setError] = useState("");
  const [isDeleting, setIsDeleting] = useState(false);

  useEffect(() => {
  if (!isValidTaskId) return;

  let cancelled = false;

  const loadTask = async () => {
    try {
      const data = await getTaskById(taskId);

      if (cancelled) return;

      setError("");
      setTask(data);
    } catch {
      if (!cancelled) {
        setError("Unable to load task details. Please try again.");
      }
    } finally {
      if (!cancelled) {
        setLoadedTaskId(taskId);
      }
    }
  };

  void loadTask();

  return () => {
    cancelled = true;
  };
}, [taskId, isValidTaskId]);

  const handleDelete = async () => {
    if (!task) return;

    const confirmed = window.confirm(
      `Are you sure you want to delete "${task.title}"?`
    );

    if (!confirmed) return;

    try {
      setIsDeleting(true);

      await deleteTask(task.id);

      router.push("/dashboard/tasks");
    } catch {
      setError("Unable to delete task. Please try again.");
      setIsDeleting(false);
    }
  };

  const formatDate = (value: string | null) => {
    if (!value) return "Not specified";

    return new Date(`${value}T00:00:00`).toLocaleDateString(
      "en-IN",
      {
        day: "numeric",
        month: "long",
        year: "numeric",
      }
    );
  };

  if (!isValidTaskId) {
  return (
    <div className="space-y-4">
      <Link href="/dashboard/tasks">
        Back to Tasks
      </Link>
      <div className="rounded-xl border border-red-200 bg-red-50 p-6 text-red-700">
        Invalid task ID.
      </div>
    </div>
  );
}

  if (loadedTaskId !== taskId) {
    return (
      <div className="flex min-h-[50vh] flex-col items-center justify-center">
        <RefreshCw className="h-8 w-8 animate-spin text-blue-600" />
        <p className="mt-3 text-sm text-slate-500">
          Loading task details...
        </p>
      </div>
    );
  }

  if (error && !task) {
    return (
      <div className="space-y-4">
        <Link
          href="/dashboard/tasks"
          className="inline-flex items-center gap-2 text-sm text-slate-500 hover:text-slate-900"
        >
          <ArrowLeft className="h-4 w-4" />
          Back to Tasks
        </Link>

        <div className="rounded-xl border border-red-200 bg-red-50 p-6 text-red-700">
          <AlertCircle className="mb-2 h-6 w-6" />
          {error}
        </div>
      </div>
    );
  }

  if (!task) return null;

  return (
    <div className="mx-auto max-w-4xl space-y-6">
      {/* Header */}
      <div>
        <Link
          href="/dashboard/tasks"
          className="inline-flex items-center gap-2 text-sm text-slate-500 hover:text-slate-900"
        >
          <ArrowLeft className="h-4 w-4" />
          Back to Tasks
        </Link>

        <div className="mt-4 flex flex-col gap-4 sm:flex-row sm:items-start sm:justify-between">
          <div>
            <h1 className="text-2xl font-bold text-slate-900">
              {task.title}
            </h1>

            <p className="mt-1 text-sm text-slate-500">
              Task #{task.id}
            </p>
          </div>

          <div className="flex gap-2">
            <Link
              href={`/dashboard/tasks/${task.id}/edit`}
              className="inline-flex items-center gap-2 rounded-lg bg-blue-600 px-4 py-2 text-sm font-medium text-white hover:bg-blue-700"
            >
              <Pencil className="h-4 w-4" />
              Edit
            </Link>

            <button
              onClick={handleDelete}
              disabled={isDeleting}
              className="inline-flex items-center gap-2 rounded-lg border border-red-200 px-4 py-2 text-sm font-medium text-red-600 hover:bg-red-50 disabled:opacity-50"
            >
              <Trash2 className="h-4 w-4" />
              {isDeleting ? "Deleting..." : "Delete"}
            </button>
          </div>
        </div>
      </div>

      {error && (
        <div className="rounded-lg border border-red-200 bg-red-50 p-3 text-sm text-red-700">
          {error}
        </div>
      )}

      {/* Status and Priority */}
      <div className="flex flex-wrap gap-3">
        <span
          className={`rounded-full px-4 py-2 text-sm font-medium ${
            statusStyles[task.status] || "bg-slate-100 text-slate-700"
          }`}
        >
          Status: {task.status.replace("_", " ")}
        </span>

        <span
          className={`rounded-full px-4 py-2 text-sm font-medium ${
            priorityStyles[task.priority] || "bg-slate-100 text-slate-700"
          }`}
        >
          Priority: {task.priority}
        </span>
      </div>

      {/* Description */}
      <section className="rounded-xl border border-slate-200 bg-white p-6 shadow-sm">
        <h2 className="text-lg font-semibold text-slate-900">
          Description
        </h2>

        <p className="mt-3 whitespace-pre-wrap text-sm leading-7 text-slate-600">
          {task.description || "No description provided."}
        </p>
      </section>

      {/* Task Information */}
      <section className="rounded-xl border border-slate-200 bg-white p-6 shadow-sm">
        <h2 className="text-lg font-semibold text-slate-900">
          Task Information
        </h2>

        <div className="mt-5 grid gap-6 sm:grid-cols-2">
          <InfoItem
            icon={<FolderKanban className="h-5 w-5" />}
            label="Project ID"
            value={`Project #${task.project_id}`}
          />

          <InfoItem
            icon={<CalendarDays className="h-5 w-5" />}
            label="Due Date"
            value={formatDate(task.due_date)}
          />

          <InfoItem
            icon={<Clock className="h-5 w-5" />}
            label="Estimated Hours"
            value={
              task.estimated_hours !== null
                ? `${task.estimated_hours} hours`
                : "Not estimated"
            }
          />

          <InfoItem
            icon={<Clock className="h-5 w-5" />}
            label="Actual Hours"
            value={`${task.actual_hours} hours`}
          />

          <InfoItem
            icon={<CalendarDays className="h-5 w-5" />}
            label="Created At"
            value={new Date(task.created_at).toLocaleString("en-IN")}
          />

          <InfoItem
            icon={<CalendarDays className="h-5 w-5" />}
            label="Completed At"
            value={
              task.completed_at
                ? new Date(task.completed_at).toLocaleString("en-IN")
                : "Not completed"
            }
          />

          <InfoItem
            icon={<FolderKanban className="h-5 w-5" />}
            label="Parent Task"
            value={
              task.parent_task_id
                ? `Task #${task.parent_task_id}`
                : "No parent task"
            }
          />
        </div>
      </section>

      {/* Time tracking placeholder */}
      {/* <section className="rounded-xl border border-slate-200 bg-white p-6 shadow-sm">
        <h2 className="text-lg font-semibold text-slate-900">
          Time Tracking
        </h2>

        <p className="mt-2 text-sm text-slate-500">
          You have tracked {task.actual_hours} hours on this task.
          Time-entry history and analysis will be connected in the
          next implementation step.
        </p>
      </section> */}
      <TaskTimeTracking taskId={task.id} />
    </div>
  );
}

function InfoItem({
  icon,
  label,
  value,
}: {
  icon: React.ReactNode;
  label: string;
  value: string;
}) {
  return (
    <div className="flex items-start gap-3">
      <div className="rounded-lg bg-slate-100 p-2 text-slate-600">
        {icon}
      </div>

      <div>
        <p className="text-xs text-slate-500">{label}</p>
        <p className="mt-1 text-sm font-medium text-slate-900">
          {value}
        </p>
      </div>
    </div>
  );
}
