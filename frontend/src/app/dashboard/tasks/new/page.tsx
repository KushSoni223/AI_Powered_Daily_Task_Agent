
"use client";

import { useEffect, useState, FormEvent } from "react";
import { useRouter } from "next/navigation";
import Link from "next/link";
import { ArrowLeft, Save, Loader2 } from "lucide-react";
import axios from "axios";

import { Project, TaskStatus, TaskPriority } from "@/src/types";
import { getProjects } from "@/src/features/projects/project.service";
import { createTask } from "@/src/features/tasks/task.service";

export default function NewTaskPage() {
  const router = useRouter();

  const [projects, setProjects] = useState<Project[]>([]);
  const [isLoadingProjects, setIsLoadingProjects] = useState(true);
  const [isSubmitting, setIsSubmitting] = useState(false);
  const [error, setError] = useState("");

  const [formData, setFormData] = useState({
    project_id: "",
    title: "",
    description: "",
    status: "pending" as TaskStatus,
    priority: "medium" as TaskPriority,
    estimated_hours: "",
    due_date: "",
  });

  useEffect(() => {
    const loadProjects = async () => {
      try {
        const data = await getProjects();
        setProjects(data.filter((project) => project.status === "active"));
      } catch {
        setError("Unable to load projects. Please try again.");
      } finally {
        setIsLoadingProjects(false);
      }
    };

    loadProjects();
  }, []);

  const handleChange = (
    field: keyof typeof formData,
    value: string
  ) => {
    setFormData((current) => ({
      ...current,
      [field]: value,
    }));
  };

  const handleSubmit = async (event: FormEvent<HTMLFormElement>) => {
    event.preventDefault();
    setError("");

    if (!formData.project_id) {
      setError("Please select a project.");
      return;
    }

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

    try {
      setIsSubmitting(true);

      await createTask({
        project_id: Number(formData.project_id),
        title: formData.title.trim(),
        description: formData.description.trim() || null,
        status: formData.status,
        priority: formData.priority,
        estimated_hours: estimatedHours,
        due_date: formData.due_date || null,
      });

      router.push("/dashboard/tasks");
    } catch (err) {
      if (axios.isAxiosError(err)) {
        const detail = err.response?.data?.detail;

        setError(
          typeof detail === "string"
            ? detail
            : "Unable to create task. Please check your inputs."
        );
      } else {
        setError("Something went wrong while creating the task.");
      }
    } finally {
      setIsSubmitting(false);
    }
  };

  return (
    <div className="mx-auto max-w-3xl space-y-6">
      {/* Heading */}
      <div>
        <Link
          href="/dashboard/tasks"
          className="inline-flex items-center gap-2 text-sm text-slate-500 hover:text-slate-900"
        >
          <ArrowLeft className="h-4 w-4" />
          Back to Tasks
        </Link>

        <h1 className="mt-4 text-2xl font-bold text-slate-900">
          Create New Task
        </h1>

        <p className="mt-1 text-sm text-slate-500">
          Add a task to one of your projects.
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

        {/* Project */}
        <div>
          <label
            htmlFor="project_id"
            className="mb-2 block text-sm font-medium text-slate-700"
          >
            Project <span className="text-red-500">*</span>
          </label>

          <select
            id="project_id"
            value={formData.project_id}
            onChange={(event) =>
              handleChange("project_id", event.target.value)
            }
            disabled={isLoadingProjects || isSubmitting}
            required
            className="w-full rounded-lg border border-slate-300 px-3 py-2.5 text-sm outline-none focus:border-blue-500 focus:ring-2 focus:ring-blue-100 disabled:bg-slate-100"
          >
            <option value="">
              {isLoadingProjects
                ? "Loading projects..."
                : "Select a project"}
            </option>

            {projects.map((project) => (
              <option key={project.id} value={project.id}>
                {project.title}
              </option>
            ))}
          </select>

          {!isLoadingProjects && projects.length === 0 && (
            <p className="mt-2 text-sm text-amber-600">
              No active projects found. Create an active project first.
              {" "}
              <Link
                href="/dashboard/projects/new"
                className="font-medium underline"
              >
                Create project
              </Link>
            </p>
          )}
        </div>

        {/* Title */}
        <div>
          <label
            htmlFor="title"
            className="mb-2 block text-sm font-medium text-slate-700"
          >
            Task Title <span className="text-red-500">*</span>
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
            placeholder="Example: Implement authentication API"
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
            value={formData.description}
            onChange={(event) =>
              handleChange("description", event.target.value)
            }
            rows={4}
            disabled={isSubmitting}
            placeholder="Describe what needs to be completed..."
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
            href="/dashboard/tasks"
            className="rounded-lg border border-slate-300 px-5 py-2.5 text-center text-sm font-medium text-slate-700 hover:bg-slate-50"
          >
            Cancel
          </Link>

          <button
            type="submit"
            disabled={
              isSubmitting ||
              isLoadingProjects ||
              projects.length === 0
            }
            className="inline-flex items-center justify-center gap-2 rounded-lg bg-blue-600 px-5 py-2.5 text-sm font-medium text-white hover:bg-blue-700 disabled:cursor-not-allowed disabled:opacity-50"
          >
            {isSubmitting ? (
              <>
                <Loader2 className="h-4 w-4 animate-spin" />
                Creating...
              </>
            ) : (
              <>
                <Save className="h-4 w-4" />
                Create Task
              </>
            )}
          </button>
        </div>
      </form>
    </div>
  );
}
