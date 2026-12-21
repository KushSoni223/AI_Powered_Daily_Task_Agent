
"use client";

import { useState } from "react";
import {
  AlertCircle,
  Brain,
  Clock,
  Lightbulb,
  Loader2,
  Sparkles,
  Target,
  CheckCircle2,
} from "lucide-react";

import {
  estimateTaskCompletion,
} from "@/src/features/ai/ai.service";

import {
  TaskEstimationResponse,
  ExperienceLevel,
} from "@/src/features/ai/ai.types";

export default function TaskEstimationPage() {
  const [title, setTitle] = useState("");
  const [description, setDescription] = useState("");
  const [experienceLevel, setExperienceLevel] =
    useState<ExperienceLevel>("intermediate");

  const [result, setResult] =
    useState<TaskEstimationResponse | null>(null);

  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  const handleEstimate = async (
    event: React.FormEvent<HTMLFormElement>
  ) => {
    event.preventDefault();

    setError("");
    setResult(null);
    setLoading(true);

    try {
      const response = await estimateTaskCompletion({
        title: title.trim(),
        description: description.trim(),
        experience_level: experienceLevel,
      });

      setResult(response);
    } catch (err: unknown) {
      console.error("Task estimation failed:", err);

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
        message ||
          "Unable to estimate this task. Please try again."
      );
    } finally {
      setLoading(false);
    }
  };

  const getComplexityColor = (complexity: string) => {
    switch (complexity) {
      case "low":
        return "bg-green-100 text-green-700";
      case "medium":
        return "bg-yellow-100 text-yellow-700";
      case "high":
        return "bg-orange-100 text-orange-700";
      case "very_high":
        return "bg-red-100 text-red-700";
      default:
        return "bg-gray-100 text-gray-700";
    }
  };

  const getConfidenceColor = (confidence: string) => {
    switch (confidence) {
      case "high":
        return "text-green-700 bg-green-50";
      case "medium":
        return "text-yellow-700 bg-yellow-50";
      case "low":
        return "text-red-700 bg-red-50";
      default:
        return "text-gray-700 bg-gray-50";
    }
  };

  return (
    <div className="space-y-6">
      {/* Page Header */}
      <div>
        <div className="flex items-center gap-2">
          <Brain className="h-7 w-7 text-indigo-600" />

          <h1 className="text-2xl font-bold text-gray-900">
            AI Task Estimation
          </h1>
        </div>

        <p className="mt-2 text-sm text-gray-500">
          Estimate development effort, understand task complexity,
          and identify the activities involved using AI.
        </p>
      </div>

      {/* Estimation Form */}
      <div className="rounded-xl border border-gray-200 bg-white p-6 shadow-sm">
        <div className="mb-5 flex items-center gap-2">
          <Sparkles className="h-5 w-5 text-indigo-600" />

          <h2 className="text-lg font-semibold text-gray-900">
            Describe Your Task
          </h2>
        </div>

        <form onSubmit={handleEstimate} className="space-y-5">
          {/* Task Title */}
          <div>
            <label
              htmlFor="task-title"
              className="mb-2 block text-sm font-medium text-gray-700"
            >
              Task Title
            </label>

            <input
              id="task-title"
              type="text"
              minLength={3}
              maxLength={200}
              required
              value={title}
              onChange={(event) => setTitle(event.target.value)}
              placeholder="e.g. Implement user authentication API"
              className="w-full rounded-lg border border-gray-300 px-4 py-3 text-sm text-gray-900 outline-none transition focus:border-indigo-500 focus:ring-2 focus:ring-indigo-100"
            />
          </div>

          {/* Description */}
          <div>
            <label
              htmlFor="task-description"
              className="mb-2 block text-sm font-medium text-gray-700"
            >
              Task Description
            </label>

            <textarea
              id="task-description"
              minLength={5}
              maxLength={3000}
              required
              rows={5}
              value={description}
              onChange={(event) =>
                setDescription(event.target.value)
              }
              placeholder="Describe the requirements, expected functionality, integrations, and technical details..."
              className="w-full resize-y rounded-lg border border-gray-300 px-4 py-3 text-sm text-gray-900 outline-none transition focus:border-indigo-500 focus:ring-2 focus:ring-indigo-100"
            />

            <p className="mt-1 text-right text-xs text-gray-400">
              {description.length}/3000 characters
            </p>
          </div>

          {/* Experience Level */}
          <div>
            <label
              htmlFor="experience-level"
              className="mb-2 block text-sm font-medium text-gray-700"
            >
              Developer Experience Level
            </label>

            <select
              id="experience-level"
              value={experienceLevel}
              onChange={(event) =>
                setExperienceLevel(
                  event.target.value as ExperienceLevel
                )
              }
              className="w-full rounded-lg border border-gray-300 bg-white px-4 py-3 text-sm text-gray-900 outline-none transition focus:border-indigo-500 focus:ring-2 focus:ring-indigo-100"
            >
              <option value="beginner">Beginner</option>
              <option value="intermediate">Intermediate</option>
              <option value="advanced">Advanced</option>
            </select>
          </div>

          {/* Error */}
          {error && (
            <div className="flex items-start gap-2 rounded-lg border border-red-200 bg-red-50 p-3 text-sm text-red-700">
              <AlertCircle className="mt-0.5 h-5 w-5 shrink-0" />
              <p>{error}</p>
            </div>
          )}

          {/* Submit */}
          <button
            type="submit"
            disabled={
              loading ||
              title.trim().length < 3 ||
              description.trim().length < 5
            }
            className="flex w-full items-center justify-center gap-2 rounded-lg bg-indigo-600 px-5 py-3 text-sm font-semibold text-white transition hover:bg-indigo-700 disabled:cursor-not-allowed disabled:opacity-50 sm:w-auto"
          >
            {loading ? (
              <>
                <Loader2 className="h-4 w-4 animate-spin" />
                Analyzing Task...
              </>
            ) : (
              <>
                <Sparkles className="h-4 w-4" />
                Estimate Task
              </>
            )}
          </button>
        </form>
      </div>

      {/* Estimation Results */}
      {result && (
        <div className="space-y-5">
          <div className="flex items-center gap-2">
            <CheckCircle2 className="h-6 w-6 text-green-600" />

            <h2 className="text-xl font-bold text-gray-900">
              Estimation Results
            </h2>
          </div>

          {/* Main Metrics */}
          <div className="grid grid-cols-1 gap-4 sm:grid-cols-2 lg:grid-cols-4">
            <div className="rounded-xl border border-gray-200 bg-white p-5 shadow-sm">
              <div className="flex items-center gap-2 text-gray-500">
                <Clock className="h-5 w-5" />
                <span className="text-sm">Estimated Effort</span>
              </div>

              <p className="mt-3 text-3xl font-bold text-gray-900">
                {result.estimated_hours}
              </p>

              <p className="mt-1 text-xs text-gray-500">
                Hours
              </p>
            </div>

            <div className="rounded-xl border border-gray-200 bg-white p-5 shadow-sm">
              <div className="flex items-center gap-2 text-gray-500">
                <Target className="h-5 w-5" />
                <span className="text-sm">Difficulty Score</span>
              </div>

              <p className="mt-3 text-3xl font-bold text-gray-900">
                {result.difficulty_score}/10
              </p>

              <p className="mt-1 text-xs text-gray-500">
                Complexity rating
              </p>
            </div>

            <div className="rounded-xl border border-gray-200 bg-white p-5 shadow-sm">
              <p className="text-sm text-gray-500">
                Task Complexity
              </p>

              <span
                className={`mt-4 inline-flex rounded-full px-3 py-1.5 text-sm font-semibold capitalize ${getComplexityColor(
                  result.complexity
                )}`}
              >
                {result.complexity.replace("_", " ")}
              </span>
            </div>

            <div className="rounded-xl border border-gray-200 bg-white p-5 shadow-sm">
              <p className="text-sm text-gray-500">
                Estimation Confidence
              </p>

              <span
                className={`mt-4 inline-flex rounded-full px-3 py-1.5 text-sm font-semibold capitalize ${getConfidenceColor(
                  result.estimation_confidence
                )}`}
              >
                {result.estimation_confidence}
              </span>
            </div>
          </div>

          {/* Reasoning */}
          <div className="rounded-xl border border-gray-200 bg-white p-6 shadow-sm">
            <div className="mb-3 flex items-center gap-2">
              <Brain className="h-5 w-5 text-indigo-600" />

              <h3 className="font-semibold text-gray-900">
                AI Reasoning
              </h3>
            </div>

            <p className="text-sm leading-7 text-gray-600">
              {result.reasoning}
            </p>
          </div>

          {/* Assumptions */}
          <div className="rounded-xl border border-gray-200 bg-white p-6 shadow-sm">
            <div className="mb-4 flex items-center gap-2">
              <Lightbulb className="h-5 w-5 text-yellow-600" />

              <h3 className="font-semibold text-gray-900">
                Assumptions
              </h3>
            </div>

            {result.assumptions.length > 0 ? (
              <ul className="space-y-3">
                {result.assumptions.map((assumption, index) => (
                  <li
                    key={index}
                    className="flex items-start gap-3 text-sm text-gray-600"
                  >
                    <span className="mt-0.5 flex h-5 w-5 shrink-0 items-center justify-center rounded-full bg-yellow-100 text-xs font-semibold text-yellow-700">
                      {index + 1}
                    </span>

                    <span>{assumption}</span>
                  </li>
                ))}
              </ul>
            ) : (
              <p className="text-sm text-gray-500">
                No assumptions provided.
              </p>
            )}
          </div>

          {/* Suggested Activities */}
          <div className="rounded-xl border border-gray-200 bg-white p-6 shadow-sm">
            <div className="mb-4 flex items-center gap-2">
              <CheckCircle2 className="h-5 w-5 text-green-600" />

              <h3 className="font-semibold text-gray-900">
                Suggested Development Activities
              </h3>
            </div>

            {result.suggested_activities.length > 0 ? (
              <ul className="space-y-3">
                {result.suggested_activities.map(
                  (activity, index) => (
                    <li
                      key={index}
                      className="flex items-start gap-3 text-sm text-gray-600"
                    >
                      <CheckCircle2 className="mt-0.5 h-4 w-4 shrink-0 text-green-600" />

                      <span>{activity}</span>
                    </li>
                  )
                )}
              </ul>
            ) : (
              <p className="text-sm text-gray-500">
                No activities provided.
              </p>
            )}
          </div>
        </div>
      )}
    </div>
  );
}
