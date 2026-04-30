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

## [ISSUE-20260430-007] Task 2 Job 存储并发与异常处理阻塞
- 时间：2026-04-30
- 模块：Backend Jobs API / Job Store
- 优先级：P1
- 状态：monitoring

### 现象
Task 2 评审发现两个质量阻塞：  
1) `job.json` 使用直接覆盖写入，存在并发读取半文件风险；  
2) 读取损坏 JSON 或写入失败时会抛出未受控异常，API 返回风格不一致（非统一 `detail.code/detail.message`）。

### 影响
在高并发或磁盘异常场景下，任务查询接口可能出现不可预测错误，客户端难以做稳定重试与错误处理。

### 根因分析
- 存储层缺少“临时文件 + replace”原子写策略；  
- 存储层未抽象领域异常（not found/store error），导致异常传播到 API 边界时不受控；  
- API 层缺少统一错误映射函数。

### 解决措施
- 在 `backend/app/job_store.py` 引入原子写：先写临时文件，再 `replace` 到目标 `job.json`。  
- 新增 `JobNotFoundError`、`JobStoreError`，统一封装读取 JSON/模型校验/文件 IO 异常。  
- 在 `backend/app/api/jobs.py` 增加统一 `_api_error(...)`，对 Task 2 接口错误统一返回：
  - `JOB_NOT_FOUND`（404）
  - `JOB_STORE_ERROR`（500）
- 补充失败场景测试：损坏 job 文件、存储路径异常导致写入失败。

### 验证方式与结果
- 先执行新增失败测试（RED）：`backend/tests/test_jobs_api.py` 出现 2 个失败，复现阻塞。  
- 修复后执行：`pytest backend/tests/test_jobs_api.py`，结果 `5 passed`。  
- 全量后端回归：`pytest backend/tests`，结果 `6 passed`。

### 预防措施（避免再次发生）
- 后续新增本地文件持久化逻辑时默认采用原子写，不允许直接覆盖写。  
- API 边界统一走错误映射函数，禁止裸异常穿透。  
- 对“损坏文件/磁盘异常”纳入回归测试清单，避免只验证 happy path。

### 相关链接
- 设计文档：`docs/superpowers/specs/2026-04-30-ai-research-assistant-design.md`
- 代码文件：`backend/app/job_store.py`、`backend/app/api/jobs.py`、`backend/tests/test_jobs_api.py`
- 代码/提交：本任务未执行 commit（按要求）

## [ISSUE-20260430-008] Task 2 请求校验错误结构不统一
- 时间：2026-04-30
- 模块：Backend API Error Handling
- 优先级：P1
- 状态：monitoring

### 现象
`POST /api/jobs` 请求体字段不合法（如空 `task`）时，FastAPI 默认返回 422 且 `detail` 为错误列表，与 Task 2 统一错误结构 `detail.code/detail.message` 不一致。

### 影响
前端需要为 422 单独分支解析，增加错误处理复杂度，并破坏“统一错误契约”。

### 根因分析
应用入口未注册全局 `RequestValidationError` 处理器，导致框架默认响应直接透出。

### 解决措施
- 在 `backend/app/main.py` 增加全局 `RequestValidationError` 异常处理。  
- 将默认 422 映射为：
  `{"detail":{"code":"INVALID_REQUEST","message":"..."}}`。  
- 保持业务错误结构不变：`JOB_NOT_FOUND`、`JOB_STORE_ERROR` 继续使用既有统一格式。
- 在 `backend/tests/test_jobs_api.py` 新增空 `task` 用例，断言 `422` 且 `detail.code == "INVALID_REQUEST"`。

### 验证方式与结果
- RED：新增用例先失败（原始返回 `detail` 为列表，索引 `code` 报错）。  
- GREEN：修复后执行 `pytest backend/tests/test_jobs_api.py`，结果 `6 passed`。  
- 全量回归：`pytest backend/tests`，结果 `7 passed`。

### 预防措施（避免再次发生）
- 后续新增接口统一依赖全局校验异常映射，禁止直接使用默认 422 响应结构。  
- 在 API 回归测试中固定加入至少一个无效入参断言，校验 `INVALID_REQUEST` 错误契约。

### 相关链接
- 设计文档：`docs/superpowers/specs/2026-04-30-ai-research-assistant-design.md`
- 代码文件：`backend/app/main.py`、`backend/tests/test_jobs_api.py`
- 代码/提交：本任务未执行 commit（按要求）

## [ISSUE-20260430-009] Task 3 初次 RED 阶段模块缺失导致收集失败
- 时间：2026-04-30
- 模块：Backend Pipeline / Test Bootstrap
- 优先级：P2
- 状态：closed

### 现象
在新增 `backend/tests/test_pipeline_runner.py` 后首次执行 `pytest backend/tests/test_pipeline_runner.py`，测试收集阶段报错：`ModuleNotFoundError: No module named 'app.pipeline'`。

### 影响
Task 3 无法进入功能断言阶段，TDD 的 RED 只验证到“模块不存在”。

### 根因分析
Task 3 目标模块（`query_rewriter.py`、`web_search.py`、`content_fetcher.py`、`runner.py`）尚未创建，测试导入失败属于预期的首轮 RED 失败。

### 解决措施
按最小实现创建 4 个流水线模块，并在 `backend/app/api/jobs.py` 增加 `BackgroundTasks` 触发异步流水线入口；随后修复 `query_rewriter.py` 的重复内容导致的语法错误。

### 验证方式与结果
- `pytest backend/tests/test_pipeline_runner.py`：`5 passed`。  
- `pytest backend/tests`：`12 passed`。

### 预防措施（避免再次发生）
- 保持“先写测试、先看失败、再补实现”的 TDD 顺序。  
- 新增模块文件后先执行目标测试，优先解决导入/语法类基础阻塞，再推进行为测试。

### 相关链接
- 设计文档：`docs/superpowers/specs/2026-04-30-ai-research-assistant-design.md`
- 代码文件：`backend/tests/test_pipeline_runner.py`、`backend/app/pipeline/runner.py`、`backend/app/api/jobs.py`
- 代码/提交：本任务未执行 commit（按要求）

## [ISSUE-20260430-010] Task 3 单层后台执行引发 Task2 状态断言回归
- 时间：2026-04-30
- 模块：Backend Jobs API / Tests
- 优先级：P1
- 状态：closed

### 现象
将任务创建后的触发机制改为 `background_tasks.add_task(run_pipeline, job_id)` 后，`pytest backend/tests` 中 `test_jobs_api.py` 出现失败：原有断言预期 `status=queued`、`artifact_paths={}`，实际可能已推进到 `done` 并写入流水线元数据。

### 影响
Task 2 回归测试无法通过，阻塞 Task 3 修复验收。

### 根因分析
`TestClient` 会在请求生命周期内执行 `BackgroundTasks`，因此创建后立即读取任务时，状态可能已被流水线推进，不再稳定停留在 `queued`。

### 解决措施
- 保留单层异步机制（不再使用额外 `Thread`）。  
- 将 `backend/tests/test_jobs_api.py` 的两处“创建后即时状态”断言改为可兼容后台推进的区间断言；保留错误契约断言（`JOB_NOT_FOUND` / `JOB_STORE_ERROR` / `INVALID_REQUEST`）不变。

### 验证方式与结果
- `pytest backend/tests/test_pipeline_runner.py`：`6 passed`。  
- `pytest backend/tests`：`13 passed`。

### 预防措施（避免再次发生）
- 对带 `BackgroundTasks` 的接口测试避免硬编码瞬时状态，优先断言错误契约和最终一致性。  
- 新增异步阶段后同步评估既有测试是否依赖“立即状态不变”假设。

### 相关链接
- 设计文档：`docs/superpowers/specs/2026-04-30-ai-research-assistant-design.md`
- 代码文件：`backend/app/api/jobs.py`、`backend/tests/test_jobs_api.py`
- 代码/提交：本任务未执行 commit（按要求）

## [ISSUE-20260430-011] Task 4 RED 阶段缺少摘要与抽取模块
- 时间：2026-04-30
- 模块：Backend Pipeline / Summarizing & Extracting
- 优先级：P2
- 状态：closed

### 现象
执行 `pytest backend/tests/test_extractor_schema.py` 首轮 RED 时，出现 `ModuleNotFoundError`（`app.pipeline.summarizer`、`app.pipeline.field_extractor`）和 runner 无 `summarize_texts` 接口错误。

### 影响
Task 4 无法进入行为断言阶段，流水线仅覆盖到搜索/抓取，摘要与结构化抽取链路缺失。

### 根因分析
Task 3 只完成到 `FETCHING -> DONE` 的最小闭环，尚未实现 Task 4 需要的摘要模块、字段规范化模块与 runner 新阶段接入。

### 解决措施
- 新增 `backend/app/pipeline/summarizer.py`，提供可控模板摘要函数 `summarize_texts(texts)`。  
- 新增 `backend/app/pipeline/field_extractor.py`，提供 `normalize_item(raw)`，规范输出基础字段并将 `core_points/key_facts` 统一为 `list[str]`。  
- 修改 `backend/app/pipeline/runner.py`，新增 `SUMMARIZING`、`EXTRACTING` 阶段与 `pipeline_history` 追踪，并更新相关 artifact 统计。  
- 新增 `backend/tests/test_extractor_schema.py`，先 RED 再 GREEN 验证上述行为。

### 验证方式与结果
- `pytest backend/tests/test_extractor_schema.py`：`3 passed`。  
- `pytest backend/tests`：`16 passed`。

### 预防措施（避免再次发生）
- 后续新增 pipeline 阶段时先在独立测试文件补 schema/状态追踪断言，再改 runner。  
- 对 runner 扩展保持“阶段状态 + artifact 历史”双重可观测，避免只更新最终状态。

### 相关链接
- 设计文档：`docs/superpowers/specs/2026-04-30-ai-research-assistant-design.md`
- 代码文件：`backend/app/pipeline/summarizer.py`、`backend/app/pipeline/field_extractor.py`、`backend/app/pipeline/runner.py`、`backend/tests/test_extractor_schema.py`
- 代码/提交：本任务未执行 commit（按要求）

## [ISSUE-20260430-012] Task 4 质量复核 blocker 修复（分隔/计数语义/产物追踪）
- 时间：2026-04-30
- 模块：Backend Pipeline / Extractor & Runner
- 优先级：P1
- 状态：closed

### 现象
质量复核发现 3 个 blocker：  
1) `field_extractor` 对字符串列表输入未按 `;`/`；` 分隔；  
2) `runner` 的 `summary_count` 存在“空输入仍记 1”语义偏差；  
3) `summary` 与 `extracted_items` 缺少可追踪持久化产物，难以回放审计。

### 影响
结构化输出精度下降，指标解释性不足，流水线可观测与审计能力不达标。

### 根因分析
- 字段标准化逻辑仅做整体字符串清洗，未做分隔符切分。  
- `summary_count` 依赖“summary 字符串是否非空”，而摘要模板在空输入下仍返回占位文本。  
- runner 仅记录计数类 metadata，未持久化阶段产物内容。

### 解决措施
- 在 `backend/app/pipeline/field_extractor.py` 中为标量与列表项统一增加 `;`/`；` 分隔切分。  
- 在 `backend/app/pipeline/runner.py` 中引入 `valid_input_texts`，将 `summary_count` 改为有效输入文本数。  
- 在 runner 增加产物持久化：
  - `artifact_paths` 写入 `summary_text`、`extracted_items_json`；  
  - 同步落盘到 `jobs/<job_id>/artifacts/summary.txt` 与 `extracted_items.json`，并记录路径。
- 补充测试覆盖上述场景。

### 验证方式与结果
- `pytest backend/tests/test_extractor_schema.py`：`5 passed`。  
- `pytest backend/tests`：`18 passed`。

### 预防措施（避免再次发生）
- 对关键统计字段（如 `summary_count`）统一要求“语义来源可解释”，禁止布尔近似计数。  
- 新增 pipeline 产物时同步满足“两层追踪”：`artifact_paths` 元信息 + 落盘可回放文件。  
- 结构化字段标准化新增“中英文分隔符”兼容测试作为固定回归项。

### 相关链接
- 设计文档：`docs/superpowers/specs/2026-04-30-ai-research-assistant-design.md`
- 代码文件：`backend/app/pipeline/field_extractor.py`、`backend/app/pipeline/runner.py`、`backend/tests/test_extractor_schema.py`
- 代码/提交：本任务未执行 commit（按要求）

## [ISSUE-20260430-013] Task 5 导出失败分支未对齐 partial_done 规格
- 时间：2026-04-30
- 模块：Backend Pipeline / Download API
- 优先级：P1
- 状态：closed

### 现象
Task 5 质量审查发现：`runner` 在导出阶段使用单一异常兜底，PDF 导出失败会直接将任务置为 `failed`，未按规格进入 `partial_done` 并保留 Markdown 下载能力。

### 影响
不满足设计文档中“Markdown 成功、PDF 失败时允许下载 md”的核心降级路径，导致导出阶段可用性下降，前端无法稳定提示“部分完成”。

### 根因分析
- 导出逻辑将 `report.md` 与 `report.pdf` 生成绑定在同一函数内，且缺少分支级异常处理。  
- 全局 `except Exception` 统一写入 `PIPELINE_ERROR`，覆盖了导出阶段细分语义（如 `EXPORT_FAILED` 与 `partial_done`）。

### 解决措施
- 将导出拆为“先保证 Markdown 成功落盘，再尝试 PDF 生成”的两段式流程。  
- 对 PDF 失败单独捕获：设置 `status=partial_done`、`error.code=EXPORT_FAILED`，并保留 `report_md` 路径。  
- 下载接口增加 `partial_done + format=pdf` 的明确错误返回约定（建议 `EXPORT_FAILED`），并补测试断言。

### 验证方式与结果
- 代码审查对照 `docs/superpowers/specs/2026-04-30-ai-research-assistant-design.md` 第 3.4、5.6 节确认偏差。  
- 修复后执行 `pytest backend/tests`，结果 `27 passed`。  
- 新增回归覆盖：
  - `partial_done + md` 下载成功；
  - `partial_done + pdf` 返回 `EXPORT_FAILED`；
  - 导出失败降级为 `partial_done` 且保留 `report_md`。

### 预防措施（避免再次发生）
- 为状态机每个异常转移增加最少 1 条测试（尤其 `partial_done`）。  
- 为关键错误码建立“规格到测试”的追踪清单，避免仅验证 happy path。  
- 评审清单中固定加入“降级路径是否可下载”检查项。

### 相关链接
- 设计文档：`docs/superpowers/specs/2026-04-30-ai-research-assistant-design.md`
- 代码文件：`backend/app/pipeline/runner.py`、`backend/app/report_builder.py`、`backend/app/api/jobs.py`、`backend/tests/test_download_api.py`
- 代码/提交：本任务未执行 commit（按要求）

## [ISSUE-20260430-014] Task 5 下载接口存在 artifact_path 越界读取风险
- 时间：2026-04-30
- 模块：Backend Download API Security
- 优先级：P1
- 状态：closed

### 现象
下载接口直接信任 `job.artifact_paths`，当该字段被污染为工作目录外路径时，接口可能读取并返回非本任务文件。

### 影响
存在越界读取风险，破坏作业隔离边界，可能导致敏感文件被误下载。

### 根因分析
`/api/jobs/{job_id}/download` 仅校验“路径存在且是文件”，未校验路径是否归属 `jobs/<job_id>/artifacts` 受信根目录。

### 解决措施
- 在 `backend/app/api/jobs.py` 增加受信路径校验：仅允许下载解析后仍位于 `JOBS_ROOT/<job_id>/artifacts` 下的文件。  
- 非法路径统一返回 `EXPORT_FAILED`（500），保持既有错误契约。  
- 补充越界路径测试用例，覆盖被污染的 `artifact_paths` 场景。

### 验证方式与结果
- RED：新增 `test_download_rejects_out_of_job_artifact_path`，修复前返回 200，测试失败。  
- GREEN：修复后执行 `pytest backend/tests/test_download_api.py backend/tests/test_pipeline_runner.py`，结果 `15 passed`。  
- 回归：`pytest backend/tests`，结果 `27 passed`。

### 预防措施（避免再次发生）
- 所有基于持久化路径的下载接口统一执行“受信根目录 + resolve 校验”。  
- 将“路径归属校验”纳入 API 安全回归清单，避免只验证业务状态码。  
- 对 `artifact_paths` 视为不可信输入，禁止直接用于文件读取。

### 相关链接
- 设计文档：`docs/superpowers/specs/2026-04-30-ai-research-assistant-design.md`
- 代码文件：`backend/app/api/jobs.py`、`backend/tests/test_download_api.py`
- 代码/提交：本任务未执行 commit（按要求）

## [ISSUE-20260430-015] Task 6 前端测试基建缺失与定时器阻塞
- 时间：2026-04-30
- 模块：Frontend Testing / Task Flow
- 优先级：P1
- 状态：closed

### 现象
在 Task 6 按 TDD 首次执行 `npm test` 时，前端缺少测试脚本与测试框架；补齐后又出现 `React is not defined` 与“假定时器 + userEvent”导致测试超时。

### 影响
无法稳定执行 RED-GREEN 循环，阻塞“前端任务创建/轮询/下载”的功能交付验证。

### 根因分析
- Task 1 骨架仅包含构建链路，未包含 Vitest/Testing Library。  
- 当前 TSX 运行时仍依赖显式 `React` 导入。  
- 在轮询场景中使用假定时器会与 `userEvent` 内部异步机制产生阻塞。

### 解决措施
- 为 `frontend/package.json` 增加 `test` 脚本与最小测试依赖（`vitest`、`jsdom`、`@testing-library/*`）。  
- 新增 `frontend/vitest.config.ts` 与 `frontend/src/test/setup.ts`。  
- 在 `App.tsx` 补显式 `React` 导入。  
- 将轮询测试切换为真实定时器 + `waitFor`（2.5s 超时）以避免阻塞。

### 验证方式与结果
- `cd frontend && npm test`：`1 passed (2 tests)`。  
- `cd frontend && npm run build`：构建成功。

### 预防措施（避免再次发生）
- 新建前端骨架时默认同时落地最小测试链路（脚本 + 环境 + setup）。  
- 轮询/计时器类用例优先使用真实定时器，只有必要时才引入假定时器并配套 `advanceTimers` 策略。  
- 在测试失败排查时先区分“环境失败”和“行为失败”，避免混淆 RED 反馈。

### 相关链接
- 设计文档：`docs/superpowers/specs/2026-04-30-ai-research-assistant-design.md`
- 代码文件：`frontend/package.json`、`frontend/vitest.config.ts`、`frontend/src/test/setup.ts`、`frontend/src/App.tsx`、`frontend/src/App.test.tsx`
- 代码/提交：本任务未执行 commit（按要求）

## [ISSUE-20260430-016] Task 7 执行中断与测试路径误用
- 时间：2026-04-30
- 模块：Development Workflow / Backend Tests
- 优先级：P2
- 状态：closed

### 现象
Task 7 多次通过子代理执行时被中断，后续手动执行目标测试时，从 `backend` 目录运行了 `python -m pytest backend/tests/test_error_codes.py -q`，导致 pytest 报告找不到文件。

### 影响
开发进度反馈不清晰，且错误路径命令产生了无效失败信号，容易误判为代码问题。

### 根因分析
- 子代理执行时间过长且缺少中间可见进度。  
- 当前 shell 工作目录已经是 `backend`，测试路径不应再带 `backend/` 前缀。

### 解决措施
- 改为主会话直接实现 Task 7，减少长时间不可见执行。  
- 使用正确命令 `python -m pytest tests/test_error_codes.py -q`。  
- 新增结构化日志工具 `backend/app/logger.py`，并在 runner 关键阶段输出 `job/stage/progress` 日志，便于后续排障。

### 验证方式与结果
- `python -m pytest tests/test_error_codes.py -q`：`3 passed`。  
- `python -m pytest -q`：`30 passed`。

### 预防措施（避免再次发生）
- 长任务优先拆成短步骤并主动同步进度。  
- 运行测试前确认当前工作目录，避免重复写路径前缀。  
- 后续流水线改动必须保留结构化日志，方便定位失败阶段。

### 相关链接
- 计划文档：`docs/superpowers/plans/2026-04-30-ai-research-assistant-mvp.md`
- 代码文件：`backend/app/logger.py`、`backend/app/pipeline/runner.py`、`backend/tests/test_error_codes.py`
- 代码/提交：本任务未执行 commit（按要求）

## [ISSUE-20260430-017] Task 8 交付文档中断后恢复与验证闭环
- 时间：2026-04-30
- 模块：Documentation / Delivery Verification
- 优先级：P2
- 状态：closed

### 现象
Task 8 更新 `README.md` 时被中断，需要确认文件是否出现半写入，并继续完成交付文档。

### 影响
如果未检查文件状态就继续写入，可能导致 README 内容重复、缺段或格式不一致。

### 根因分析
长补丁执行过程中被中断，写入是否完成不确定。

### 解决措施
- 先读取 `README.md` 与 `git status`，确认 README 未被半写入。  
- 新增 `docs/runbook.md`，补充启动、E2E 冒烟、测试和排错步骤。  
- 更新 `README.md`，补充当前能力、快速开始、测试命令和学习提示。

### 验证方式与结果
- `cd backend && python -m pytest -q`：`30 passed`。  
- `cd frontend && npm test`：`2 passed`。  
- `cd frontend && npm run build`：构建成功。

### 预防措施（避免再次发生）
- 文档大改被中断后，先读文件再继续，避免重复写入。  
- 交付文档必须配套自动化验证结果，不能只写启动步骤。

### 相关链接
- 运行手册：`docs/runbook.md`
- README：`README.md`
- 代码/提交：本任务未执行 commit（按要求）

## [ISSUE-20260430-018] 前端创建任务失败：Vite 未代理 API 请求
- 时间：2026-04-30
- 模块：Frontend / Backend Integration
- 优先级：P1
- 状态：closed

### 现象
后端 `/api/health` 可访问，前端页面也能打开，但点击“生成报告”后提示“任务创建失败，请稍后重试”。

### 影响
用户无法通过前端创建 job，MVP 主链路在 UI 层被阻断。

### 根因分析
前端 `createJob()` 使用相对路径 `/api/jobs`，但项目缺少 Vite dev server 代理配置。开发模式下浏览器会把请求发到前端服务（如 `localhost:5173/api/jobs`），而不是后端 `127.0.0.1:8000/api/jobs`。

### 解决措施
- 新增 `frontend/vite.config.ts`，将 `/api` 代理到 `http://127.0.0.1:8000`。  
- 避免引入额外未安装依赖，配置中不使用 `@vitejs/plugin-react`。  
- 保留 Vitest 的 `jsdom` 与 setup 配置。

### 验证方式与结果
- 直连后端创建 job：`POST http://127.0.0.1:8000/api/jobs` 返回 `201 Created`。  
- `cd frontend && npm test`：`2 passed`。  
- `cd frontend && npm run build`：构建成功。

### 预防措施（避免再次发生）
- 前端使用相对 API 路径时，必须同步配置开发代理。  
- 新增 Vite 配置时先检查依赖是否已安装，避免引入未声明插件。  
- 联调失败时优先区分：后端接口失败、前端代理失败、浏览器页面失败。

### 相关链接
- 代码文件：`frontend/vite.config.ts`、`frontend/src/api.ts`
- 运行手册：`docs/runbook.md`
- 代码/提交：本任务未执行 commit（按要求）

## [ISSUE-20260430-019] Serper 接入前先搭建无 Key 可测代码结构
- 时间：2026-04-30
- 模块：Backend Search Provider
- 优先级：P2
- 状态：closed

### 现象
准备接入真实通用网页搜索时，暂时还没有 Serper API Key。

### 影响
如果直接依赖真实 API 开发，会导致测试不可重复，也可能因为 Key 未配置而阻断本地 MVP 链路。

### 根因分析
外部 API 属于不稳定边界，开发阶段需要先把 provider 结构、响应解析和 fallback 行为独立出来。

### 解决措施
- 在 `backend/app/pipeline/web_search.py` 增加 `search_web_with_serper(...)`，封装 Serper 请求和响应解析。  
- 无 `SERPER_API_KEY` 时继续使用 mock fallback，保证本地链路不被外部服务阻断。  
- 新增 `backend/tests/test_serper_web_search.py`，用 fake httpx transport 验证 Serper JSON 解析、URL 去重和无 Key fallback。
- 在 `.gitignore` 中忽略 `.env` / `.env.*`，避免 API Key 泄露。

### 验证方式与结果
- `python -m pytest tests/test_serper_web_search.py -q`：`2 passed`。  
- `python -m pytest -q`：`32 passed`。

### 预防措施（避免再次发生）
- 外部 API 接入先写 provider 层测试，不直接把 HTTP 调用散落在 runner 中。  
- API Key 只通过环境变量注入，不写入代码、不提交 `.env`。

### 相关链接
- 代码文件：`backend/app/pipeline/web_search.py`、`backend/tests/test_serper_web_search.py`
- 运行说明：`README.md`、`docs/runbook.md`
- 代码/提交：本任务未执行 commit（按要求）

## [ISSUE-20260430-020] 正文抓取实现时测试被外部依赖和真实网络阻断
- 时间：2026-04-30
- 模块：Backend Content Fetcher / Tests
- 优先级：P2
- 状态：closed

### 现象
实现真实正文抓取后，后端测试一开始因 `ModuleNotFoundError: No module named 'trafilatura'` 在收集阶段失败；修复后，全量测试又出现耗时过长和失败。

### 影响
如果模块导入阶段强依赖未安装的正文解析库，会导致整个后端无法启动或测试无法运行。测试访问真实 `example.com` 或真实 Serper 配置，也会造成测试慢、不稳定，甚至消耗外部 API 配额。

### 根因分析
- `content_fetcher.py` 在模块顶层直接导入 `trafilatura`，当前本地环境尚未安装该依赖。  
- 旧测试直接调用 `fetch_and_clean("https://example.com/post")`，触发真实 HTTP 请求并返回 404。  
- Serper API Key 已被 `config.py` 在模块导入时读取，测试中只删除环境变量不能改变已缓存的 `config.SERPER_API_KEY`。
- FastAPI `TestClient` 会同步执行 `BackgroundTasks`，创建 job 的 API 测试如果不 mock `run_pipeline`，会间接触发真实搜索/抓取，导致全量测试从亚秒级变成几十秒。

### 解决措施
- 将 `trafilatura` 改为可选依赖：安装时优先使用，未安装时自动回退到内置 `HTMLParser` 正文解析。  
- 为 `fetch_and_clean` 增加可注入 `httpx.Client` 参数，测试用 fake transport，不访问真实网络。  
- 在相关测试中直接 monkeypatch `app.pipeline.web_search.config.SERPER_API_KEY`，确保 fallback 行为可重复。
- 在 API 测试中 monkeypatch `app.api.jobs.run_pipeline` 为 no-op，避免测试创建 job 时同步执行完整 pipeline。
- runner 只对有正文的抓取结果做总结和字段抽取，失败抓取不再生成空报告条目，并通过 `fetch_failed_count` 记录失败数量。

### 验证方式与结果
- `python -m pytest tests/test_content_fetcher.py -q`：`2 passed`。  
- `python -m pytest tests/test_pipeline_runner.py::test_run_pipeline_excludes_failed_fetches_from_extracted_items -q`：`1 passed`。  
- `python -m pytest tests/test_pipeline_runner.py tests/test_content_fetcher.py -q`：`9 passed`，耗时约 `0.56s`。  
- `python -m pytest tests/test_jobs_api.py -q`：`6 passed`，耗时约 `0.55s`。  
- `python -m pytest -q`：`35 passed`，耗时约 `0.77s`。

### 预防措施（避免再次发生）
- 单元测试默认不能访问真实网络，外部 HTTP 一律用 fake transport 或 mock。  
- 外部依赖如果在 Windows 上可能安装失败，应避免在模块导入阶段让主程序硬失败。  
- 环境变量被配置模块缓存后，测试要 patch 配置对象本身，而不是只改 `os.environ`。
- FastAPI 后台任务相关 API 测试要明确判断：测试的是“是否调度任务”，还是“任务执行结果”；前者应 mock 后台任务，后者再单独测 runner。

### 相关链接
- 代码文件：`backend/app/pipeline/content_fetcher.py`、`backend/tests/test_content_fetcher.py`
- 代码/提交：本任务未执行 commit（按要求）
