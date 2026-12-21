import api from "@/src/lib/api";

export interface ProjectDocument {
  document_id: string;
  filename: string;
  total_chunks: number;
  project_id: number;
}

export interface ProjectDocumentListResponse {
  total_documents: number;
  documents: ProjectDocument[];
}

export interface ProjectConversation {
  id: number;
  project_id: number;
  title: string;
  created_at: string;
}

export interface ProjectConversationMessage {
  id: number;
  conversation_id: number;
  role: string;
  content: string;
  created_at: string;
}

export interface ProjectConversationHistory {
  conversation_id: number;
  project_id: number;
  total_messages: number;
  messages: ProjectConversationMessage[];
}

export interface ProjectAssistantSource {
  source_id: string;
  document_id: string;
  filename: string;
  chunk_id: number;
  content: string;
  distance: number;
}

export interface ProjectAssistantResponse {
  question: string;
  answer: string;
  sources: ProjectAssistantSource[];
  total_sources: number;
}

export const uploadProjectDocument = async (
  projectId: number,
  file: File
) => {
  const form = new FormData();
  form.append("project_id", String(projectId));
  form.append("file", file);

  const response = await api.post("/ai/project-assistant/upload", form, {
    headers: { "Content-Type": "multipart/form-data" },
  });
  return response.data;
};

export const getProjectDocuments = async (
  projectId: number
): Promise<ProjectDocumentListResponse> => {
  const response = await api.get<ProjectDocumentListResponse>(
    "/ai/project-assistant/documents",
    { params: { project_id: projectId } }
  );
  return response.data;
};

export const deleteProjectDocument = async (
  projectId: number,
  documentId: string
) => {
  const response = await api.delete(
    `/ai/project-assistant/documents/${documentId}`,
    { params: { project_id: projectId } }
  );
  return response.data;
};

export const askProjectAssistant = async (
  projectId: number,
  conversationId: number,
  question: string
): Promise<ProjectAssistantResponse> => {
  const response = await api.post<ProjectAssistantResponse>(
    "/ai/project-assistant/ask",
    {
      project_id: projectId,
      conversation_id: conversationId,
      question,
      top_k: 5,
    }
  );
  return response.data;
};

export const createProjectConversation = async (
  projectId: number,
  title = "Project Assistant"
): Promise<ProjectConversation> => {
  const response = await api.post<ProjectConversation>(
    "/ai/project-conversations/",
    { project_id: projectId, title }
  );
  return response.data;
};

export const getProjectConversations = async (
  projectId: number
): Promise<ProjectConversation[]> => {
  const response = await api.get<ProjectConversation[]>(
    `/ai/project-conversations/project/${projectId}`
  );
  return response.data;
};

export const getConversationHistory = async (
  projectId: number,
  conversationId: number
): Promise<ProjectConversationHistory> => {
  const response = await api.get<ProjectConversationHistory>(
    `/ai/project-conversations/${conversationId}/project/${projectId}/history`
  );
  return response.data;
};

export const deleteProjectConversation = async (
  projectId: number,
  conversationId: number
) => {
  const response = await api.delete(
    `/ai/project-conversations/${conversationId}/project/${projectId}`
  );
  return response.data;
};
