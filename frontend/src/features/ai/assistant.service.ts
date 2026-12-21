import api from "@/src/lib/api";

export interface AIChatMessage {
  role: "user" | "assistant";
  content: string;
}

export interface AIToolCall {
  tool_name: string;
  status: "success" | "failed";
  result_summary: string;
}

export interface AIChatResponse {
  answer: string;
  tool_calls: AIToolCall[];
}

export interface AIChatRequest {
  message: string;
  conversation_history: AIChatMessage[];
}

export const chatWithAssistant = async (
  data: AIChatRequest
): Promise<AIChatResponse> => {
  const response = await api.post<AIChatResponse>(
    "/ai/agent/chat",
    data
  );

  return response.data;
};
