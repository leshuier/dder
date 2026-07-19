---
title: "LLM Wiki"
type: topic
tags: [主题, 方法论]
sources: [raw/exports/2026-07-10/demo-tech-group@chatroom/messages.json]
related: [../groups/dder-技术交流群.md, ../topics/obsidian.md]
created: "2026-07-10"
updated: "2026-07-10"
---

# LLM Wiki

## 概述

用 LLM **增量维护持久化 Wiki**，而非每次提问时从原始文档做 RAG。raw 层只读，wiki 层由 Agent 负责摘要、交叉引用、矛盾标注与主题综合。

核心原则（群内共识）：

- 知识**编译一次、持续更新**，不在每次查询时重新发现
- 人类负责：选源、提问、判断重点
- Agent 负责：摘要、建档、链接、维护 index/log

## 演进时间线

| 日期 | 事件/讨论要点 | 来源会话 |
|------|---------------|----------|
| 2026-07-08 | Alice 提出用 LLM Wiki 沉淀微信技术讨论 | [[../groups/dder-技术交流群.md]] |
| 2026-07-08 | Bob 强调 raw 只读 + wiki 增量维护，避免重复 RAG | 同上 |
| 2026-07-09 | 确定项目目录 `E:\code\dder`，先搭骨架 | 同上 |
| 2026-07-10 | 完成 demo 入库，验证 ingest 流水线 | 同上 |

## 当前共识

- 采用三层：raw / wiki / AGENTS.md（schema）
- 每次 ingest 可能更新 10+ 页面（来源、实体、主题、index、log）
- 有价值的 Query 结果应沉淀到 `wiki/queries/`

## 相关页面

- [[../groups/dder-技术交流群.md|DDER 技术交流群]]
- [[../topics/obsidian.md|Obsidian]]
- [[../llm-wiki.md|方法论原文（项目根目录）]]
