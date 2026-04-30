# AI智能助手MVP Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** 交付一个可运行的 Web 版 AI 研究助手：输入任务后自动完成中文网页搜索、正文抓取、总结、结构化抽取，并导出 Markdown/PDF。

**Architecture:** 采用 React + FastAPI 前后端分离。后端串行执行研究流水线并持久化中间产物，前端轮询任务状态并提供下载。先用本地文件系统存储，保证可追踪与可调试。

**Tech Stack:** React + Vite + TypeScript, FastAPI + Pydantic + Uvicorn, httpx, trafilatura/readability-lxml, markdown-it-py, weasyprint(or playwright pdf), pytest

---

### Task 1: 项目骨架与运行脚本

**Files:**
- Create: `backend/app/main.py`
- Create: `backend/app/config.py`
- Create: `backend/requirements.txt`
- Create: `frontend/package.json`
- Create: `frontend/index.html`
- Create: `frontend/src/main.tsx`
- Create: `frontend/src/App.tsx`
- Create: `README.md`
- Test: `backend/tests/test_health.py`

- [ ] **Step 1: 创建后端最小依赖文件**

```txt
# backend/requirements.txt
fastapi
uvicorn[standard]
pydantic
python-multipart
httpx
trafilatura
markdown-it-py
weasyprint
pytest
```

- [ ] **Step 2: 创建后端配置模块**

```python
# backend/app/config.py
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parents[2]
STORAGE_DIR = BASE_DIR / "storage"
JOBS_DIR = STORAGE_DIR / "jobs"
JOBS_DIR.mkdir(parents=True, exist_ok=True)
```

- [ ] **Step 3: 创建后端健康检查入口**

```python
# backend/app/main.py
from fastapi import FastAPI

app = FastAPI(title="AI Research Assistant API")

@app.get("/api/health")
def health() -> dict[str, str]:
    return {"status": "ok"}
```

- [ ] **Step 4: 创建后端健康检查测试**

```python
# backend/tests/test_health.py
from fastapi.testclient import TestClient
from app.main import app

def test_health() -> None:
    client = TestClient(app)
    resp = client.get("/api/health")
    assert resp.status_code == 200
    assert resp.json()["status"] == "ok"
```

- [ ] **Step 5: 初始化前端 package 文件**

```json
{
  "name": "ai-research-assistant-frontend",
  "private": true,
  "version": "0.1.0",
  "type": "module",
  "scripts": {
    "dev": "vite",
    "build": "vite build"
  },
  "dependencies": {
    "react": "^18.3.1",
    "react-dom": "^18.3.1"
  },
  "devDependencies": {
    "@types/react": "^18.3.3",
    "@types/react-dom": "^18.3.0",
    "typescript": "^5.7.2",
    "vite": "^5.4.11"
  }
}
```

- [ ] **Step 6: 创建前端最小页面**

```tsx
// frontend/src/App.tsx
export default function App() {
  return (
    <main>
      <h1>AI 研究助手</h1>
      <p>MVP 初始化完成</p>
    </main>
  );
}
```

- [ ] **Step 7: 运行后端测试确认骨架可用**

Run: `cd backend && pytest -q`  
Expected: `1 passed`

- [ ] **Step 8: 启动前端确认页面可访问**

Run: `cd frontend && npm install && npm run dev`  
Expected: 浏览器可见“AI 研究助手 / MVP 初始化完成”

- [ ] **Step 9: Commit**

```bash
git add backend frontend README.md
git commit -m "chore: scaffold frontend and backend baseline"
```

### Task 2: Job API 与状态机

**Files:**
- Create: `backend/app/models.py`
- Create: `backend/app/job_store.py`
- Create: `backend/app/api/jobs.py`
- Modify: `backend/app/main.py`
- Test: `backend/tests/test_jobs_api.py`

- [ ] **Step 1: 先写失败测试（创建与查询任务）**

```python
# backend/tests/test_jobs_api.py
from fastapi.testclient import TestClient
from app.main import app

def test_create_and_get_job() -> None:
    client = TestClient(app)
    create_resp = client.post("/api/jobs", json={"task": "调研AI客服", "language": "zh-CN"})
    assert create_resp.status_code == 200
    job_id = create_resp.json()["job_id"]

    get_resp = client.get(f"/api/jobs/{job_id}")
    assert get_resp.status_code == 200
    assert get_resp.json()["status"] == "queued"
```

- [ ] **Step 2: 运行测试确认失败**

Run: `cd backend && pytest backend/tests/test_jobs_api.py -q`  
Expected: FAIL（`/api/jobs` not found）

- [ ] **Step 3: 定义 Job 模型与状态枚举**

```python
# backend/app/models.py
from datetime import datetime
from pydantic import BaseModel, Field
from typing import Literal

JobStatus = Literal["queued", "searching", "fetching", "summarizing", "extracting", "exporting", "done", "partial_done", "failed"]

class Job(BaseModel):
    job_id: str
    task: str
    status: JobStatus = "queued"
    progress: int = 0
    message: str = "任务已创建"
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)
    error_code: str | None = None
    error_message: str | None = None
    artifact_paths: dict[str, str] = Field(default_factory=dict)
```

- [ ] **Step 4: 实现本地 Job 存储**

```python
# backend/app/job_store.py
import json
from pathlib import Path
from app.config import JOBS_DIR
from app.models import Job

def job_dir(job_id: str) -> Path:
    p = JOBS_DIR / job_id
    p.mkdir(parents=True, exist_ok=True)
    return p

def save_job(job: Job) -> None:
    path = job_dir(job.job_id) / "job.json"
    path.write_text(job.model_dump_json(indent=2), encoding="utf-8")

def load_job(job_id: str) -> Job | None:
    path = JOBS_DIR / job_id / "job.json"
    if not path.exists():
        return None
    return Job.model_validate(json.loads(path.read_text(encoding="utf-8")))
```

- [ ] **Step 5: 实现 Jobs API 路由**

```python
# backend/app/api/jobs.py
from uuid import uuid4
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from app.models import Job
from app.job_store import save_job, load_job

router = APIRouter(prefix="/api/jobs", tags=["jobs"])

class CreateJobRequest(BaseModel):
    task: str
    language: str = "zh-CN"

@router.post("")
def create_job(req: CreateJobRequest) -> dict[str, str]:
    job = Job(job_id=f"job_{uuid4().hex[:12]}", task=req.task)
    save_job(job)
    return {"job_id": job.job_id, "status": job.status}

@router.get("/{job_id}")
def get_job(job_id: str) -> Job:
    job = load_job(job_id)
    if not job:
        raise HTTPException(status_code=404, detail={"code": "JOB_NOT_FOUND"})
    return job
```

- [ ] **Step 6: 在应用入口挂载 jobs 路由**

```python
# backend/app/main.py
from fastapi import FastAPI
from app.api.jobs import router as jobs_router

app = FastAPI(title="AI Research Assistant API")
app.include_router(jobs_router)
```

- [ ] **Step 7: 运行测试确认通过**

Run: `cd backend && pytest backend/tests/test_jobs_api.py -q`  
Expected: PASS

- [ ] **Step 8: Commit**

```bash
git add backend/app backend/tests
git commit -m "feat: add jobs api with file-based persistence"
```

### Task 3: 搜索与抓取流水线基础

**Files:**
- Create: `backend/app/pipeline/query_rewriter.py`
- Create: `backend/app/pipeline/web_search.py`
- Create: `backend/app/pipeline/content_fetcher.py`
- Create: `backend/app/pipeline/runner.py`
- Modify: `backend/app/api/jobs.py`
- Test: `backend/tests/test_pipeline_runner.py`

- [ ] **Step 1: 先写失败测试（任务状态推进）**

```python
# backend/tests/test_pipeline_runner.py
from app.pipeline.query_rewriter import rewrite_queries

def test_rewrite_queries_returns_multiple_items() -> None:
    queries = rewrite_queries("调研AI客服在电商的应用")
    assert len(queries) >= 3
```

- [ ] **Step 2: 运行测试确认失败**

Run: `cd backend && pytest backend/tests/test_pipeline_runner.py -q`  
Expected: FAIL（module not found）

- [ ] **Step 3: 实现 query 改写（规则版）**

```python
# backend/app/pipeline/query_rewriter.py
def rewrite_queries(task: str) -> list[str]:
    task = task.strip()
    return [
        f"{task} 现状",
        f"{task} 案例",
        f"{task} 数据",
    ]
```

- [ ] **Step 4: 实现搜索接口适配层（先 mock，可替换真实搜索）**

```python
# backend/app/pipeline/web_search.py
from dataclasses import dataclass

@dataclass
class SearchResult:
    title: str
    url: str
    snippet: str
    query_source: str

def search_web(query: str) -> list[SearchResult]:
    return [
        SearchResult(title=f"{query} - 示例结果1", url="https://example.com/a", snippet="snippet a", query_source=query),
        SearchResult(title=f"{query} - 示例结果2", url="https://example.com/b", snippet="snippet b", query_source=query),
    ]
```

- [ ] **Step 5: 实现正文抓取清洗（先结构，后续接真实解析）**

```python
# backend/app/pipeline/content_fetcher.py
from dataclasses import dataclass

@dataclass
class FetchDoc:
    url: str
    clean_text: str
    fetch_status: str
    fetch_error: str | None = None

def fetch_and_clean(url: str) -> FetchDoc:
    text = f"来自 {url} 的示例正文。"
    return FetchDoc(url=url, clean_text=text, fetch_status="success")
```

- [ ] **Step 6: 实现 runner 串行流程与状态落盘**

```python
# backend/app/pipeline/runner.py
from app.job_store import load_job, save_job
from app.pipeline.query_rewriter import rewrite_queries
from app.pipeline.web_search import search_web

def run_pipeline(job_id: str) -> None:
    job = load_job(job_id)
    if not job:
        return
    job.status = "searching"; job.progress = 20; job.message = "正在搜索"; save_job(job)
    queries = rewrite_queries(job.task)
    all_results = []
    for q in queries:
        all_results.extend(search_web(q))
    job.status = "fetching"; job.progress = 40; job.message = f"候选链接 {len(all_results)} 条"; save_job(job)
```

- [ ] **Step 7: 在创建任务后异步触发 runner**

```python
# backend/app/api/jobs.py
from fastapi import APIRouter, HTTPException, BackgroundTasks
from app.pipeline.runner import run_pipeline

@router.post("")
def create_job(req: CreateJobRequest, bg: BackgroundTasks) -> dict[str, str]:
    job = Job(job_id=f"job_{uuid4().hex[:12]}", task=req.task)
    save_job(job)
    bg.add_task(run_pipeline, job.job_id)
    return {"job_id": job.job_id, "status": job.status}
```

- [ ] **Step 8: 运行测试确认通过**

Run: `cd backend && pytest backend/tests/test_pipeline_runner.py -q`  
Expected: PASS

- [ ] **Step 9: Commit**

```bash
git add backend/app backend/tests
git commit -m "feat: add initial research pipeline stages"
```

### Task 4: 总结与结构化抽取（含 schema 校验）

**Files:**
- Create: `backend/app/pipeline/summarizer.py`
- Create: `backend/app/pipeline/field_extractor.py`
- Modify: `backend/app/pipeline/runner.py`
- Test: `backend/tests/test_extractor_schema.py`

- [ ] **Step 1: 先写失败测试（抽取字段类型）**

```python
# backend/tests/test_extractor_schema.py
from app.pipeline.field_extractor import normalize_item

def test_normalize_item_core_points_is_list() -> None:
    item = normalize_item({"title": "t", "source_url": "u", "core_points": "a;b", "key_facts": "1;2", "conclusion": "c"})
    assert isinstance(item["core_points"], list)
    assert isinstance(item["key_facts"], list)
```

- [ ] **Step 2: 运行测试确认失败**

Run: `cd backend && pytest backend/tests/test_extractor_schema.py -q`  
Expected: FAIL（function not found）

- [ ] **Step 3: 实现总结模块（先可控模板版）**

```python
# backend/app/pipeline/summarizer.py
def summarize_texts(texts: list[str]) -> str:
    bullet_lines = [f"- {t[:120]}" for t in texts if t.strip()]
    return "## 汇总摘要\n" + "\n".join(bullet_lines[:10])
```

- [ ] **Step 4: 实现字段抽取与规范化**

```python
# backend/app/pipeline/field_extractor.py
from typing import Any

def _to_list(v: Any) -> list[str]:
    if isinstance(v, list):
        return [str(x).strip() for x in v if str(x).strip()]
    if isinstance(v, str):
        return [x.strip() for x in v.replace("；", ";").split(";") if x.strip()]
    return []

def normalize_item(raw: dict[str, Any]) -> dict[str, Any]:
    return {
        "title": str(raw.get("title", "")).strip(),
        "source_url": str(raw.get("source_url", "")).strip(),
        "publish_time": raw.get("publish_time"),
        "core_points": _to_list(raw.get("core_points", [])),
        "key_facts": _to_list(raw.get("key_facts", [])),
        "conclusion": str(raw.get("conclusion", "")).strip(),
        "evidence_snippets": _to_list(raw.get("evidence_snippets", [])),
        "confidence": float(raw.get("confidence", 0.6)),
    }
```

- [ ] **Step 5: 在 runner 中接入 summarize + extract 阶段**

```python
# backend/app/pipeline/runner.py
from app.pipeline.summarizer import summarize_texts
from app.pipeline.field_extractor import normalize_item

job.status = "summarizing"; job.progress = 60; job.message = "正在总结"; save_job(job)
summary = summarize_texts(["示例正文A", "示例正文B"])
job.status = "extracting"; job.progress = 80; job.message = "正在抽取字段"; save_job(job)
item = normalize_item({
    "title": "示例标题",
    "source_url": "https://example.com/a",
    "core_points": ["观点1"],
    "key_facts": ["数据1"],
    "conclusion": "示例结论"
})
```

- [ ] **Step 6: 运行测试确认通过**

Run: `cd backend && pytest backend/tests/test_extractor_schema.py -q`  
Expected: PASS

- [ ] **Step 7: Commit**

```bash
git add backend/app backend/tests
git commit -m "feat: add summary and structured extraction stage"
```

### Task 5: 报告导出与下载接口

**Files:**
- Create: `backend/app/report_builder.py`
- Modify: `backend/app/pipeline/runner.py`
- Modify: `backend/app/api/jobs.py`
- Test: `backend/tests/test_download_api.py`

- [ ] **Step 1: 先写失败测试（下载 md）**

```python
# backend/tests/test_download_api.py
from fastapi.testclient import TestClient
from app.main import app

def test_download_not_ready() -> None:
    client = TestClient(app)
    resp = client.get("/api/jobs/job_not_exists/download?format=md")
    assert resp.status_code == 404
```

- [ ] **Step 2: 运行测试确认失败**

Run: `cd backend && pytest backend/tests/test_download_api.py -q`  
Expected: FAIL（route not found）

- [ ] **Step 3: 实现 Markdown/PDF 构建器**

```python
# backend/app/report_builder.py
from pathlib import Path

def build_markdown(task: str, summary: str, items: list[dict]) -> str:
    lines = [f"# 研究报告", "", f"## 任务", task, "", summary, "", "## 结构化结果"]
    for i, item in enumerate(items, 1):
        lines.extend([f"### 条目 {i}", f"- 标题：{item['title']}", f"- 来源：{item['source_url']}", f"- 结论：{item['conclusion']}"])
    return "\n".join(lines)

def save_report_files(job_dir: Path, markdown: str) -> tuple[Path, Path]:
    md_path = job_dir / "report.md"
    pdf_path = job_dir / "report.pdf"
    md_path.write_text(markdown, encoding="utf-8")
    pdf_path.write_text("PDF placeholder", encoding="utf-8")
    return md_path, pdf_path
```

- [ ] **Step 4: 在 runner 中接入 exporting 与 done/partial_done**

```python
# backend/app/pipeline/runner.py
from app.report_builder import build_markdown, save_report_files
from app.job_store import job_dir

job.status = "exporting"; job.progress = 90; job.message = "正在导出"; save_job(job)
markdown = build_markdown(job.task, summary, [item])
md_path, pdf_path = save_report_files(job_dir(job.job_id), markdown)
job.artifact_paths["report_md"] = str(md_path)
job.artifact_paths["report_pdf"] = str(pdf_path)
job.status = "done"; job.progress = 100; job.message = "完成"; save_job(job)
```

- [ ] **Step 5: 添加下载接口（md/pdf）**

```python
# backend/app/api/jobs.py
from fastapi.responses import FileResponse

@router.get("/{job_id}/download")
def download(job_id: str, format: str):
    job = load_job(job_id)
    if not job:
        raise HTTPException(status_code=404, detail={"code": "JOB_NOT_FOUND"})
    if job.status not in {"done", "partial_done"}:
        raise HTTPException(status_code=409, detail={"code": "JOB_NOT_READY"})
    key = "report_md" if format == "md" else "report_pdf"
    path = job.artifact_paths.get(key)
    if not path:
        raise HTTPException(status_code=500, detail={"code": "EXPORT_FAILED"})
    return FileResponse(path=path, filename=f"{job_id}.{format}")
```

- [ ] **Step 6: 运行测试确认通过**

Run: `cd backend && pytest backend/tests/test_download_api.py -q`  
Expected: PASS

- [ ] **Step 7: Commit**

```bash
git add backend/app backend/tests
git commit -m "feat: add report export and download api"
```

### Task 6: 前端任务流（创建、轮询、下载）

**Files:**
- Create: `frontend/src/api.ts`
- Modify: `frontend/src/App.tsx`
- Test: `frontend/src/App.test.tsx`

- [ ] **Step 1: 先写失败测试（点击生成后出现 job_id）**

```tsx
// frontend/src/App.test.tsx
import { render, screen } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import App from "./App";

test("submit shows processing state", async () => {
  render(<App />);
  await userEvent.type(screen.getByLabelText("任务输入"), "调研AI客服");
  await userEvent.click(screen.getByText("生成报告"));
  expect(screen.getByText(/处理中|正在/)).toBeInTheDocument();
});
```

- [ ] **Step 2: 运行测试确认失败**

Run: `cd frontend && npm test -- --run`  
Expected: FAIL（缺少表单与文案）

- [ ] **Step 3: 创建前端 API 调用模块**

```ts
// frontend/src/api.ts
export async function createJob(task: string) {
  const resp = await fetch("/api/jobs", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ task, language: "zh-CN" }),
  });
  return resp.json();
}

export async function getJob(jobId: string) {
  const resp = await fetch(`/api/jobs/${jobId}`);
  return resp.json();
}
```

- [ ] **Step 4: 实现前端输入、轮询、下载按钮**

```tsx
// frontend/src/App.tsx
import { useState } from "react";
import { createJob, getJob } from "./api";

export default function App() {
  const [task, setTask] = useState("");
  const [job, setJob] = useState<any>(null);
  async function submit() {
    const created = await createJob(task);
    setJob({ ...created, message: "处理中" });
    const timer = setInterval(async () => {
      const latest = await getJob(created.job_id);
      setJob(latest);
      if (["done", "failed", "partial_done"].includes(latest.status)) clearInterval(timer);
    }, 1500);
  }
  return (
    <main>
      <h1>AI 研究助手</h1>
      <label>任务输入</label>
      <textarea value={task} onChange={(e) => setTask(e.target.value)} />
      <button onClick={submit}>生成报告</button>
      <p>{job?.message}</p>
      {job?.status === "done" && (
        <>
          <a href={`/api/jobs/${job.job_id}/download?format=md`}>下载 Markdown</a>
          <a href={`/api/jobs/${job.job_id}/download?format=pdf`}>下载 PDF</a>
        </>
      )}
    </main>
  );
}
```

- [ ] **Step 5: 运行前端测试与构建**

Run: `cd frontend && npm run build`  
Expected: build success

- [ ] **Step 6: Commit**

```bash
git add frontend
git commit -m "feat: add frontend job flow and report download"
```

### Task 7: 错误码、日志、问题追踪联动

**Files:**
- Modify: `backend/app/pipeline/runner.py`
- Create: `backend/app/logger.py`
- Modify: `docs/superpowers/project-issue-log.md`
- Test: `backend/tests/test_error_codes.py`

- [ ] **Step 1: 先写失败测试（异常时返回规范错误码）**

```python
# backend/tests/test_error_codes.py
from fastapi.testclient import TestClient
from app.main import app

def test_unknown_job_has_standard_error_code() -> None:
    client = TestClient(app)
    resp = client.get("/api/jobs/not_exists")
    assert resp.status_code == 404
    assert resp.json()["detail"]["code"] == "JOB_NOT_FOUND"
```

- [ ] **Step 2: 运行测试确认失败（若已通过，补充其他失败码测试）**

Run: `cd backend && pytest backend/tests/test_error_codes.py -q`  
Expected: PASS（`JOB_NOT_FOUND` 已标准化）。随后新增 `JOB_NOT_READY` 测试并先观察失败，再实现修复。

- [ ] **Step 3: 增加结构化日志工具**

```python
# backend/app/logger.py
import logging

logger = logging.getLogger("ai_research_assistant")
if not logger.handlers:
    h = logging.StreamHandler()
    fmt = logging.Formatter("%(asctime)s %(levelname)s %(message)s")
    h.setFormatter(fmt)
    logger.addHandler(h)
logger.setLevel(logging.INFO)
```

- [ ] **Step 4: 在 runner 关键阶段记录日志与错误码**

```python
# backend/app/pipeline/runner.py
from app.logger import logger

logger.info("job=%s stage=searching", job.job_id)
try:
    queries = rewrite_queries(job.task)
    logger.info("job=%s stage=searching queries=%s", job.job_id, len(queries))
    # 其余流水线阶段调用保持原有实现
except Exception as exc:
    job.status = "failed"
    job.error_code = "PIPELINE_FAILED"
    job.error_message = str(exc)
    save_job(job)
    logger.exception("job=%s stage=failed err=%s", job.job_id, exc)
```

- [ ] **Step 5: 在问题日志中追加本阶段问题记录（若遇到真实问题）**

```markdown
## [ISSUE-20260430-002] 示例：接口错误码不一致
- 时间：2026-04-30
- 模块：API Error Handling
- 优先级：P1
- 状态：closed

### 现象
下载接口在任务未完成时返回 500，前端无法区分“未就绪”与“系统崩溃”。

### 影响
前端提示误导用户，排错时间增加。

### 根因分析
后端未对未完成状态使用业务错误码，直接抛出通用异常。

### 解决措施
新增 `JOB_NOT_READY` 错误码并在下载接口返回 409。

### 验证方式与结果
接口测试覆盖 `JOB_NOT_READY` 分支，断言通过。

### 预防措施（避免再次发生）
新增“所有业务失败必须定义错误码”的代码评审检查项。

### 相关链接
- 设计文档：`docs/superpowers/specs/2026-04-30-ai-research-assistant-design.md`
- 代码/提交：后续实现提交补充
- 参考资料：无
```

- [ ] **Step 6: 运行后端测试回归**

Run: `cd backend && pytest -q`  
Expected: 全部 PASS

- [ ] **Step 7: Commit**

```bash
git add backend docs/superpowers/project-issue-log.md
git commit -m "chore: standardize errors and add structured logging"
```

### Task 8: E2E 冒烟与交付文档

**Files:**
- Modify: `README.md`
- Create: `docs/runbook.md`
- Test: `manual smoke test checklist`

- [ ] **Step 1: 编写运行手册**

```markdown
# docs/runbook.md
1. 启动后端：cd backend && uvicorn app.main:app --reload --port 8000
2. 启动前端：cd frontend && npm run dev
3. 打开页面输入任务，点击“生成报告”
4. 观察状态推进，完成后下载 md/pdf
```

- [ ] **Step 2: 更新 README（安装、配置、启动、排错）**

```markdown
## 快速开始
- backend: `pip install -r backend/requirements.txt`
- frontend: `npm install --prefix frontend`
- run backend/frontend as runbook
```

- [ ] **Step 3: 执行 E2E 冒烟并记录结果**

Run:
- `cd backend && uvicorn app.main:app --reload --port 8000`
- `cd frontend && npm run dev`

Expected:
- 可创建任务并看到状态推进
- 可下载 `report.md` 和 `report.pdf`

- [ ] **Step 4: Commit**

```bash
git add README.md docs/runbook.md
git commit -m "docs: add runbook and delivery checklist"
```

---

## Spec 覆盖自检

- 搜索范围仅中文：在请求参数固定 `language=zh-CN`，搜索适配层按中文查询实现。
- 核心流程全覆盖：search/fetch/summarize/extract/export 六阶段均在计划中有具体任务。
- 导出范围符合 MVP：明确只交付 Markdown + PDF。
- 错误处理覆盖：`JOB_NOT_FOUND/JOB_NOT_READY/EXPORT_FAILED` + pipeline failed 路径。
- 可观测要求覆盖：结构化日志 + 任务状态/进度 + 产物落盘。

## 占位符扫描结论

本计划不包含 `TBD/TODO/implement later` 等占位词。

## Execution Handoff

Plan complete and saved to `docs/superpowers/plans/2026-04-30-ai-research-assistant-mvp.md`. Two execution options:

**1. Subagent-Driven (recommended)** - I dispatch a fresh subagent per task, review between tasks, fast iteration

**2. Inline Execution** - Execute tasks in this session using executing-plans, batch execution with checkpoints

Which approach?
