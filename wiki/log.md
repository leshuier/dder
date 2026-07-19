# Wiki 日志

> 追加式时间线。格式：`## [YYYY-MM-DD] 操作类型 | 简述`

---

## [2026-07-10] init | 初始化 WeChat Wiki 知识库

- 基于 LLM Wiki 模式创建项目结构
- 建立 raw / wiki / scripts 三层
- 写入 AGENTS.md 维护规范
- 参考：微信备份分析（本地 db_storage 为推荐数据源）
- 状态：等待首次微信数据导出入库

## [2026-07-10] progress | 保存项目进展

- 新增 [进展.md](../进展.md) 汇总已完成项与下一步
- 确认 21 个项目文件就位（规范、wiki 模板、脚本、gitignore）
- 下一步：导出微信 JSON → normalize → Agent 入库

## [2026-07-10] ingest | DDER 技术交流群

- raw: `raw/exports/2026-07-10/demo-tech-group@chatroom/messages.json`
- 消息: 12 条（有效 12），2026-07-08 ~ 2026-07-10
- 页面: wiki\sources\2026-07-10-ch-group.md, wiki\groups\dder-技术交流群.md, wiki\topics\llm-wiki.md, wiki\topics\微信导出.md, wiki\topics\obsidian.md, wiki\topics\隐私与安全.md

## [2026-07-10] enrich | Agent 充实 overview 与主题页

- 更新 overview.md 综合观点
- 充实 topics/llm-wiki.md、topics/微信导出.md
- 新增 scripts/ingest.py、scripts/EXPORT.md、scripts/config.json
- 更新 进展.md

## [2026-07-10] build | 成长 Wiki + 教材 catalog

- 画像层 portrait/（7 页）
- 8 领域 domains/ + school 分科、错题、导读
- 接入三处资料源：ChinaTextbook、点豆、D:\data
- catalog_textbooks.py（18 科，英语外研版-new）
- catalog_supplementary.py
- 微信导入正式停止

- 已启动 Weixin.exe，配置 wechat-decrypt + wcdb-key-tool
- 密钥提取：0/19 salts（微信 4.1.11 PBKDF2 机制）
- 新增 scripts/sync_wechat_export.py、scripts/run_export.ps1
- 真实聊天未入库；需 WeChatMsg 导出 JSON 后继续

## [2026-07-11] refactor | P0+P1 结构收敛 + schema

- person: shared
- 归档微信 demo → `wiki/_archive/wechat/`
- 删除 `domains/01-school/mistakes/`；错题唯一路径 `people/*/mistakes/`
- 根 `portrait/` 仅留 overview；旧模板 → `_archive/portrait-legacy/`
- 新建 `schema/schema.md`；精简 `AGENTS.md`
- 新建 `sources/`、`summaries/`、`concepts/`、`reading/` 层 + 模板
- 补 `learning-profile`、`interests-map`、`achievements`（婵咪/媛咪）
- 更新 index、README、domains/01-school/README
- 新增 `scripts/lint_wiki.py`

## [2026-07-11] build | Hermes 路径 A 编排

- person: shared
- Hermes: orchestrator, forgejo API, dder tools, feishu stdin/WS
- 本地 `--handle` 错题闭环（Forgejo 未配 Token 时仅写 wiki）
- 文档: hermes/docs/feishu-app-setup.md

- raw: `D:\data\简爱_沉浸式导读.md`
- 更新: domains/01-school/sources/jane-eyre-immersive.md, reading/jane-eyre.md, reading-guides.md, people/*/portrait/interests-map.md, index.md

## [2026-07-11] ingest | 婵咪 | 错题-测试因式分解 x^2+5x+6
- actor: test
- 更新: wiki/people/婵咪/mistakes/math.md, wiki/log.md

## [2026-07-11] ingest | 婵咪 | 错题-数学 路径A集成测试
- actor: hermes
- 更新: wiki/people/婵咪/mistakes/math.md, wiki/log.md

## [2026-07-11] ingest | 婵咪 | 错题-MVP联调测试-因式分解
- actor: test
- 更新: wiki/people/婵咪/mistakes/math.md, wiki/log.md

## [2026-07-11] ingest | 婵咪 | 错题-WSL联调测试-二次方程
- actor: hermes
- 更新: wiki/people/婵咪/mistakes/math.md, wiki/log.md

## [2026-07-11] ingest | 婵咪 | 错题-测试因式分解
- actor: hermes
- 更新: wiki/people/婵咪/mistakes/math.md, wiki/log.md

## [2026-07-11] ingest | 婵咪 | 错题-测试因式分解
- actor: hermes
- 更新: wiki/people/婵咪/mistakes/math.md, wiki/log.md

## [2026-07-11] ingest | 婵咪 | 错题-截图测试上传：飞书/wiki 配置界面截图
- actor: hermes
- 更新: wiki/people/婵咪/mistakes/math.md, wiki/log.md

## [2026-07-11] ingest | 婵咪 | 错题-因式分解符号搞反
- actor: parent
- 更新: wiki/people/婵咪/mistakes/math.md, wiki/log.md

## [2026-07-11] ingest | 婵咪 | 错题-因式分解符号搞反
- actor: hermes
- 更新: wiki/people/婵咪/mistakes/math.md, wiki/log.md

## [2026-07-11] ingest | 媛咪 | 错题-一元一次方程移项常忘变号
- actor: hermes
- 更新: wiki/people/媛咪/mistakes/math.md, wiki/log.md

## [2026-07-11] ingest | 媛咪 | 错题-工单联调测试-移项变号
- actor: test
- 更新: wiki/people/媛咪/mistakes/math.md, wiki/log.md

## [2026-07-11] ingest | 媛咪 | 错题-应用题审题漏单位
- actor: hermes
- 更新: wiki/people/媛咪/mistakes/math.md, wiki/log.md

## [2026-07-11] ingest | 婵咪 | 错题-pipeline委托测试-二次函数
- actor: test2
- 更新: wiki/people/婵咪/mistakes/math.md, wiki/log.md

## [2026-07-11] ingest | 媛咪 | 错题-几何证明辅助线想不到
- actor: hermes
- 更新: wiki/people/媛咪/mistakes/math.md, wiki/log.md

## [2026-07-11] ingest | 百科 | concept-因式分解
- actor: test
- 更新: wiki/domains/01-school/concepts/concept-9b2ca5ef.md, wiki/log.md

## [2026-07-11] ingest | 百科 | reading-红楼梦人物速记
- actor: test
- 更新: wiki/domains/01-school/reading/reading-f02467f3.md, wiki/log.md

## [2026-07-11] ingest | 百科 | reading-水浒传三大人物定位
- actor: hermes
- 更新: wiki/domains/01-school/reading/water-margin-trio.md, wiki/log.md

## [2026-07-11] ingest | 图片 | 飞书单词背诵截图
- actor: hermes
- 更新: wiki/domains/01-school/assets/english-vocab-2026-07-11-1.jpg, wiki/domains/01-school/assets/english-vocab-2026-07-11-2.jpg

## [2026-07-19] ingest | 婵咪 | 错题-合理性改造验收：移项漏变号
- actor: hermes
- 更新: wiki/people/婵咪/mistakes/math.md, wiki/log.md

## [2026-07-19] ingest | 婵咪 | 错题-飞书路径冒烟：2026-07-19T10:16:29+08:00 移项漏变号
- actor: hermes
- 更新: wiki/people/婵咪/mistakes/math.md, wiki/log.md

## [2026-07-19] ingest | 婵咪 | 错题-UCA mistake-bridge 1784427908106: 移项漏变号
- actor: uca-runtime
- 更新: wiki/people/婵咪/mistakes/math.md, wiki/log.md

## [2026-07-19] ingest | 婵咪 | 错题-飞书路径冒烟：2026-07-19T10:30:25+08:00 移项漏变号
- actor: hermes
- 更新: wiki/people/婵咪/mistakes/math.md, wiki/log.md

## [2026-07-19] ingest | 婵咪 | 错题-?
- actor: hermes
- 更新: wiki/people/婵咪/mistakes/math.md, wiki/log.md

## [2026-07-19] ingest | 婵咪 | 错题-skill-harden 验收：移项漏变号
- actor: hermes
- 更新: wiki/people/婵咪/mistakes/math.md, wiki/log.md

## [2026-07-19] ingest | 婵咪 | 错题-移项漏变号
- actor: hermes
- 更新: wiki/people/婵咪/mistakes/math.md, wiki/log.md

## [2026-07-19] ingest | 婵咪 | 错题-飞书验收 11:02 移项漏变号
- actor: hermes
- 更新: wiki/people/婵咪/mistakes/math.md, wiki/log.md
