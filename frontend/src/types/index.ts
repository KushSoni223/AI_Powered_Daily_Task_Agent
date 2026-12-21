export interface User{
    id: number;
    name: string;
    email: string
}

export interface LoginRequest {
  email: string;
  password: string;
}

export interface RegisterRequest {
  name: string;
  email: string;
  password: string;
}

export interface TokenResponse {
  access_token: string;
  token_type: string;
}

export interface RegisterResponse {
  message: string;
  user: User;
}

export type ProjectStatus =
  | "active"
  | "completed"
  | "archived";

export interface Project {
  id: number;
  user_id: number;
  title: string;
  description: string | null;
  status: ProjectStatus;
  start_date: string | null;
  due_date: string | null;
  created_at: string;
}

export interface ProjectCreateRequest {
  title: string;
  description?: string | null;
  status?: ProjectStatus;
  start_date?: string | null;
  due_date?: string | null;
}

export interface ProjectUpdateRequest {
  title?: string;
  description?: string | null;
  status?: ProjectStatus;
  start_date?: string | null;
  due_date?: string | null;
}


export type TaskStatus =
  | "pending"
  | "in_progress"
  | "completed"
  | "blocked";

export type TaskPriority =
  | "low"
  | "medium"
  | "high"
  | "urgent";

export interface Task {
  id: number;
  project_id: number;
  title: string;
  description: string | null;
  status: TaskStatus;
  priority: TaskPriority;
  estimated_hours: number | null;
  actual_hours: number;
  due_date: string | null;
  completed_at: string | null;
  created_at: string;
  parent_task_id: number | null;
}

export interface TaskCreateRequest {
  project_id: number;
  title: string;
  description?: string | null;
  status?: TaskStatus;
  priority?: TaskPriority;
  estimated_hours?: number | null;
  due_date?: string | null;
}

export interface TaskUpdateRequest {
  title?: string | null;
  description?: string | null;
  status?: TaskStatus | null;
  priority?: TaskPriority | null;
  estimated_hours?: number | null;
  due_date?: string | null;
}

export interface TaskAnalytics {
  total_tasks: number;
  completed_tasks: number;
  pending_tasks: number;
  in_progress_tasks: number;
  blocked_tasks: number;
  overdue_tasks: number;
  completion_rate: number;
  total_estimated_hours: number;
  total_actual_hours: number;
}


export interface TaskTimeLogRequest {
  hours: number;
  description?: string | null;
  work_date?: string | null;
}

export interface TaskTimeEntry {
  id: number;
  task_id: number;
  hours: number;
  description: string | null;
  work_date: string;
  created_at: string;
}

export interface TaskTimeAnalysis {
  task_id: number;
  title: string;
  estimated_hours: number | null;
  actual_hours: number;
  remaining_hours: number | null;
  overrun_hours: number | null;
  time_usage_percentage: number | null;
  is_over_estimate: boolean;
}
