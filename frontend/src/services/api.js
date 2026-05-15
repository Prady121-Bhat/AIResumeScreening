/**
 * Centralized API client.
 * All backend calls go through this module.
 */
import axios from "axios";

const BASE_URL = import.meta.env.VITE_API_URL || "http://127.0.0.1:5000";

const api = axios.create({
  baseURL: BASE_URL,
  timeout: 60000, // 60s — ML inference can be slow
});

// Attach JWT token to every request if present
api.interceptors.request.use((config) => {
  const token = localStorage.getItem("ats_token");
  if (token) {
    config.headers.Authorization = `Bearer ${token}`;
  }
  return config;
});

// ── Resume Analysis ──────────────────────────────────────────────────────────
export const analyzeResume = (file, jobDescription = "") => {
  const formData = new FormData();
  formData.append("resume", file);
  if (jobDescription) formData.append("job_description", jobDescription);
  return api.post("/api/analyze", formData);
};

// ── PDF Report ───────────────────────────────────────────────────────────────
export const downloadReport = async (analysisData) => {
  const response = await api.post("/api/report", analysisData, {
    responseType: "blob",
  });
  const url = window.URL.createObjectURL(new Blob([response.data]));
  const link = document.createElement("a");
  link.href = url;
  const name = analysisData.name?.replace(/\s+/g, "_") || "candidate";
  link.setAttribute("download", `ATS_Report_${name}.pdf`);
  document.body.appendChild(link);
  link.click();
  link.remove();
  window.URL.revokeObjectURL(url);
};

// ── Auth ─────────────────────────────────────────────────────────────────────
export const register = (data) => api.post("/api/auth/register", data);
export const login = (data) => api.post("/api/auth/login", data);
export const getProfile = () => api.get("/api/auth/profile");

// ── History ──────────────────────────────────────────────────────────────────
export const getHistory = (page = 1, search = "") =>
  api.get("/api/history/", { params: { page, search } });

export const deleteRecord = (id) => api.delete(`/api/history/${id}`);

export default api;
