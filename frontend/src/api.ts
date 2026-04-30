export type JobStatus =
  | "queued"
  | "searching"
  | "fetching"
  | "summarizing"
  | "extracting"
  | "exporting"
  | "done"
  | "partial_done"
  | "failed";

export type CreateJobResponse = {
  job_id: string;
  status: JobStatus;
};

export type Job = {
  job_id: string;
  task: string;
  language: string;
  status: JobStatus;
  progress: number;
  message: string;
  artifact_paths: Record<string, string>;
};

const API_BASE_URL = import.meta.env.VITE_API_BASE_URL ?? "";

async function requestJson<T>(path: string, init?: RequestInit): Promise<T> {
  const response = await fetch(`${API_BASE_URL}${path}`, init);
  if (!response.ok) {
    throw new Error(`API request failed (${response.status})`);
  }
  return (await response.json()) as T;
}

export async function createJob(task: string): Promise<CreateJobResponse> {
  return requestJson<CreateJobResponse>("/api/jobs", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ task, language: "zh-CN" }),
  });
}

export async function getJob(jobId: string): Promise<Job> {
  return requestJson<Job>(`/api/jobs/${jobId}`);
}
