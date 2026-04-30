import React from "react";
import { useEffect, useRef, useState } from "react";

import { createJob, getJob, type Job } from "./api";

export default function App() {
  const [task, setTask] = useState("");
  const [job, setJob] = useState<Job | null>(null);
  const [error, setError] = useState("");
  const [isSubmitting, setIsSubmitting] = useState(false);
  const pollTimerRef = useRef<number | null>(null);

  const stopPolling = () => {
    if (pollTimerRef.current !== null) {
      window.clearInterval(pollTimerRef.current);
      pollTimerRef.current = null;
    }
  };

  const startPolling = (jobId: string) => {
    stopPolling();
    pollTimerRef.current = window.setInterval(async () => {
      try {
        const latest = await getJob(jobId);
        setJob(latest);
        if (["done", "partial_done", "failed"].includes(latest.status)) {
          stopPolling();
        }
      } catch (pollError) {
        console.error(pollError);
        setError("状态查询失败，请稍后重试");
        stopPolling();
      }
    }, 1500);
  };

  const handleSubmit = async () => {
    const trimmedTask = task.trim();
    if (!trimmedTask) {
      return;
    }
    setError("");
    setIsSubmitting(true);
    stopPolling();
    try {
      const created = await createJob(trimmedTask);
      setJob({
        job_id: created.job_id,
        status: created.status,
        progress: 0,
        message: "处理中",
        artifact_paths: {},
        task: trimmedTask,
        language: "zh-CN",
      });
      startPolling(created.job_id);
    } catch (createError) {
      console.error(createError);
      setError("任务创建失败，请稍后重试");
    } finally {
      setIsSubmitting(false);
    }
  };

  useEffect(() => {
    return () => {
      stopPolling();
    };
  }, []);

  const canDownload = job?.status === "done" || job?.status === "partial_done";
  const canDownloadPdf = job?.status === "done" || Boolean(job?.artifact_paths?.report_pdf);

  return (
    <main>
      <h1>AI 研究助手</h1>
      <label htmlFor="task-input">任务输入</label>
      <textarea
        id="task-input"
        value={task}
        onChange={(event) => setTask(event.target.value)}
        placeholder="例如：调研AI客服在电商行业的应用现状"
        rows={4}
      />
      <div>
        <button type="button" onClick={handleSubmit} disabled={isSubmitting || !task.trim()}>
          生成报告
        </button>
      </div>
      {job ? (
        <p>
          {job.message || "处理中"}（{job.progress}%）
        </p>
      ) : null}
      {error ? <p>{error}</p> : null}
      {canDownload ? (
        <section>
          <h2>报告下载</h2>
          <a href={`/api/jobs/${job.job_id}/download?format=md`}>下载 Markdown</a>
          {canDownloadPdf ? <a href={`/api/jobs/${job.job_id}/download?format=pdf`}>下载 PDF</a> : null}
        </section>
      ) : null}
    </main>
  );
}
