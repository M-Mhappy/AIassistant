# AI 研究助手运行手册

本手册用于本地启动、验证和排查 AI 研究助手 MVP。

## 1. 启动前准备

### 后端依赖
```powershell
cd backend
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

### 前端依赖
```powershell
cd frontend
npm install
```

## 2. 启动服务

### 启动后端
```powershell
cd backend
python -m uvicorn app.main:app --reload --port 8000
```

如果要启用真实 Serper 搜索，请先设置环境变量：
```powershell
$env:SERPER_API_KEY="你的Serper API Key"
python -m uvicorn app.main:app --reload --port 8000
```

健康检查：
```powershell
Invoke-RestMethod http://127.0.0.1:8000/api/health
```

期望返回：
```json
{
  "status": "ok"
}
```

### 启动前端
```powershell
cd frontend
npm run dev
```

打开 Vite 输出的本地地址（通常是 `http://localhost:5173`）。

## 3. E2E 冒烟检查

1. 在页面输入任务，例如：`调研AI客服在电商行业的应用现状`。
2. 点击“生成报告”。
3. 观察状态信息从处理中推进到完成。
4. 完成后点击“下载 Markdown”。
5. 如果任务状态为 `done`，点击“下载 PDF”。
6. 若状态为 `partial_done`，确认 Markdown 仍可下载，PDF 失败会由后端返回 `EXPORT_FAILED`。

## 4. 自动化验证

### 后端测试
```powershell
cd backend
python -m pytest -q
```

### 前端测试与构建
```powershell
cd frontend
npm test
npm run build
```

## 5. 常见问题

### PowerShell 不支持 `&&`
在 Windows PowerShell 中，不要照搬 bash 的 `cmd1 && cmd2`。  
推荐分开执行命令，或使用 PowerShell 原生流程控制。

### `weasyprint` 安装失败
MVP 当前 PDF 为可下载占位产物。若 `weasyprint` 因 Windows 系统依赖安装失败，可先按 README 的回退方案安装其余依赖，保证主链路开发继续推进。

### 前端请求后端失败
确认后端已启动在 `http://127.0.0.1:8000`。  
如果使用 Vite 代理，请确认代理配置指向后端端口。

### 下载返回 `EXPORT_FAILED`
通常代表报告产物不存在、PDF 导出失败，或 artifact 路径未通过安全校验。优先查看后端日志中的 `job=<id> stage=<stage>` 记录。

### 搜索结果仍然是 `example.com`
说明后端没有读取到 `SERPER_API_KEY`，系统正在使用 mock fallback。  
请确认是在启动后端的同一个 PowerShell 会话里设置了 `$env:SERPER_API_KEY`，然后重启后端。
