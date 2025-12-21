import axios from "axios";

const API_BASE = "http://127.0.0.1:8000";

export const api = axios.create({
  baseURL: API_BASE,
});

export const deleteResume = (id: string) =>
  api.delete(`/api/resumes/${id}`);
