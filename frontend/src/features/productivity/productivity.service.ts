import api from "@/src/lib/api";

export interface ProductivityInsightsRequest {
  start_date: string;
  end_date: string;
}

export interface ProductivityMetric {
  metric_name: string;
  metric_value: number;
  description: string;
}

export interface ProductivityRecommendation {
  title: string;
  description: string;
  expected_benefit: string;
  action: string;
}

export interface ProductivityInsightsResponse {
  start_date: string;
  end_date: string;
  total_tasks: number;
  completed_tasks: number;
  pending_tasks: number;
  total_hours_logged: number;
  average_hours_per_task: number;
  completion_rate: number;
  summary: string;
  metrics: ProductivityMetric[];
  recommendations: ProductivityRecommendation[];
}

export const getProductivityInsights = async (
  data: ProductivityInsightsRequest
): Promise<ProductivityInsightsResponse> => {
  const response = await api.post<ProductivityInsightsResponse>(
    "/productivity/insights",
    data
  );

  return response.data;
};
