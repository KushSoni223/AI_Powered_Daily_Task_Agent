
import api from "@/src/lib/api";
import type { TaskPredictionRequest, TaskPredictionResponse } from "./ai.types";
import type { TaskEstimationRequest, TaskEstimationResponse } from "./ai.types";
import {
  AITaskBreakdownResponse,
  AISubtaskSaveRequest,
  AISavedSubtasksResponse,
} from "./ai.types";

import type {
  TaskRecommendationRequest,
  TaskRecommendationResponse,
} from "./ai.types";
import type {
  AITaskPrioritizationResponse,
  DailyPlanRequest,
  DailyPlanResponse,
  StandupRequest,
  StandupResponse,
  TaskRiskRequest,
  TaskRiskResponse,
} from "./ai.types";

export const getPrioritizedTasks = async (): Promise<AITaskPrioritizationResponse> => {
  const response = await api.get<AITaskPrioritizationResponse>(
    "/ai/tasks/prioritize"
  );
  return response.data;
};

export const generateDailyPlan = async (
  data: DailyPlanRequest
): Promise<DailyPlanResponse> => {
  const response = await api.post<DailyPlanResponse>(
    "/ai/planning/daily",
    data
  );
  return response.data;
};

export const generateStandup = async (
  data: StandupRequest
): Promise<StandupResponse> => {
  const response = await api.post<StandupResponse>(
    "/ai/standup/generate",
    data
  );
  return response.data;
};

export const analyzeTaskRisks = async (
  data: TaskRiskRequest
): Promise<TaskRiskResponse> => {
  const response = await api.post<TaskRiskResponse>(
    "/ai/tasks/risk-analysis",
    data
  );
  return response.data;
};

export const getTaskRecommendations = async (
  data: TaskRecommendationRequest
): Promise<TaskRecommendationResponse> => {
  const response = await api.post(
    "/ai/tasks/recommendations",
    data
  );

  return response.data;
};

export const predictTaskCompletion = async (data: TaskPredictionRequest):Promise<TaskPredictionResponse> => {
    const response = await api.post<TaskPredictionResponse>(
        "/ai/tasks/predict",
        data
    )

    return response.data
}
export const estimateTaskCompletion = async (data: TaskEstimationRequest):Promise<TaskEstimationResponse> => {
    const response = await api.post<TaskEstimationResponse>(
        "/ai/tasks/estimate",
        data
    )

    return response.data
}

export const generateTaskBreakdown = async (
  taskId: number
): Promise<AITaskBreakdownResponse> => {
  const response = await api.post<AITaskBreakdownResponse>(
    `/ai/tasks/${taskId}/breakdown`
  );

  return response.data;
};

export const saveApprovedSubtasks = async (
  taskId: number,
  data: AISubtaskSaveRequest
): Promise<AISavedSubtasksResponse> => {
  const response = await api.post<AISavedSubtasksResponse>(
    `/ai/tasks/${taskId}/subtasks`,
    data
  );

  return response.data;
};

export const getAISubtasks = async (
  taskId: number
): Promise<import("@/src/types").Task[]> => {
  const response = await api.get<import("@/src/types").Task[]>(
    `/ai/tasks/${taskId}/subtasks`
  );

  return response.data;
};
