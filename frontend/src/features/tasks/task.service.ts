
import api from "@/src/lib/api";

import {
  Task,
  TaskCreateRequest,
  TaskUpdateRequest,
  TaskAnalytics,
  TaskTimeLogRequest,
  TaskTimeEntry,
  TaskTimeAnalysis,
} from "@/src/types";

// Get all tasks
export const getTasks = async (): Promise<Task[]> => {
  const response = await api.get<Task[]>("/tasks/");
  return response.data;
};

// Get tasks for a specific project
export const getProjectTasks = async (
  projectId: number
): Promise<Task[]> => {
  const response = await api.get<Task[]>(
    `/tasks/project/${projectId}`
  );
  return response.data;
};

// Get one task
export const getTaskById = async (
  taskId: number
): Promise<Task> => {
  const response = await api.get<Task>(`/tasks/${taskId}`);
  return response.data;
};

// Create task
export const createTask = async (
  data: TaskCreateRequest
): Promise<Task> => {
  const response = await api.post<Task>("/tasks/", data);
  return response.data;
};

// Update task
export const updateTask = async (
  taskId: number,
  data: TaskUpdateRequest
): Promise<Task> => {
  const response = await api.put<Task>(
    `/tasks/${taskId}`,
    data
  );
  return response.data;
};

// Delete task
export const deleteTask = async (
  taskId: number
): Promise<void> => {
  await api.delete(`/tasks/${taskId}`);
};

// Get overdue tasks
export const getOverdueTasks = async (): Promise<Task[]> => {
  const response = await api.get<Task[]>("/tasks/overdue");
  return response.data;
};

// Get tasks due today
export const getDueTodayTasks = async (): Promise<Task[]> => {
  const response = await api.get<Task[]>("/tasks/due-today");
  return response.data;
};

// Get upcoming tasks
export const getUpcomingTasks = async (): Promise<Task[]> => {
  const response = await api.get<Task[]>("/tasks/upcoming");
  return response.data;
};

// Get smart ordered tasks
export const getSmartOrderedTasks = async (): Promise<Task[]> => {
  const response = await api.get<Task[]>("/tasks/smart-order");
  return response.data;
};

// Get task analytics
export const getTaskAnalytics = async (): Promise<TaskAnalytics> => {
  const response = await api.get<TaskAnalytics>(
    "/tasks/analytics/summary"
  );
  return response.data;
};


// Log time against a task
export const logTaskTime = async (
  taskId: number,
  data: TaskTimeLogRequest
): Promise<TaskTimeEntry> => {
  const response = await api.post<TaskTimeEntry>(
    `/tasks/${taskId}/time-logs`,
    data
  );

  return response.data;
};

// Get time-entry history for a task
export const getTaskTimeEntries = async (
  taskId: number
): Promise<TaskTimeEntry[]> => {
  const response = await api.get<TaskTimeEntry[]>(
    `/tasks/${taskId}/time-logs`
  );

  return response.data;
};

// Analyze task time
export const analyzeTaskTime = async (
  taskId: number
): Promise<TaskTimeAnalysis> => {
  const response = await api.get<TaskTimeAnalysis>(
    `/tasks/${taskId}/time-analysis`
  );

  return response.data;
};

// Delete a time entry
export const deleteTaskTimeEntry = async (
  taskId: number,
  entryId: number
): Promise<void> => {
  await api.delete(
    `/tasks/${taskId}/time-logs/${entryId}`
  );
};
