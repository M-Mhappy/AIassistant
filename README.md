# AI 研究助手 MVP

本仓库包含 AI 研究助手的前后端最小可运行骨架。

## 后端

### PowerShell（推荐给 Windows 新手）

1. 进入目录：`cd backend`
2. 创建虚拟环境：`python -m venv .venv`
3. 激活虚拟环境：`.\.venv\Scripts\Activate.ps1`
4. 安装依赖：`python -m pip install -r requirements.txt`
5. 运行测试：`python -m pytest -q`
6. 启动服务：`python -m uvicorn app.main:app --reload`

### weasyprint 安装失败时回退方案

在 Windows 上，`weasyprint` 可能因为系统原生依赖缺失而安装失败。  
如果出现该问题，可先安装不含 `weasyprint` 的其余依赖，再继续 Task 1/2 开发：

1. `python -m pip install fastapi uvicorn[standard] pydantic python-multipart httpx trafilatura markdown-it-py pytest`
2. 继续执行后端测试与开发流程
3. 后续再补装 `weasyprint` 并验证导出功能

## 前端

1. 进入目录：`cd frontend`
2. 安装依赖：`npm install`
3. 本地开发：`npm run dev`
4. 生产构建：`npm run build`
