
"use client";

import { useEffect, useState, FormEvent } from "react";
import { useParams, useRouter } from "next/navigation";
import Link from "next/link";
import axios from "axios";
import {
  ArrowLeft,
  Save,
  Loader2,
  RefreshCw,
} from "lucide-react";

import {
  Task,
  TaskStatus,
  TaskPriority,
  TaskUpdateRequest,
} from "@/src/types";

import {
  getTaskById,
  updateTask,
} from "@/src/features/tasks/task.service";

export default function EditTaskPage() {
  const params = useParams();
  const router = useRouter();

  const taskId = Number(params.taskId);

const [loadedTaskId, setLoadedTaskId] = useState<number | null>(null);

const isValidTaskId = Number.isInteger(taskId) && taskId > 0;
  const [isSubmitting, setIsSubmitting] = useState(false);
  const [error, setError] = useState("");

  const [formData, setFormData] = useState({
    title: "",
    description: "",
    status: "pending" as TaskStatus,
    priority: "medium" as TaskPriority,
    estimated_hours: "",
    due_date: "",
  });

 useEffect(() => {
  if (!isValidTaskId) return;

  let cancelled = false;

  const loadTask = async () => {
    try {
      const task: Task = await getTaskById(taskId);

      if (cancelled) return;

      setError("");
      setFormData({
        title: task.title,
        description: task.description ?? "",
        status: task.status,
        priority: task.priority,
        estimated_hours:
          task.estimated_hours !== null
            ? String(task.estimated_hours)
            : "",
        due_date: task.due_date ?? "",
      });
    } catch {
      if (!cancelled) {
        setError("Unable to load task. Please try again.");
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

  const handleChange = (
    field: keyof typeof formData,
    value: string
  ) => {
    setFormData((current) => ({
      ...current,
      [field]: value,
    }));
  };

  const handleSubmit = async (
    event: FormEvent<HTMLFormElement>
  ) => {
    event.preventDefault();
    setError("");

    if (formData.title.trim().length < 3) {
      setError("Task title must contain at least 3 characters.");
      return;
    }

    const estimatedHours = formData.estimated_hours
      ? Number(formData.estimated_hours)
      : null;

    if (
      estimatedHours !== null &&
      (!Number.isFinite(estimatedHours) || estimatedHours <= 0)
    ) {
      setError("Estimated hours must be greater than zero.");
      return;
    }

    const updateData: TaskUpdateRequest = {
      title: formData.title.trim(),
      description: formData.description.trim() || null,
      status: formData.status,
      priority: formData.priority,
      estimated_hours: estimatedHours,
      due_date: formData.due_date || null,
    };

    try {
      setIsSubmitting(true);

      await updateTask(taskId, updateData);

      router.push(`/dashboard/tasks/${taskId}`);
    } catch (err) {
      if (axios.isAxiosError(err)) {
        const detail = err.response?.data?.detail;

        setError(
          typeof detail === "string"
            ? detail
            : "Unable to update task. Please check your inputs."
        );
      } else {
        setError("Something went wrong while updating the task.");
      }
    } finally {
      setIsSubmitting(false);
    }
  };

  if (!isValidTaskId) {
  return (
    <div className="rounded-xl border border-red-200 bg-red-50 p-6 text-red-700">
      Invalid task ID.
      <Link href="/dashboard/tasks" className="ml-2 underline">
        Back to Tasks
      </Link>
    </div>
  );
}

  if (loadedTaskId !== taskId) {
    return (
      <div className="flex min-h-[50vh] flex-col items-center justify-center">
        <RefreshCw className="h-8 w-8 animate-spin text-blue-600" />

        <p className="mt-3 text-sm text-slate-500">
          Loading task information...
        </p>
      </div>
    );
  }

  return (
    <div className="mx-auto max-w-3xl space-y-6">
      {/* Heading */}
      <div>
        <Link
          href={`/dashboard/tasks/${taskId}`}
          className="inline-flex items-center gap-2 text-sm text-slate-500 hover:text-slate-900"
        >
          <ArrowLeft className="h-4 w-4" />
          Back to Task
        </Link>

        <h1 className="mt-4 text-2xl font-bold text-slate-900">
          Edit Task
        </h1>

        <p className="mt-1 text-sm text-slate-500">
          Update your task information and progress.
        </p>
      </div>

      {/* Form */}
      <form
        onSubmit={handleSubmit}
        className="space-y-6 rounded-xl border border-slate-200 bg-white p-6 shadow-sm"
      >
        {error && (
          <div className="rounded-lg border border-red-200 bg-red-50 p-3 text-sm text-red-700">
            {error}
          </div>
        )}

        {/* Title */}
        <div>
          <label
            htmlFor="title"
            className="mb-2 block text-sm font-medium text-slate-700"
          >
            Task Title *
          </label>

          <input
            id="title"
            type="text"
            value={formData.title}
            onChange={(event) =>
              handleChange("title", event.target.value)
            }
            minLength={3}
            maxLength={200}
            required
            disabled={isSubmitting}
            className="w-full rounded-lg border border-slate-300 px-3 py-2.5 text-sm outline-none focus:border-blue-500 focus:ring-2 focus:ring-blue-100"
          />
        </div>

        {/* Description */}
        <div>
          <label
            htmlFor="description"
            className="mb-2 block text-sm font-medium text-slate-700"
          >
            Description
          </label>

          <textarea
            id="description"
            rows={4}
            value={formData.description}
            onChange={(event) =>
              handleChange("description", event.target.value)
            }
            disabled={isSubmitting}
            placeholder="Describe the task..."
            className="w-full rounded-lg border border-slate-300 px-3 py-2.5 text-sm outline-none focus:border-blue-500 focus:ring-2 focus:ring-blue-100"
          />
        </div>

        {/* Status and Priority */}
        <div className="grid gap-5 sm:grid-cols-2">
          <div>
            <label
              htmlFor="status"
              className="mb-2 block text-sm font-medium text-slate-700"
            >
              Status
            </label>

            <select
              id="status"
              value={formData.status}
              onChange={(event) =>
                handleChange("status", event.target.value)
              }
              disabled={isSubmitting}
              className="w-full rounded-lg border border-slate-300 px-3 py-2.5 text-sm"
            >
              <option value="pending">Pending</option>
              <option value="in_progress">In Progress</option>
              <option value="completed">Completed</option>
              <option value="blocked">Blocked</option>
            </select>
          </div>

          <div>
            <label
              htmlFor="priority"
              className="mb-2 block text-sm font-medium text-slate-700"
            >
              Priority
            </label>

            <select
              id="priority"
              value={formData.priority}
              onChange={(event) =>
                handleChange("priority", event.target.value)
              }
              disabled={isSubmitting}
              className="w-full rounded-lg border border-slate-300 px-3 py-2.5 text-sm"
            >
              <option value="low">Low</option>
              <option value="medium">Medium</option>
              <option value="high">High</option>
              <option value="urgent">Urgent</option>
            </select>
          </div>
        </div>

        {/* Estimated Hours and Due Date */}
        <div className="grid gap-5 sm:grid-cols-2">
          <div>
            <label
              htmlFor="estimated_hours"
              className="mb-2 block text-sm font-medium text-slate-700"
            >
              Estimated Hours
            </label>

            <input
              id="estimated_hours"
              type="number"
              min="0.01"
              step="0.01"
              value={formData.estimated_hours}
              onChange={(event) =>
                handleChange("estimated_hours", event.target.value)
              }
              disabled={isSubmitting}
              placeholder="Example: 4"
              className="w-full rounded-lg border border-slate-300 px-3 py-2.5 text-sm"
            />
          </div>

          <div>
            <label
              htmlFor="due_date"
              className="mb-2 block text-sm font-medium text-slate-700"
            >
              Due Date
            </label>

            <input
              id="due_date"
              type="date"
              value={formData.due_date}
              onChange={(event) =>
                handleChange("due_date", event.target.value)
              }
              disabled={isSubmitting}
              className="w-full rounded-lg border border-slate-300 px-3 py-2.5 text-sm"
            />
          </div>
        </div>

        {/* Actions */}
        <div className="flex flex-col-reverse gap-3 border-t border-slate-100 pt-5 sm:flex-row sm:justify-end">
          <Link
            href={`/dashboard/tasks/${taskId}`}
            className="rounded-lg border border-slate-300 px-5 py-2.5 text-center text-sm font-medium text-slate-700 hover:bg-slate-50"
          >
            Cancel
          </Link>

          <button
            type="submit"
            disabled={isSubmitting}
            className="inline-flex items-center justify-center gap-2 rounded-lg bg-blue-600 px-5 py-2.5 text-sm font-medium text-white hover:bg-blue-700 disabled:cursor-not-allowed disabled:opacity-50"
          >
            {isSubmitting ? (
              <>
                <Loader2 className="h-4 w-4 animate-spin" />
                Saving...
              </>
            ) : (
              <>
                <Save className="h-4 w-4" />
                Save Changes
              </>
            )}
          </button>
        </div>
      </form>
    </div>
  );
}
