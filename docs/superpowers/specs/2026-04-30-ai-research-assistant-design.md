---
title: AI智能助手MVP设计文档
date: 2026-04-30
status: approved-in-chat
owner: user+assistant
---

# AI智能助手（中文网页研究助手）设计文档

## 1. 目标与范围

### 1.1 项目目标
构建一个面向入门实习生可落地开发的 AI 智能助手，核心能力为：
- 用户输入任务
- 系统自动搜索中文网页
- 抓取正文并清洗
- 总结信息
- 抽取结构化字段
- 导出 Markdown 和 PDF 报告

### 1.2 MVP 范围（已确认）
- 任务形态：通用型任务（用户自由输入）
- 搜索范围：仅中文网页
- 抽取字段：基础字段集
  - 标题
  - 来源 URL
  - 发布时间
  - 核心观点
  - 关键数据
  - 结论
- 交互形态：Web 页面
- 触发方式：用户手动点击“生成报告”按钮
- 导出格式：Markdown + PDF（Word 延后）

### 1.3 非目标（MVP 不做）
- 多语言网页检索
- 高并发任务队列系统
- 用户权限体系与多租户
- 复杂可视化仪表盘
- Word 导出

## 2. 架构设计

### 2.1 总体模块
1. `web-ui`（React）
   - 输入任务、触发生成、展示状态、下载报告
2. `api-gateway`（FastAPI）
   - 接收任务、创建 job、查询状态、下载文件
3. `research-pipeline`（核心流水线）
   - 查询改写、搜索、抓取、总结、抽取
4. `report-builder`
   - 生成标准 Markdown 与 PDF
5. `storage`
   - 本地文件系统存储中间产物与最终报告
6. `observability`
   - 结构化日志、阶段耗时、错误定位

### 2.2 数据流
`用户输入任务 -> 创建 job -> 搜索 -> 抓取正文 -> 总结 -> 字段抽取 -> 生成 Markdown -> 转 PDF -> 下载`

### 2.3 设计原则
- 先可追踪，再追求智能
- 先打通主链路，再优化效果
- 每阶段产物可落盘、可回放、可审计

## 3. API 设计

### 3.1 创建任务
- `POST /api/jobs`
- Request:
```json
{
  "task": "请调研AI客服在电商行业的应用现状",
  "language": "zh-CN"
}
```
- Response:
```json
{
  "job_id": "job_xxx",
  "status": "queued"
}
```

### 3.2 查询任务状态
- `GET /api/jobs/{job_id}`
- Response:
```json
{
  "job_id": "job_xxx",
  "status": "fetching",
  "progress": 45,
  "message": "正在抓取网页正文",
  "artifacts": {
    "search_results": "storage/jobs/job_xxx/search_results.json"
  }
}
```

### 3.3 下载报告
- `GET /api/jobs/{job_id}/download?format=md|pdf`
- 仅在 `done` 或 `partial_done`（见状态说明）时可下载。

### 3.4 状态机
- 正常流转：
  `queued -> searching -> fetching -> summarizing -> extracting -> exporting -> done`
- 异常流转：
  任意阶段失败 -> `failed`
- 部分成功：
  Markdown 成功、PDF 失败 -> `partial_done`（允许下载 md）

### 3.5 错误码
- `JOB_NOT_FOUND`
- `JOB_NOT_READY`
- `SEARCH_EMPTY`
- `FETCH_ALL_FAILED`
- `LLM_OUTPUT_INVALID`
- `EXPORT_FAILED`

## 4. 数据模型

### 4.1 Job
```json
{
  "job_id": "string",
  "task": "string",
  "status": "queued|searching|fetching|summarizing|extracting|exporting|done|partial_done|failed",
  "progress": 0,
  "message": "string",
  "created_at": "datetime",
  "updated_at": "datetime",
  "error_code": null,
  "error_message": null,
  "artifact_paths": {}
}
```

### 4.2 SourceDocument
```json
{
  "doc_id": "string",
  "job_id": "string",
  "url": "string",
  "title": "string|null",
  "publish_time": "string|null",
  "raw_html_path": "string",
  "clean_text_path": "string",
  "fetch_status": "success|failed",
  "fetch_error": "string|null"
}
```

### 4.3 ExtractedItem
```json
{
  "title": "string",
  "source_url": "string",
  "publish_time": "string|null",
  "core_points": ["string"],
  "key_facts": ["string"],
  "conclusion": "string",
  "evidence_snippets": ["string"],
  "confidence": 0.0
}
```

### 4.4 ReportBundle
```json
{
  "job_id": "string",
  "markdown_path": "string",
  "pdf_path": "string|null",
  "generated_at": "datetime"
}
```

## 5. 核心流水线（输入/输出/失败策略）

### 5.1 Query Rewriter
- 输入：`task`
- 输出：`queries(3-5)`
- 失败降级：使用原始 task 直接搜索

### 5.2 Web Search
- 输入：`queries`
- 输出：候选链接（去重后建议保留 15-30 条）
- 失败策略：单 query 失败不终止；全部为空返回 `SEARCH_EMPTY`

### 5.3 Content Fetcher
- 输入：URL 列表
- 输出：`raw_html + clean_text + fetch_status`
- 策略：超时（如 10s）+ 重试（最多 2 次）
- 质量门槛：正文长度小于阈值（如 300 字）视为无效
- 全失败：`FETCH_ALL_FAILED`

### 5.4 Summarizer
- 输入：有效 clean_text 文档集
- 输出：带来源映射的 `summary.md`
- 失败策略：可重试；输出异常时保守提示词重试一次

### 5.5 Field Extractor
- 输入：`summary + metadata`
- 输出：`extracted_items.json`
- 失败策略：schema 校验 + 自动修正一次；仍不合法报 `LLM_OUTPUT_INVALID`

### 5.6 Report Builder
- 输入：结构化结果 + 总结
- 输出：`report.md` + `report.pdf`
- 失败策略：若 PDF 失败，任务标记 `partial_done`，保留 md 下载能力，记录 `EXPORT_FAILED`

## 6. 测试与验收

### 6.1 测试分层
1. 单元测试
   - query 改写有效性
   - 抽取 JSON 校验修复
   - markdown 模板稳定性
2. 集成测试（mock 外部服务）
   - job 状态推进
   - 错误码分支
   - 下载接口边界
3. E2E 冒烟
   - 前端输入任务 -> 点击生成 -> 下载 md/pdf

### 6.2 MVP 验收标准
- 可提交任务并获取 job_id
- 状态机可观测推进
- 至少获取 3 个有效中文来源（或明确失败原因）
- 结构化字段完整且类型正确
- 成功导出 markdown
- PDF 可导出，失败时 md 仍可下载
- 错误码与错误信息清晰
- 日志可定位失败阶段

## 7. 实施里程碑（7 天）

1. Day1：骨架 + 最小接口 + 前端状态模拟
2. Day2：搜索接入 + URL 去重过滤
3. Day3：抓取与清洗 + 无效文档判定
4. Day4：总结与结构化抽取 + schema 校验
5. Day5：Markdown/PDF 导出与下载联通
6. Day6：错误处理与可观测补齐
7. Day7：测试回归 + README 完善

## 8. 新手高频误区与规避

1. 把全流程写成一个黑盒函数  
   - 规避：阶段化拆分，每步落盘
2. 一开始引入过多基础设施  
   - 规避：MVP 先本地文件系统
3. 前端直连外部服务与 LLM  
   - 规避：统一走后端代理，保护密钥
4. 不做 schema 校验直接信任模型输出  
   - 规避：强制 JSON Schema/Pydantic 校验
5. 只测 happy path  
   - 规避：覆盖失败分支和降级路径

## 9. 实施前确认项

- 首选路线：方案 A（React + FastAPI 前后端分离）已确认
- 本文档经对话确认后，进入 implementation plan 阶段
- 下一步将产出按任务拆分、可直接执行的开发计划文档
