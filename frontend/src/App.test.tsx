import React from "react";
import { render, screen, waitFor } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { afterEach, describe, expect, it, vi } from "vitest";

import App from "./App";
import { createJob, getJob } from "./api";

vi.mock("./api", () => ({
  createJob: vi.fn(),
  getJob: vi.fn(),
}));

const mockedCreateJob = vi.mocked(createJob);
const mockedGetJob = vi.mocked(getJob);

describe("App job flow", () => {
  afterEach(() => {
    vi.clearAllMocks();
  });

  it("submits task and shows processing state", async () => {
    mockedCreateJob.mockResolvedValue({
      job_id: "job_123",
      status: "queued",
    });
    mockedGetJob.mockResolvedValue({
      job_id: "job_123",
      status: "searching",
      progress: 30,
      message: "正在搜索网页",
      artifact_paths: {},
    });

    const user = userEvent.setup();
    render(<App />);

    await user.type(screen.getByLabelText("任务输入"), "调研AI客服");
    await user.click(screen.getByRole("button", { name: "生成报告" }));

    expect(mockedCreateJob).toHaveBeenCalledWith("调研AI客服");
    expect(screen.getByText(/处理中|正在/)).toBeInTheDocument();
  });

  it("shows download links when job is done", async () => {
    mockedCreateJob.mockResolvedValue({
      job_id: "job_done",
      status: "queued",
    });
    mockedGetJob.mockResolvedValue({
      job_id: "job_done",
      status: "done",
      progress: 100,
      message: "任务完成",
      artifact_paths: { report_md: "/tmp/report.md", report_pdf: "/tmp/report.pdf" },
    });

    const user = userEvent.setup();
    render(<App />);

    await user.type(screen.getByLabelText("任务输入"), "调研AI客服");
    await user.click(screen.getByRole("button", { name: "生成报告" }));

    await waitFor(() => {
      expect(screen.getByRole("link", { name: "下载 Markdown" })).toHaveAttribute(
        "href",
        "/api/jobs/job_done/download?format=md",
      );
      expect(screen.getByRole("link", { name: "下载 PDF" })).toHaveAttribute(
        "href",
        "/api/jobs/job_done/download?format=pdf",
      );
    }, { timeout: 2500 });
  });
});
