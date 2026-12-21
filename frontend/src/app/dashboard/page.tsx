
"use client";

import {
  FolderKanban,
  ListTodo,
  Clock3,
  BrainCircuit,
  ArrowUpRight,
} from "lucide-react";
import { useEffect, useState } from "react";
import Link from "next/link";

import { useAuth } from "@/src/features/auth/auth.context";
import { getProjects } from "@/src/features/projects/project.service";
import {
  getTaskAnalytics,
  getTasks,
} from "@/src/features/tasks/task.service";

export default function DashboardPage() {
  const { user } = useAuth();
  const [summary, setSummary] = useState({
    projects: 0,
    tasks: 0,
    hours: 0,
  });
  const [isLoading, setIsLoading] = useState(true);

  useEffect(() => {
    const loadSummary = async () => {
      try {
        const [projects, tasks, analytics] = await Promise.all([
          getProjects(),
          getTasks(),
          getTaskAnalytics(),
        ]);
        setSummary({
          projects: projects.length,
          tasks: tasks.length,
          hours: analytics.total_actual_hours,
        });
      } catch {
        setSummary({ projects: 0, tasks: 0, hours: 0 });
      } finally {
        setIsLoading(false);
      }
    };

    void loadSummary();
  }, []);

  const summaryCards = [
    {
      title: "Total Projects",
      value: isLoading ? "..." : String(summary.projects),
      description: "Your project overview",
      icon: FolderKanban,
    },
    {
      title: "Total Tasks",
      value: isLoading ? "..." : String(summary.tasks),
      description: "Tasks across your projects",
      icon: ListTodo,
    },
    {
      title: "Time Tracked",
      value: isLoading ? "..." : `${summary.hours.toFixed(1)} hrs`,
      description: "Your recorded work hours",
      icon: Clock3,
    },
    {
      title: "AI Insights",
      value: "Ready",
      description: "AI-generated recommendations",
      icon: BrainCircuit,
    },
  ];

  return (
    <div className="mx-auto max-w-7xl space-y-8">

      <section>
        <p className="text-sm font-medium text-blue-600">
          YOUR WORKSPACE
        </p>

        <h1 className="mt-2 text-2xl font-bold text-slate-900 md:text-3xl">
          Welcome back, {user?.name || "Developer"}!
        </h1>

        <p className="mt-2 text-sm text-slate-500">
          Here&apos;s your workspace for planning, managing,
          and completing your daily development tasks.
        </p>
      </section>

      <section className="grid grid-cols-1 gap-5 sm:grid-cols-2 xl:grid-cols-4">
        {summaryCards.map((card) => {
          const Icon = card.icon;

          return (
            <div
              key={card.title}
              className="rounded-xl border border-slate-200 bg-white p-5 shadow-sm"
            >
              <div className="flex items-center justify-between">
                <p className="text-sm font-medium text-slate-500">
                  {card.title}
                </p>

                <div className="rounded-lg bg-blue-50 p-2">
                  <Icon size={20} className="text-blue-600" />
                </div>
              </div>

              <p className="mt-5 text-3xl font-bold text-slate-900">
                {card.value}
              </p>

              <p className="mt-2 text-xs text-slate-500">
                {card.description}
              </p>
            </div>
          );
        })}
      </section>

      <section className="grid grid-cols-1 gap-6 lg:grid-cols-3">

        <div className="rounded-xl border border-slate-200 bg-white p-6 lg:col-span-2">
          <div className="flex items-center gap-3">
            <div className="rounded-lg bg-blue-50 p-3">
              <BrainCircuit className="text-blue-600" size={24} />
            </div>

            <div>
              <h2 className="font-semibold text-slate-900">
                AI Task Assistant
              </h2>

              <p className="text-sm text-slate-500">
                Your intelligent development companion
              </p>
            </div>
          </div>

          <p className="mt-5 text-sm leading-6 text-slate-600">
            Get help planning your work, breaking down complex
            tasks, identifying project risks, and improving
            your daily productivity.
          </p>

          <Link
            href="/dashboard/ai"
            className="mt-5 inline-flex items-center gap-2 text-sm font-semibold text-blue-600 hover:text-blue-700"
          >
            Explore AI Assistant
            <ArrowUpRight size={16} />
          </Link>
        </div>

        <div className="rounded-xl border border-slate-200 bg-white p-6">
          <h2 className="font-semibold text-slate-900">
            Getting Started
          </h2>

          <p className="mt-2 text-sm text-slate-500">
            Organize your development workflow.
          </p>

          <div className="mt-5 space-y-4">
            <Link
              href="/dashboard/projects"
              className="block rounded-lg border border-slate-200 p-3 transition hover:border-blue-300 hover:bg-blue-50"
            >
              <p className="text-sm font-medium text-slate-800">
                Create a project
              </p>
              <p className="mt-1 text-xs text-slate-500">
                Organize your development work.
              </p>
            </Link>

            <Link
              href="/dashboard/tasks"
              className="block rounded-lg border border-slate-200 p-3 transition hover:border-blue-300 hover:bg-blue-50"
            >
              <p className="text-sm font-medium text-slate-800">
                Manage tasks
              </p>
              <p className="mt-1 text-xs text-slate-500">
                Track your daily progress.
              </p>
            </Link>
          </div>
        </div>

      </section>
    </div>
  );
}
