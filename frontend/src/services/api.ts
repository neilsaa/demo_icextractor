import axios from "axios";
import type { Job, JobListItem } from "@/types";

const api = axios.create({
  baseURL: "http://localhost:8000/api",
});

export async function uploadPdf(file: File): Promise<{ job_id: string }> {
  const form = new FormData();
  form.append("file", file);
  const { data } = await api.post("/upload", form);
  return data;
}

export async function listJobs(): Promise<JobListItem[]> {
  const { data } = await api.get("/jobs");
  return data;
}

export async function getJob(id: string): Promise<Job> {
  const { data } = await api.get(`/jobs/${id}`);
  return data;
}

export function getDownloadUrl(id: string): string {
  return `http://localhost:8000/api/jobs/${id}/download`;
}
