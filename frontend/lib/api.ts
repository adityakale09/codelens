"use client";

import axios, { AxiosError, InternalAxiosRequestConfig } from "axios";

const API_URL = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000";

export const api = axios.create({
  baseURL: `${API_URL}/api/v1`,
  headers: {
    "Content-Type": "application/json",
  },
});

// Request interceptor: attach JWT token
api.interceptors.request.use(
  (config: InternalAxiosRequestConfig) => {
    const token = localStorage.getItem("codelens_token");
    if (token && config.headers) {
      config.headers.Authorization = `Bearer ${token}`;
    }
    return config;
  },
  (error) => Promise.reject(error)
);

// Response interceptor: handle 401
api.interceptors.response.use(
  (response) => response,
  (error: AxiosError) => {
    if (error.response?.status === 401) {
      localStorage.removeItem("codelens_token");
      localStorage.removeItem("codelens_user");
      window.location.href = "/login";
    }
    return Promise.reject(error);
  }
);

// Auth API
export const authApi = {
  register: (email: string, password: string, full_name?: string) =>
    api.post("/auth/register", { email, password, full_name }),

  login: (email: string, password: string) =>
    api.post("/auth/login", { email, password }),

  me: () => api.get("/auth/me"),
};

// Repository API
export const repoApi = {
  list: () => api.get("/repositories"),
  get: (id: string) => api.get(`/repositories/${id}`),
  createFromGithub: (data: { source_url: string; name?: string; description?: string }) =>
    api.post("/repositories/github", data),
  uploadZip: (formData: FormData) =>
    api.post("/repositories/upload", formData, {
      headers: { "Content-Type": "multipart/form-data" },
    }),
  delete: (id: string) => api.delete(`/repositories/${id}`),
};

// Learning API
export const learningApi = {
  generateRoadmap: (repoId: string, userLevel: string = "intermediate") =>
    api.post(`/learning/roadmap/${repoId}`, null, { params: { user_level: userLevel } }),
  listLessons: (repoId: string) => api.get(`/learning/lessons/${repoId}`),
  getLesson: (id: string) => api.get(`/learning/lessons/detail/${id}`),
  getQuiz: (lessonId: string) => api.get(`/learning/quiz/${lessonId}`),
  submitQuiz: (quizId: string, answers: Record<string, string>) =>
    api.post(`/learning/quiz/${quizId}/submit`, { answers }),
  getChallenge: (id: string) => api.get(`/learning/challenge/${id}`),
  submitChallenge: (id: string, code: string) =>
    api.post(`/learning/challenge/${id}/submit`, { code }),
  getHint: (challengeId: string, code: string, level: number) =>
    api.post("/learning/hint", { challenge_id: challengeId, student_code: code, hint_level: level }),
  getProgress: (repoId: string) => api.get(`/learning/progress/${repoId}`),
};
