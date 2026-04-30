# AI 研究助手 MVP

这是一个 Web 版 AI 研究助手 MVP。用户输入任务后，系统会创建研究任务、推进搜索/抓取/总结/抽取/导出流水线，并提供 Markdown/PDF 下载入口。

## 当前能力

- Web 页面提交任务
- 后端 Job API 与状态机
- Serper 搜索结构（未配置 Key 时自动回退 mock 搜索）
- 真实网页正文抓取流水线（抓取失败时跳过空内容）
- 模板化摘要与结构化字段抽取
- Markdown/PDF 报告产物下载
- 结构化错误码与流水线日志
- 项目问题追踪日志：`docs/superpowers/project-issue-log.md`

## 快速开始

### 后端（PowerShell）

```powershell
cd backend
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python -m pytest -q
python -m uvicorn app.main:app --reload --port 8000
```

如需启用真实 Serper 搜索，在启动后端前设置：

```powershell
$env:SERPER_API_KEY="你的Serper API Key"
```

健康检查：

```powershell
Invoke-RestMethod http://127.0.0.1:8000/api/health
```

### 前端（PowerShell）

```powershell
cd frontend
npm install
npm test
npm run build
npm run dev
```

打开 Vite 输出的本地地址，输入任务并点击“生成报告”。

## 运行手册

完整启动、E2E 冒烟和排错步骤见：`docs/runbook.md`。

## 测试命令

```powershell
cd backend
python -m pytest -q
```

```powershell
cd frontend
npm test
npm run build
```

## 常见问题

### PowerShell 不支持 `&&`

Windows PowerShell 对 bash 风格的 `cmd1 && cmd2` 兼容性不好。建议分开执行命令，或使用 PowerShell 原生语法。

### `weasyprint` 安装失败

在 Windows 上，`weasyprint` 可能因为系统原生依赖缺失而安装失败。当前 MVP 的 PDF 是可下载占位产物，若安装失败，可先安装其余依赖继续开发：

```powershell
python -m pip install fastapi uvicorn[standard] pydantic python-multipart httpx trafilatura markdown-it-py pytest
```

后续接入真实 PDF 渲染时，再单独处理 `weasyprint` 或替换为其他 PDF 方案。

## 学习提示

这个项目适合用来练习 AI 应用开发完整链路。重点不是一次写出“最智能”的模型逻辑，而是先掌握工程主链路：任务状态、错误码、产物落盘、可回放、测试和交付文档。
