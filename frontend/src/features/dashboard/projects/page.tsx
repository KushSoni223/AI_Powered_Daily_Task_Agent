
"use client";

import { useEffect, useState } from "react";
import Link from "next/link";
import {
  FolderKanban,
  Plus,
  CalendarDays,
  AlertCircle,
} from "lucide-react";

import { Project } from "@/src/types";
import { getProjects } from "@/src/features/projects/project.service";

const statusStyles: Record<string, string> = {
  active: "bg-blue-100 text-blue-700",
  completed: "bg-green-100 text-green-700",
  archived: "bg-slate-100 text-slate-600",
};

export default function ProjectsPage() {
  const [projects, setProjects] = useState<Project[]>([]);
  const [isLoading, setIsLoading] = useState(true);
  const [error, setError] = useState("");

  useEffect(() => {
  let cancelled = false;

  const fetchData = async () => {
    try {
      const data = await getProjects();

      if (!cancelled) {
        setProjects(data);
        setError("");
      }
    } catch {
      if (!cancelled) {
        setError("Unable to load projects. Please try again.");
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
}, []);

const handleRetry = async () => {
  setIsLoading(true);
  setError("");

  try {
    const data = await getProjects();
    setProjects(data);
  } catch {
    setError("Unable to load projects. Please try again.");
  } finally {
    setIsLoading(false);
  }
};

  const formatDate = (value: string | null) => {
    if (!value) return "Not set";

    return new Date(`${value}T00:00:00`).toLocaleDateString(
      "en-IN",
      {
        day: "numeric",
        month: "short",
        year: "numeric",
      }
    );
  };

  return (
    <div className="space-y-8">

      {/* Page heading */}
      <div className="flex flex-col justify-between gap-4 sm:flex-row sm:items-center">
        <div>
          <h1 className="text-2xl font-bold text-slate-900">
            Projects
          </h1>

          <p className="mt-1 text-sm text-slate-500">
            Organize and manage your development projects.
          </p>
        </div>

        <Link
          href="/dashboard/projects/new"
          className="inline-flex items-center justify-center gap-2 rounded-lg bg-blue-600 px-4 py-2.5 text-sm font-medium text-white transition hover:bg-blue-700"
        >
          <Plus size={18} />
          Create Project
        </Link>
      </div>

      {/* Project count */}
      {!isLoading && !error && (
        <div className="text-sm text-slate-500">
          {projects.length}{" "}
          {projects.length === 1 ? "project" : "projects"} found
        </div>
      )}

      {/* Loading */}
      {isLoading && (
        <div className="flex items-center justify-center rounded-xl border border-slate-200 bg-white py-16">
          <div className="text-center">
            <div className="mx-auto h-8 w-8 animate-spin rounded-full border-4 border-blue-600 border-t-transparent" />

            <p className="mt-3 text-sm text-slate-500">
              Loading your projects...
            </p>
          </div>
        </div>
      )}

      {/* Error */}
      {!isLoading && error && (
        <div className="rounded-xl border border-red-200 bg-red-50 p-5">
          <div className="flex items-center gap-2 text-red-700">
            <AlertCircle size={20} />

            <p className="text-sm font-medium">
              {error}
            </p>
          </div>

          <button
            onClick={handleRetry}
            className="mt-3 text-sm font-semibold text-red-700 underline"
          >
            Try again
          </button>
        </div>
      )}

      {/* Empty state */}
      {!isLoading && !error && projects.length === 0 && (
        <div className="rounded-xl border border-dashed border-slate-300 bg-white px-6 py-16 text-center">
          <FolderKanban
            size={42}
            className="mx-auto text-slate-400"
          />

          <h2 className="mt-4 text-lg font-semibold text-slate-900">
            No projects yet
          </h2>

          <p className="mt-2 text-sm text-slate-500">
            Create your first project to start organizing your work.
          </p>

          <Link
            href="/dashboard/projects/new"
            className="mt-5 inline-flex items-center gap-2 rounded-lg bg-blue-600 px-4 py-2.5 text-sm font-medium text-white hover:bg-blue-700"
          >
            <Plus size={18} />
            Create your first project
          </Link>
        </div>
      )}

      {/* Project cards */}
      {!isLoading && !error && projects.length > 0 && (
        <div className="grid gap-5 sm:grid-cols-2 xl:grid-cols-3">
          {projects.map((project) => (
            <Link
              key={project.id}
              href={`/dashboard/projects/${project.id}`}
              className="group rounded-xl border border-slate-200 bg-white p-5 shadow-sm transition hover:-translate-y-1 hover:border-blue-300 hover:shadow-md"
            >
              <div className="flex items-start justify-between gap-3">
                <div className="flex h-11 w-11 items-center justify-center rounded-lg bg-blue-50 text-blue-600">
                  <FolderKanban size={22} />
                </div>

                <span
                  className={`rounded-full px-3 py-1 text-xs font-semibold capitalize ${
                    statusStyles[project.status] ??
                    "bg-slate-100 text-slate-600"
                  }`}
                >
                  {project.status}
                </span>
              </div>

              <h2 className="mt-5 line-clamp-1 text-lg font-semibold text-slate-900 group-hover:text-blue-600">
                {project.title}
              </h2>

              <p className="mt-2 line-clamp-2 min-h-10 text-sm text-slate-500">
                {project.description || "No description provided."}
              </p>

              <div className="mt-5 space-y-2 border-t border-slate-100 pt-4">
                <div className="flex items-center gap-2 text-xs text-slate-500">
                  <CalendarDays size={15} />

                  <span>
                    Start: {formatDate(project.start_date)}
                  </span>
                </div>

                <div className="flex items-center gap-2 text-xs text-slate-500">
                  <CalendarDays size={15} />

                  <span>
                    Due: {formatDate(project.due_date)}
                  </span>
                </div>
              </div>

              <div className="mt-4 text-sm font-medium text-blue-600">
                View project →
              </div>
            </Link>
          ))}
        </div>
      )}

    </div>
  );
}
