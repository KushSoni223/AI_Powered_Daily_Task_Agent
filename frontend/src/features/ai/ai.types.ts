
export type RecommendationPriority =
  | "urgent"
  | "high"
  | "medium"
  | "low";

export interface TaskRecommendationRequest {
  available_hours: number;
  planning_date: string;
  include_in_progress: boolean;
}

export interface TaskRecommendation {
  task_id: number;
  title: string;
  recommended_priority: RecommendationPriority;
  urgency_score: number;
  recommended_hours: number;
  recommendation_rank: number;
  reasoning: string;
  suggested_action: string;
}

export interface TaskRecommendationResponse {
  planning_date: string;
  available_hours: number;
  total_recommendations: number;
  summary: string;
  recommendations: TaskRecommendation[];
}

export type TaskPredictionStatus = "on_track" | "at_risk" | "likely_delayed" | "overdue" | "completed"

export interface TaskPredictionRequest {
    task_id: number;
    available_hours_per_day: number;
    prediction_date: string;
}

export interface TaskPredictionResponse {
  task_id: number;
  task_title: string;
  predicted_completion_date: string | null;
  deadline: string | null;
  remaining_estimated_hours: number;
  required_hours_per_day: number | null;
  completion_probability: number;
  prediction_status: TaskPredictionStatus;
  reasoning: string;
  recommendations: string[];
}

// ==============================
// Task Estimation
// ==============================

export type ExperienceLevel =
  | "beginner"
  | "intermediate"
  | "advanced";

export type TaskComplexity =
  | "low"
  | "medium"
  | "high"
  | "very_high";

export type EstimationConfidence =
  | "low"
  | "medium"
  | "high";

export interface TaskEstimationRequest {
  title: string;
  description: string;
  experience_level: ExperienceLevel;
}

export interface TaskEstimationResponse {
  estimated_hours: number;
  complexity: TaskComplexity;
  difficulty_score: number;
  reasoning: string;
  assumptions: string[];
  suggested_activities: string[];
  estimation_confidence: EstimationConfidence;
}


// ==============================
// AI Task Breakdown
// ==============================

export type SubtaskPriority =
  | "urgent"
  | "high"
  | "medium"
  | "low";

export interface AISubtaskRecommendation {
  title: string;
  description: string;
  priority: SubtaskPriority;
  estimated_hours: number;
}

export interface AITaskBreakdownResponse {
  parent_task_id: number;
  parent_task_title: string;
  summary: string;
  total_estimated_hours: number;
  subtasks: AISubtaskRecommendation[];
}

export interface AISubtaskSaveRequest {
  subtasks: AISubtaskRecommendation[];
}

export interface AISavedSubtasksResponse {
  parent_task_id: number;
  parent_task_title: string;
  total_subtasks: number;
  subtasks: import("@/src/types").Task[];
}


export type AITaskPriority = "urgent" | "high" | "medium" | "low";

export interface AITaskPrioritizationItem {
  task_id: number;
  title: string;
  recommended_priority: AITaskPriority;
  urgency_score: number;
  suggested_order: number;
  reasoning: string;
}

export interface AITaskPrioritizationResponse {
  total_tasks: number;
  summary: string;
  recommendations: AITaskPrioritizationItem[];
}

export interface DailyPlanRequest {
  planning_date: string;
  available_hours: number;
  work_start_time: string;
}

export interface DailyPlanTask {
  task_id: number;
  title: string;
  start_time: string;
  end_time: string;
  allocated_hours: number;
  reason: string;
}

export interface DailyPlanResponse {
  planning_date: string;
  available_hours: number;
  planned_hours: number;
  summary: string;
  tasks: DailyPlanTask[];
}

export interface StandupRequest {
  standup_date: string;
  include_overdue: boolean;
}

export interface StandupTask {
  task_id: number;
  title: string;
  priority: string;
  status: string;
  due_date: string | null;
}

export interface StandupResponse {
  standup_date: string;
  completed_yesterday: StandupTask[];
  todays_focus: StandupTask[];
  blocked_tasks: StandupTask[];
  overdue_tasks: StandupTask[];
  total_completed: number;
  total_focus_tasks: number;
  total_blocked: number;
  total_overdue: number;
  standup_summary: string;
  recommendations: string[];
}

export interface TaskRiskRequest {
  analysis_date: string;
  include_completed: boolean;
}

export interface TaskRiskItem {
  task_id: number;
  task_title: string;
  risk_level: "low" | "medium" | "high" | "critical";
  risk_score: number;
  risk_factors: string[];
  reasoning: string;
  recommended_actions: string[];
}

export interface TaskRiskResponse {
  analysis_date: string;
  total_tasks_analyzed: number;
  low_risk_count: number;
  medium_risk_count: number;
  high_risk_count: number;
  critical_risk_count: number;
  overall_risk_summary: string;
  risky_tasks: TaskRiskItem[];
}

