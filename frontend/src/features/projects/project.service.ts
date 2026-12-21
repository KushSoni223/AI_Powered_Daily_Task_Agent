
import api from "@/src/lib/api";

import {
  Project,
  ProjectCreateRequest,
  ProjectUpdateRequest,
} from "@/src/types";

// Get all projects belonging to the logged-in user
export const getProjects = async (): Promise<Project[]> => {
  const response = await api.get<Project[]>("/projects/mine");

  return response.data;
};

// Get a single project
export const getProjectById = async (
  projectId: number
): Promise<Project> => {
  const response = await api.get<Project>(
    `/projects/${projectId}`
  );

  return response.data;
};

// Create a new project
export const createProject = async (
  data: ProjectCreateRequest
): Promise<Project> => {
  const response = await api.post<Project>(
    "/projects/",
    data
  );

  return response.data;
};

// Update an existing project
export const updateProject = async (
  projectId: number,
  data: ProjectUpdateRequest
): Promise<Project> => {
  const response = await api.put<Project>(
    `/projects/${projectId}`,
    data
  );

  return response.data;
};

// Delete a project
export const deleteProject = async (
  projectId: number
): Promise<void> => {
  await api.delete(`/projects/${projectId}`);
};
