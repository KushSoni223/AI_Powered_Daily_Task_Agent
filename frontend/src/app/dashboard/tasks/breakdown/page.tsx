
"use client";

import { useEffect, useState } from "react";
import {
  AlertCircle,
  Brain,
  CheckCircle2,
  Clock,
  Loader2,
  Plus,
  Sparkles,
  Trash2,
} from "lucide-react";

import { getTasks } from "@/src/features/tasks/task.service";

import {
  generateTaskBreakdown,
  saveApprovedSubtasks,
  getAISubtasks,
} from "@/src/features/ai/ai.service";

import {
  AITaskBreakdownResponse,
  AISubtaskRecommendation,
  SubtaskPriority,
} from "@/src/features/ai/ai.types";

import { Task } from "@/src/types";

export default function TaskBreakdownPage() {
  const [tasks, setTasks] = useState<Task[]>([]);
  const [selectedTaskId, setSelectedTaskId] = useState("");

  const [breakdown, setBreakdown] =
    useState<AITaskBreakdownResponse | null>(null);

  const [savedSubtasks, setSavedSubtasks] =
    useState<Task[]>([]);

  const [loadingTasks, setLoadingTasks] = useState(true);
  const [generating, setGenerating] = useState(false);
  const [saving, setSaving] = useState(false);
  const [loadingSaved, setLoadingSaved] = useState(false);

  const [error, setError] = useState("");
  const [success, setSuccess] = useState("");

  useEffect(() => {
    const loadTasks = async () => {
      try {
        setLoadingTasks(true);

        const response = await getTasks();

        setTasks(
          response.filter(
            (task) => task.status !== "completed"
          )
        );
      } catch (err) {
        console.error("Unable to load tasks:", err);
        setError("Unable to load your tasks.");
      } finally {
        setLoadingTasks(false);
      }
    };

    loadTasks();
  }, []);

  const handleTaskChange = async (taskId: string) => {
    setSelectedTaskId(taskId);
    setBreakdown(null);
    setSavedSubtasks([]);
    setError("");
    setSuccess("");

    if (!taskId) return;

    try {
      setLoadingSaved(true);

      const response = await getAISubtasks(Number(taskId));

      setSavedSubtasks(response);
    } catch (err) {
      console.error("Unable to load saved subtasks:", err);
      setError("Unable to load existing subtasks.");
    } finally {
      setLoadingSaved(false);
    }
  };

  const handleGenerate = async () => {
    if (!selectedTaskId) return;

    try {
      setGenerating(true);
      setError("");
      setSuccess("");
      setBreakdown(null);

      const response = await generateTaskBreakdown(
        Number(selectedTaskId)
      );

      setBreakdown(response);
    } catch (err: unknown) {
      console.error("Task breakdown failed:", err);

      const message =
        typeof err === "object" &&
        err !== null &&
        "response" in err
          ? (
              err as {
                response?: {
                  data?: {
                    detail?: string;
                  };
                };
              }
            ).response?.data?.detail
          : undefined;

      setError(
        message || "Unable to generate task breakdown."
      );
    } finally {
      setGenerating(false);
    }
  };

  const updateSubtask = (
    index: number,
    field: keyof AISubtaskRecommendation,
    value: string | number
  ) => {
    if (!breakdown) return;

    const updatedSubtasks = [...breakdown.subtasks];

    updatedSubtasks[index] = {
      ...updatedSubtasks[index],
      [field]: value,
    };

    setBreakdown({
      ...breakdown,
      subtasks: updatedSubtasks,
      total_estimated_hours: updatedSubtasks.reduce(
        (total, subtask) =>
          total + subtask.estimated_hours,
        0
      ),
    });
  };

  const removeSubtask = (index: number) => {
    if (!breakdown) return;

    const updatedSubtasks = breakdown.subtasks.filter(
      (_, currentIndex) => currentIndex !== index
    );

    setBreakdown({
      ...breakdown,
      subtasks: updatedSubtasks,
      total_estimated_hours: updatedSubtasks.reduce(
        (total, subtask) =>
          total + subtask.estimated_hours,
        0
      ),
    });
  };

  const addSubtask = () => {
    if (!breakdown || breakdown.subtasks.length >= 8) return;

    setBreakdown({
      ...breakdown,
      subtasks: [
        ...breakdown.subtasks,
        {
          title: "",
          description: "",
          priority: "medium",
          estimated_hours: 1,
        },
      ],
      total_estimated_hours:
        breakdown.total_estimated_hours + 1,
    });
  };

  const handleSave = async () => {
    if (!breakdown || !selectedTaskId) return;

    if (
      breakdown.subtasks.length < 1 ||
      breakdown.subtasks.length > 8
    ) {
      setError("You must approve between 1 and 8 subtasks.");
      return;
    }

    const invalidSubtask = breakdown.subtasks.some(
      (subtask) =>
        subtask.title.trim().length < 3 ||
        subtask.title.trim().length > 200 ||
        subtask.estimated_hours <= 0 ||
        subtask.estimated_hours > 100 ||
        !Number.isFinite(subtask.estimated_hours) ||
        !subtask.description.trim()
    );

    if (invalidSubtask) {
      setError(
        "Check each subtask. Titles, descriptions, and estimated hours must be valid."
      );
      return;
    }

    try {
      setSaving(true);
      setError("");
      setSuccess("");

      const response = await saveApprovedSubtasks(
        Number(selectedTaskId),
        {
          subtasks: breakdown.subtasks.map((subtask) => ({
            ...subtask,
            title: subtask.title.trim(),
            description: subtask.description.trim(),
          })),
        }
      );

      setSavedSubtasks(response.subtasks);
      setBreakdown(null);

      setSuccess(
        `${response.total_subtasks} subtasks successfully saved.`
      );
    } catch (err: unknown) {
      console.error("Saving subtasks failed:", err);

      const message =
        typeof err === "object" &&
        err !== null &&
        "response" in err
          ? (
              err as {
                response?: {
                  data?: {
                    detail?: string;
                  };
                };
              }
            ).response?.data?.detail
          : undefined;

      setError(message || "Unable to save approved subtasks.");
    } finally {
      setSaving(false);
    }
  };

  const getPriorityColor = (priority: SubtaskPriority) => {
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
  };

  return (
    <div className="space-y-6">
      {/* Header */}
      <div>
        <div className="flex items-center gap-2">
          <Brain className="h-7 w-7 text-indigo-600" />

          <h1 className="text-2xl font-bold text-gray-900">
            AI Task Breakdown
          </h1>
        </div>

        <p className="mt-2 text-sm text-gray-500">
          Convert large development tasks into smaller,
          actionable subtasks with AI.
        </p>
      </div>

      {/* Task Selection */}
      <div className="rounded-xl border border-gray-200 bg-white p-6 shadow-sm">
        <label
          htmlFor="parent-task"
          className="mb-2 block text-sm font-medium text-gray-700"
        >
          Select Parent Task
        </label>

        <select
          id="parent-task"
          value={selectedTaskId}
          disabled={loadingTasks}
          onChange={(event) =>
            handleTaskChange(event.target.value)
          }
          className="w-full rounded-lg border border-gray-300 bg-white px-4 py-3 text-sm text-gray-900 outline-none focus:border-indigo-500 focus:ring-2 focus:ring-indigo-100"
        >
          <option value="">
            {loadingTasks
              ? "Loading tasks..."
              : "Choose a task"}
          </option>

          {tasks.map((task) => (
            <option key={task.id} value={task.id}>
              {task.title}
            </option>
          ))}
        </select>

        <p className="mt-2 text-xs text-gray-500">
          Completed tasks cannot be broken down.
        </p>

        <button
          type="button"
          onClick={handleGenerate}
          disabled={
            !selectedTaskId ||
            generating ||
            loadingSaved ||
            loadingTasks
          }
          className="mt-5 flex items-center justify-center gap-2 rounded-lg bg-indigo-600 px-5 py-3 text-sm font-semibold text-white transition hover:bg-indigo-700 disabled:cursor-not-allowed disabled:opacity-50"
        >
          {generating ? (
            <>
              <Loader2 className="h-4 w-4 animate-spin" />
              Generating Breakdown...
            </>
          ) : (
            <>
              <Sparkles className="h-4 w-4" />
              Generate AI Breakdown
            </>
          )}
        </button>
      </div>

      {/* Notifications */}
      {error && (
        <div className="flex items-start gap-2 rounded-lg border border-red-200 bg-red-50 p-4 text-sm text-red-700">
          <AlertCircle className="h-5 w-5 shrink-0" />
          {error}
        </div>
      )}

      {success && (
        <div className="flex items-start gap-2 rounded-lg border border-green-200 bg-green-50 p-4 text-sm text-green-700">
          <CheckCircle2 className="h-5 w-5 shrink-0" />
          {success}
        </div>
      )}

      {/* AI Breakdown Results */}
      {breakdown && (
        <div className="space-y-5">
          <div className="rounded-xl border border-indigo-100 bg-indigo-50 p-5">
            <div className="flex items-center gap-2">
              <Sparkles className="h-5 w-5 text-indigo-600" />

              <h2 className="font-semibold text-indigo-900">
                AI Breakdown Summary
              </h2>
            </div>

            <p className="mt-3 text-sm leading-6 text-indigo-800">
              {breakdown.summary}
            </p>

            <div className="mt-4 flex flex-wrap gap-5 text-sm font-medium text-indigo-900">
              <span>
                {breakdown.subtasks.length} subtasks
              </span>

              <span className="flex items-center gap-1">
                <Clock className="h-4 w-4" />
                {breakdown.total_estimated_hours.toFixed(2)} hours
              </span>
            </div>
          </div>

          <div className="flex flex-wrap items-center justify-between gap-3">
            <h2 className="text-xl font-bold text-gray-900">
              Review Recommended Subtasks
            </h2>

            <button
              type="button"
              onClick={addSubtask}
              disabled={breakdown.subtasks.length >= 8}
              className="flex items-center gap-2 rounded-lg border border-gray-300 bg-white px-4 py-2 text-sm font-medium text-gray-700 hover:bg-gray-50 disabled:opacity-50"
            >
              <Plus className="h-4 w-4" />
              Add Subtask
            </button>
          </div>

          {breakdown.subtasks.map((subtask, index) => (
            <div
              key={index}
              className="rounded-xl border border-gray-200 bg-white p-5 shadow-sm"
            >
              <div className="mb-4 flex items-center justify-between">
                <h3 className="font-semibold text-gray-900">
                  Subtask {index + 1}
                </h3>

                <button
                  type="button"
                  onClick={() => removeSubtask(index)}
                  className="rounded-lg p-2 text-red-500 hover:bg-red-50"
                  title="Remove subtask"
                >
                  <Trash2 className="h-4 w-4" />
                </button>
              </div>

              <div className="space-y-4">
                <div>
                  <label className="mb-1 block text-xs font-medium text-gray-600">
                    Title
                  </label>

                  <input
                    value={subtask.title}
                    onChange={(event) =>
                      updateSubtask(
                        index,
                        "title",
                        event.target.value
                      )
                    }
                    maxLength={200}
                    className="w-full rounded-lg border border-gray-300 px-3 py-2 text-sm outline-none focus:border-indigo-500"
                  />
                </div>

                <div>
                  <label className="mb-1 block text-xs font-medium text-gray-600">
                    Description
                  </label>

                  <textarea
                    rows={3}
                    value={subtask.description}
                    onChange={(event) =>
                      updateSubtask(
                        index,
                        "description",
                        event.target.value
                      )
                    }
                    className="w-full rounded-lg border border-gray-300 px-3 py-2 text-sm outline-none focus:border-indigo-500"
                  />
                </div>

                <div className="grid grid-cols-1 gap-4 sm:grid-cols-2">
                  <div>
                    <label className="mb-1 block text-xs font-medium text-gray-600">
                      Priority
                    </label>

                    <select
                      value={subtask.priority}
                      onChange={(event) =>
                        updateSubtask(
                          index,
                          "priority",
                          event.target.value
                        )
                      }
                      className="w-full rounded-lg border border-gray-300 bg-white px-3 py-2 text-sm"
                    >
                      <option value="urgent">Urgent</option>
                      <option value="high">High</option>
                      <option value="medium">Medium</option>
                      <option value="low">Low</option>
                    </select>
                  </div>

                  <div>
                    <label className="mb-1 block text-xs font-medium text-gray-600">
                      Estimated Hours
                    </label>

                    <input
                      type="number"
                      min="0.01"
                      max="100"
                      step="0.25"
                      value={subtask.estimated_hours}
                      onChange={(event) =>
                        updateSubtask(
                          index,
                          "estimated_hours",
                          Number(event.target.value)
                        )
                      }
                      className="w-full rounded-lg border border-gray-300 px-3 py-2 text-sm"
                    />
                  </div>
                </div>

                <div>
                  <span
                    className={`inline-flex rounded-full px-3 py-1 text-xs font-semibold capitalize ${getPriorityColor(
                      subtask.priority
                    )}`}
                  >
                    {subtask.priority} priority
                  </span>
                </div>
              </div>
            </div>
          ))}

          <div className="flex flex-col gap-3 rounded-xl border border-gray-200 bg-white p-5 sm:flex-row sm:items-center sm:justify-between">
            <div>
              <p className="text-sm text-gray-500">
                Updated total estimated effort
              </p>

              <p className="text-2xl font-bold text-gray-900">
                {breakdown.total_estimated_hours.toFixed(2)} hours
              </p>
            </div>

            <button
              type="button"
              onClick={handleSave}
              disabled={saving || breakdown.subtasks.length === 0}
              className="flex items-center justify-center gap-2 rounded-lg bg-green-600 px-5 py-3 text-sm font-semibold text-white hover:bg-green-700 disabled:opacity-50"
            >
              {saving ? (
                <>
                  <Loader2 className="h-4 w-4 animate-spin" />
                  Saving...
                </>
              ) : (
                <>
                  <CheckCircle2 className="h-4 w-4" />
                  Approve & Save Subtasks
                </>
              )}
            </button>
          </div>
        </div>
      )}

      {/* Previously Saved Subtasks */}
      {savedSubtasks.length > 0 && !breakdown && (
        <div className="rounded-xl border border-gray-200 bg-white p-6 shadow-sm">
          <h2 className="mb-4 text-lg font-semibold text-gray-900">
            Existing Subtasks
          </h2>

          <div className="space-y-3">
            {savedSubtasks.map((subtask) => (
              <div
                key={subtask.id}
                className="flex flex-col justify-between gap-2 rounded-lg border border-gray-100 p-4 sm:flex-row sm:items-center"
              >
                <div>
                  <p className="font-medium text-gray-900">
                    {subtask.title}
                  </p>

                  <p className="mt-1 text-xs text-gray-500">
                    {subtask.description || "No description"}
                  </p>
                </div>

                <div className="flex items-center gap-3 text-sm text-gray-600">
                  <span className="capitalize">
                    {subtask.priority}
                  </span>

                  <span>
                    {subtask.estimated_hours ?? "—"} hours
                  </span>
                </div>
              </div>
            ))}
          </div>
        </div>
      )}
    </div>
  );
}
