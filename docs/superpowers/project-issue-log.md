# 项目问题追踪日志（实时更新）

> 目标：持续记录项目开发中的问题、分析、解决措施和复盘结论，形成可复用的工程经验库。

## 使用说明
- 每次出现问题、异常、返工或关键决策时，新增一条记录。
- 每条记录都要包含：现象、影响、根因分析、解决措施、验证方式、预防措施。
- 状态使用：`open`（待解决） / `monitoring`（已修复观察中） / `closed`（已确认关闭）。

## 记录模板

```markdown
## [ISSUE-YYYYMMDD-序号] 标题
- 时间：
- 模块：
- 优先级：P0/P1/P2
- 状态：open/monitoring/closed

### 现象

### 影响

### 根因分析

### 解决措施

### 验证方式与结果

### 预防措施（避免再次发生）

### 相关链接
- 设计文档：
- 代码/提交：
- 参考资料：
```

---

## [ISSUE-20260430-001] 建立全局实时问题日志机制
- 时间：2026-04-30
- 模块：Project Process
- 优先级：P2
- 状态：closed

### 现象
项目在启动阶段缺少统一的问题沉淀载体，容易出现“问题解决了但经验没留下”。

### 影响
后续复盘困难，新手阶段常见错误容易重复发生，学习效率下降。

### 根因分析
之前关注点主要在功能设计，尚未同步建立工程过程文档机制。

### 解决措施
创建全局日志文件 `docs/superpowers/project-issue-log.md`，统一记录问题与改进措施。

### 验证方式与结果
日志文件已创建，包含标准模板与首条记录，可立即用于后续追加。

### 预防措施（避免再次发生）
通过项目规则要求在关键问题/风险/返工事件发生后，必须追加一条日志记录。

### 相关链接
- 设计文档：`docs/superpowers/specs/2026-04-30-ai-research-assistant-design.md`
- 代码/提交：待后续仓库初始化后补充
- 参考资料：无

## [ISSUE-20260430-002] 无法使用 worktree 执行隔离开发
- 时间：2026-04-30
- 模块：Git Workflow
- 优先级：P1
- 状态：monitoring

### 现象
准备按 Subagent-Driven 流程进入实现阶段时，`git rev-parse --is-inside-work-tree` 返回非仓库错误。

### 影响
无法创建 git worktree，也无法按计划执行逐任务 commit，影响“隔离开发 + 可回滚”流程。

### 根因分析
当前项目目录尚未初始化为 git 仓库，缺少 `.git` 元数据。

### 解决措施
先在当前目录继续执行 Task 1 代码落地与验证；将“仓库初始化 + 分支工作流”列为下一步流程补齐项。

### 验证方式与结果
已记录问题并继续执行开发，待 Task 1 完成后验证功能可运行，再决定是否立即初始化仓库。

### 预防措施（避免再次发生）
未来新项目在进入实现前增加“仓库状态检查”启动清单项（git repo / ignore / branch）。

### 相关链接
- 设计文档：`docs/superpowers/specs/2026-04-30-ai-research-assistant-design.md`
- 计划文档：`docs/superpowers/plans/2026-04-30-ai-research-assistant-mvp.md`
- 代码/提交：待仓库初始化后补充

## [ISSUE-20260430-003] Task 1 环境验证受索引与命令兼容影响
- 时间：2026-04-30
- 模块：Backend Validation / Dev Environment
- 优先级：P1
- 状态：closed

### 现象
执行 Task 1 验证时，先后出现两个阻塞：  
1) PowerShell 不支持 `&&` 导致命令解析失败；  
2) `pip` 默认索引 `https://pypi.tuna.tsinghua.edu.cn/simple` 出现 SSL EOF，导致 `pytest`/`trafilatura` 无法安装。

### 影响
后端 `pytest` 无法直接执行，影响 Task 1 的“最小可运行验证”闭环。

### 根因分析
- 命令兼容性：当前 shell 为 PowerShell，`&&` 非通用写法。  
- 依赖安装链路：环境默认索引证书握手失败，导致包拉取失败。

### 解决措施
- 将串联命令改为 PowerShell 兼容写法（`; if ($LASTEXITCODE -eq 0) { ... }`）。  
- 临时切换到官方索引执行安装：`python -m pip install -i https://pypi.org/simple ...`。  
- 后端测试改为模块调用：`python -m pytest -q`，避免 PATH 中无 `pytest` 命令的问题。

### 验证方式与结果
- `python -m pytest -q` 输出 `1 passed`。  
- 前端 `npm run build` 成功输出 `built in ...`。  
- Task 1 骨架文件已全部创建。

### 预防措施（避免再次发生）
- 在项目启动清单中加入“Shell 兼容命令模板（PowerShell/CMD）”。  
- 在 README 或本地环境文档中补充 pip 索引回退方案（镜像失败时切换官方索引）。  
- 优先使用 `python -m pytest` 以减少 PATH 依赖差异。

### 相关链接
- 设计文档：`docs/superpowers/specs/2026-04-30-ai-research-assistant-design.md`
- 计划文档：`docs/superpowers/plans/2026-04-30-ai-research-assistant-mvp.md`
- 代码/提交：本任务未执行 commit（按要求）

## [ISSUE-20260430-004] Task 1 健康测试导入失败
- 时间：2026-04-30
- 模块：Backend Test Bootstrap
- 优先级：P1
- 状态：closed

### 现象
在 `backend` 目录执行 `pytest -q` 时，测试收集阶段报错：`ModuleNotFoundError: No module named 'app'`。

### 影响
Task 1 的后端健康检查用例无法运行，影响基线可验证性。

### 根因分析
测试运行时 Python 模块搜索路径未稳定包含 `backend` 根目录，导致 `from app.main import app` 无法解析。

### 解决措施
- 新增 `backend/app/__init__.py`，将 `app` 显式标记为包。  
- 新增 `backend/tests/conftest.py`，在测试启动时将 `backend` 根目录注入 `sys.path`。

### 验证方式与结果
执行 `cd backend && pytest -q`，结果：`1 passed`。

### 预防措施（避免再次发生）
- 后续新增后端测试时统一复用 `tests/conftest.py` 的路径初始化机制。  
- 保持 `app` 目录为显式包结构，避免环境差异下的隐式导入失败。

### 相关链接
- 计划文档：`docs/superpowers/plans/2026-04-30-ai-research-assistant-mvp.md`
- 代码文件：`backend/app/__init__.py`、`backend/tests/conftest.py`
- 代码/提交：本任务未执行 commit（按要求）

## [ISSUE-20260430-005] Task 1 依赖与文档质量阻塞修复
- 时间：2026-04-30
- 模块：Task 1 Documentation / Dependency Management
- 优先级：P1
- 状态：closed

### 现象
代码质量审查指出两个阻塞：  
1) README 命令未针对 Windows/PowerShell 新手做稳定指引；  
2) `backend/requirements.txt` 缺少核心依赖最小版本约束，且未提示 `weasyprint` 在 Windows 的安装风险。

### 影响
新手按文档执行时更容易遇到环境差异和安装失败，降低 Task 1 的可复现性。

### 根因分析
初版骨架偏向“最小可跑”，但对跨环境差异和依赖漂移风险说明不足。

### 解决措施
- 更新 `README.md` 后端命令为模块调用：`python -m pip`、`python -m pytest`、`python -m uvicorn`。  
- 在 README 增加 PowerShell `venv` 创建/激活示例。  
- 在 README 增加 `weasyprint` 安装失败时的回退方案（先不装，后续补装）。  
- 为 `backend/requirements.txt` 核心依赖增加最小版本约束，并为 `weasyprint` 添加 Windows 风险注释。

### 验证方式与结果
- `cd backend && python -m pytest -q`：`1 passed`。  
- `cd frontend && npm run build`：构建成功。

### 预防措施（避免再次发生）
- 后续每次更新依赖文件时同步更新 README 的环境说明与回退路径。  
- 对存在系统依赖的包（如 `weasyprint`）统一保留平台风险注释。

### 相关链接
- 计划文档：`docs/superpowers/plans/2026-04-30-ai-research-assistant-mvp.md`
- 代码文件：`README.md`、`backend/requirements.txt`
- 代码/提交：本任务未执行 commit（按要求）

## [ISSUE-20260430-006] 首次使用 worktree 创建了空 orphan 工作区
- 时间：2026-04-30
- 模块：Git Workflow
- 优先级：P1
- 状态：open

### 现象
在主分支尚无首个提交时执行 `git worktree add .worktrees/task2-jobs-api -b feature/task2-jobs-api`，命令显示 `No possible source branch, inferring '--orphan'`，新工作区只有 `.git` 指针文件。

### 影响
无法在 worktree 中直接继续 Task 2（没有项目文件），破坏预期的“隔离开发”流程。

### 根因分析
仓库初始化后尚未创建 baseline commit，worktree 无法基于现有提交检出完整代码树。

### 解决措施
待确认后采用两种方案之一：  
1) 先创建 baseline commit，再重建 worktree；  
2) 暂时在主工作区继续执行 Task 2，后续再切回 worktree 模式。

### 验证方式与结果
`.worktrees/task2-jobs-api` 当前仅包含 `.git` 文件，问题复现明确，等待策略确认后修复。

### 预防措施（避免再次发生）
在“初始化 git”后增加固定检查项：`是否已有首个提交`，未满足前不创建 worktree。

### 相关链接
- 计划文档：`docs/superpowers/plans/2026-04-30-ai-research-assistant-mvp.md`
- 当前工作区：`c:/AIassisant/.worktrees/task2-jobs-api`
