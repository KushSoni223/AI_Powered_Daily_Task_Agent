
"use client";

import { useEffect, useState } from "react";
import { useParams, useRouter } from "next/navigation";
import Link from "next/link";

import {
  ArrowLeft,
  CalendarDays,
  FolderKanban,
  Pencil,
  AlertCircle,
  Trash2,
  Bot,
} from "lucide-react";

import {
  getProjectById,
  deleteProject,
} from "@/src/features/projects/project.service";

import { Project } from "@/src/types";

const statusStyles: Record<string, string> = {
  active: "bg-blue-100 text-blue-700",
  completed: "bg-green-100 text-green-700",
  archived: "bg-slate-100 text-slate-600",
};

export default function ProjectDetailsPage() {
  const params = useParams();
  const router = useRouter();

  const projectId = Number(params.projectId);

  const [project, setProject] = useState<Project | null>(null);

  const [isLoading, setIsLoading] = useState(true);
  const [isDeleting, setIsDeleting] = useState(false);

  const [error, setError] = useState("");
  const [deleteError, setDeleteError] = useState("");

  // Load project details
  useEffect(() => {
    const loadProject = async () => {
      if (!Number.isInteger(projectId) || projectId <= 0) {
        setError("Invalid project ID.");
        setIsLoading(false);
        return;
      }

      try {
        setError("");

        const data = await getProjectById(projectId);

        setProject(data);
      } catch {
        setError(
          "Unable to load this project. It may not exist or you may not have access."
        );
      } finally {
        setIsLoading(false);
      }
    };

    loadProject();
  }, [projectId]);

  // Format date
  const formatDate = (value: string | null) => {
    if (!value) {
      return "Not set";
    }

    return new Date(`${value}T00:00:00`).toLocaleDateString(
      "en-IN",
      {
        day: "numeric",
        month: "long",
        year: "numeric",
      }
    );
  };

  // Format creation date
  const formatCreatedAt = (value: string) => {
    return new Date(value).toLocaleString("en-IN", {
      dateStyle: "medium",
      timeStyle: "short",
    });
  };

  // Delete project
  const handleDelete = async () => {
    if (!project) return;

    const confirmed = window.confirm(
      `Are you sure you want to delete "${project.title}"? This action cannot be undone.`
    );

    if (!confirmed) {
      return;
    }

    try {
      setIsDeleting(true);
      setDeleteError("");

      await deleteProject(projectId);

      router.push("/dashboard/projects");
      router.refresh();
    } catch {
      setDeleteError(
        "Unable to delete this project. Please try again."
      );
    } finally {
      setIsDeleting(false);
    }
  };

  // Loading state
  if (isLoading) {
    return (
      <div className="flex min-h-64 items-center justify-center">
        <div className="text-center">
          <div className="mx-auto h-8 w-8 animate-spin rounded-full border-4 border-blue-600 border-t-transparent" />

          <p className="mt-3 text-sm text-slate-500">
            Loading project details...
          </p>
        </div>
      </div>
    );
  }

  // Error state
  if (error || !project) {
    return (
      <div className="space-y-5">
        <Link
          href="/dashboard/projects"
          className="inline-flex items-center gap-2 text-sm text-slate-500 hover:text-blue-600"
        >
          <ArrowLeft size={16} />
          Back to projects
        </Link>

        <div className="rounded-xl border border-red-200 bg-red-50 p-6">
          <div className="flex items-center gap-2 text-red-700">
            <AlertCircle size={20} />

            <p className="font-medium">
              {error || "Project not found."}
            </p>
          </div>

          <button
            onClick={() => router.push("/dashboard/projects")}
            className="mt-4 text-sm font-semibold text-red-700 underline"
          >
            Return to projects
          </button>
        </div>
      </div>
    );
  }

  // Project details
  return (
    <div className="mx-auto max-w-4xl space-y-6">

      {/* Navigation */}
      <Link
        href="/dashboard/projects"
        className="inline-flex items-center gap-2 text-sm text-slate-500 hover:text-blue-600"
      >
        <ArrowLeft size={16} />
        Back to projects
      </Link>

      {/* Project heading */}
      <div className="flex flex-col justify-between gap-4 rounded-xl border border-slate-200 bg-white p-6 shadow-sm sm:flex-row sm:items-start">

        <div className="flex items-start gap-4">
          <div className="flex h-12 w-12 shrink-0 items-center justify-center rounded-xl bg-blue-50 text-blue-600">
            <FolderKanban size={25} />
          </div>

          <div>
            <h1 className="text-2xl font-bold text-slate-900">
              {project.title}
            </h1>

            <p className="mt-1 text-sm text-slate-500">
              Project #{project.id}
            </p>

            <span
              className={`mt-3 inline-block rounded-full px-3 py-1 text-xs font-semibold capitalize ${
                statusStyles[project.status] ??
                "bg-slate-100 text-slate-600"
              }`}
            >
              {project.status}
            </span>
          </div>
        </div>

        {/* Edit and Delete */}
        <div className="flex flex-wrap gap-3">

          <Link
            href={`/dashboard/projects/${project.id}/edit`}
            className="inline-flex items-center justify-center gap-2 rounded-lg bg-blue-600 px-4 py-2.5 text-sm font-medium text-white hover:bg-blue-700"
          >
            <Pencil size={16} />
            Edit Project
          </Link>

          <Link
            href={`/dashboard/projects/${project.id}/assistant`}
            className="inline-flex items-center justify-center gap-2 rounded-lg border border-purple-200 px-4 py-2.5 text-sm font-medium text-purple-700 hover:bg-purple-50"
          >
            <Bot size={16} />
            Project AI
          </Link>

          <button
            type="button"
            onClick={handleDelete}
            disabled={isDeleting}
            className="inline-flex items-center justify-center gap-2 rounded-lg border border-red-200 px-4 py-2.5 text-sm font-medium text-red-600 hover:bg-red-50 disabled:cursor-not-allowed disabled:opacity-60"
          >
            <Trash2 size={16} />

            {isDeleting ? "Deleting..." : "Delete Project"}
          </button>

        </div>
      </div>

      {/* Delete error */}
      {deleteError && (
        <div className="rounded-lg border border-red-200 bg-red-50 px-4 py-3 text-sm text-red-700">
          {deleteError}
        </div>
      )}

      {/* Description */}
      <section className="rounded-xl border border-slate-200 bg-white p-6 shadow-sm">
        <h2 className="text-lg font-semibold text-slate-900">
          Description
        </h2>

        <p className="mt-3 whitespace-pre-wrap text-sm leading-7 text-slate-600">
          {project.description || "No description provided."}
        </p>
      </section>

      {/* Project timeline */}
      <section className="rounded-xl border border-slate-200 bg-white p-6 shadow-sm">
        <h2 className="text-lg font-semibold text-slate-900">
          Project Timeline
        </h2>

        <div className="mt-5 grid gap-5 sm:grid-cols-2">

          <div className="rounded-lg bg-slate-50 p-4">
            <div className="flex items-center gap-2 text-sm text-slate-500">
              <CalendarDays size={17} />
              Start Date
            </div>

            <p className="mt-2 font-semibold text-slate-900">
              {formatDate(project.start_date)}
            </p>
          </div>

          <div className="rounded-lg bg-slate-50 p-4">
            <div className="flex items-center gap-2 text-sm text-slate-500">
              <CalendarDays size={17} />
              Due Date
            </div>

            <p className="mt-2 font-semibold text-slate-900">
              {formatDate(project.due_date)}
            </p>
          </div>

        </div>
      </section>

      {/* Project information */}
      <section className="rounded-xl border border-slate-200 bg-white p-6 shadow-sm">
        <h2 className="text-lg font-semibold text-slate-900">
          Project Information
        </h2>

        <div className="mt-4 divide-y divide-slate-100">

          <div className="flex justify-between gap-4 py-3 text-sm">
            <span className="text-slate-500">
              Project ID
            </span>

            <span className="font-medium text-slate-900">
              {project.id}
            </span>
          </div>

          <div className="flex justify-between gap-4 py-3 text-sm">
            <span className="text-slate-500">
              Owner ID
            </span>

            <span className="font-medium text-slate-900">
              {project.user_id}
            </span>
          </div>

          <div className="flex justify-between gap-4 py-3 text-sm">
            <span className="text-slate-500">
              Created At
            </span>

            <span className="text-right font-medium text-slate-900">
              {formatCreatedAt(project.created_at)}
            </span>
          </div>

        </div>
      </section>

    </div>
  );
}
