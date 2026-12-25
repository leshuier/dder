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

## [2026-07-19] ingest | 婵咪 | 错题-飞书验收 11:02 移项漏变号
- actor: hermes
- 更新: wiki/people/婵咪/mistakes/math.md, wiki/log.md

## [2026-07-26] ingest | 婵咪 | 错题-飞书路径冒烟：2026-07-26T17:55:49+08:00 移项漏变号
- actor: hermes
- 更新: wiki/people/婵咪/mistakes/math.md, wiki/log.md

## [2026-07-26] ingest | 婵咪 | 错题-UCA mistake-bridge 1785072116184: 移项漏变号
- actor: uca-runtime
- 更新: wiki/people/婵咪/mistakes/math.md, wiki/log.md

## [2026-07-26] ingest | 婵咪 | 错题-飞书路径冒烟：2026-07-26T21:24:19+08:00 移项漏变号
- actor: hermes
- 更新: wiki/people/婵咪/mistakes/math.md, wiki/log.md

## [2026-07-26] ingest | 婵咪 | 错题-Hermes smoke：2026-07-26T22:39:49+08:00 移
- actor: hermes
- 更新: wiki/people/婵咪/mistakes/math.md, wiki/log.md

## [2026-07-26] ingest | 百科 | concept-一元一次方程
- actor: hermes
- 更新: wiki/domains/01-school/concepts/concept-2f828ac6.md, wiki/log.md, wiki/encyclopedia.md

## [2026-07-26] ingest | 百科 | reading-简爱
- actor: hermes
- 更新: wiki/domains/01-school/reading/reading-9402ba95.md, wiki/log.md, wiki/encyclopedia.md

## [2026-07-26] ingest | 百科 | concept-语文：字词解码
- actor: hermes
- 更新: wiki/domains/01-school/concepts/chinese-字词解码.md, wiki/log.md, wiki/encyclopedia.md

## [2026-07-26] ingest | 百科 | concept-语文：句子理解
- actor: hermes
- 更新: wiki/domains/01-school/concepts/chinese-句子理解.md, wiki/log.md, wiki/encyclopedia.md

## [2026-07-26] ingest | 百科 | concept-语文：段落概括
- actor: hermes
- 更新: wiki/domains/01-school/concepts/chinese-段落概括.md, wiki/log.md, wiki/encyclopedia.md

## [2026-07-26] ingest | 百科 | concept-语文：文章主旨
- actor: hermes
- 更新: wiki/domains/01-school/concepts/chinese-文章主旨.md, wiki/log.md, wiki/encyclopedia.md

## [2026-07-26] ingest | 百科 | concept-语文：记叙文阅读
- actor: hermes
- 更新: wiki/domains/01-school/concepts/chinese-记叙文阅读.md, wiki/log.md, wiki/encyclopedia.md

## [2026-07-26] ingest | 百科 | concept-语文：说明文阅读
- actor: hermes
- 更新: wiki/domains/01-school/concepts/chinese-说明文阅读.md, wiki/log.md, wiki/encyclopedia.md

## [2026-07-26] ingest | 百科 | concept-语文：议论文阅读
- actor: hermes
- 更新: wiki/domains/01-school/concepts/chinese-议论文阅读.md, wiki/log.md, wiki/encyclopedia.md

## [2026-07-26] ingest | 百科 | concept-语文：古诗词鉴赏
- actor: hermes
- 更新: wiki/domains/01-school/concepts/chinese-古诗词鉴赏.md, wiki/log.md, wiki/encyclopedia.md

## [2026-07-26] ingest | 百科 | concept-语文：文言文基础
- actor: hermes
- 更新: wiki/domains/01-school/concepts/chinese-文言文基础.md, wiki/log.md, wiki/encyclopedia.md

## [2026-07-26] ingest | 百科 | concept-语文：作文结构
- actor: hermes
- 更新: wiki/domains/01-school/concepts/chinese-作文结构.md, wiki/log.md, wiki/encyclopedia.md

## [2026-07-26] ingest | 百科 | concept-物理：机械运动
- actor: hermes
- 更新: wiki/domains/01-school/concepts/physics-机械运动.md, wiki/log.md, wiki/encyclopedia.md

## [2026-07-26] ingest | 百科 | concept-物理：声现象
- actor: hermes
- 更新: wiki/domains/01-school/concepts/physics-声现象.md, wiki/log.md, wiki/encyclopedia.md

## [2026-07-26] ingest | 百科 | concept-物理：物态变化
- actor: hermes
- 更新: wiki/domains/01-school/concepts/physics-物态变化.md, wiki/log.md, wiki/encyclopedia.md

## [2026-07-26] ingest | 百科 | concept-物理：光现象
- actor: hermes
- 更新: wiki/domains/01-school/concepts/physics-光现象.md, wiki/log.md, wiki/encyclopedia.md

## [2026-07-26] ingest | 百科 | concept-物理：透镜成像
- actor: hermes
- 更新: wiki/domains/01-school/concepts/physics-透镜成像.md, wiki/log.md, wiki/encyclopedia.md

## [2026-07-26] ingest | 百科 | concept-物理：质量和密度
- actor: hermes
- 更新: wiki/domains/01-school/concepts/physics-质量和密度.md, wiki/log.md, wiki/encyclopedia.md

## [2026-07-26] ingest | 百科 | concept-物理：力与运动
- actor: hermes
- 更新: wiki/domains/01-school/concepts/physics-力与运动.md, wiki/log.md, wiki/encyclopedia.md

## [2026-07-26] ingest | 百科 | concept-物理：压强
- actor: hermes
- 更新: wiki/domains/01-school/concepts/physics-压强.md, wiki/log.md, wiki/encyclopedia.md

## [2026-07-26] ingest | 百科 | concept-物理：浮力
- actor: hermes
- 更新: wiki/domains/01-school/concepts/physics-浮力.md, wiki/log.md, wiki/encyclopedia.md

## [2026-07-26] ingest | 百科 | concept-物理：简单机械
- actor: hermes
- 更新: wiki/domains/01-school/concepts/physics-简单机械.md, wiki/log.md, wiki/encyclopedia.md

## [2026-07-26] ingest | 百科 | concept-英语：一般现在时
- actor: hermes
- 更新: wiki/domains/01-school/concepts/english-一般现在时.md, wiki/log.md, wiki/encyclopedia.md

## [2026-07-26] ingest | 百科 | concept-英语：现在进行时
- actor: hermes
- 更新: wiki/domains/01-school/concepts/english-现在进行时.md, wiki/log.md, wiki/encyclopedia.md

## [2026-07-26] ingest | 百科 | concept-英语：一般过去时
- actor: hermes
- 更新: wiki/domains/01-school/concepts/english-一般过去时.md, wiki/log.md, wiki/encyclopedia.md

## [2026-07-26] ingest | 百科 | concept-英语：一般将来时
- actor: hermes
- 更新: wiki/domains/01-school/concepts/english-一般将来时.md, wiki/log.md, wiki/encyclopedia.md

## [2026-07-26] ingest | 百科 | concept-英语：可数与不可数名词
- actor: hermes
- 更新: wiki/domains/01-school/concepts/english-可数与不可数名词.md, wiki/log.md, wiki/encyclopedia.md

## [2026-07-26] ingest | 百科 | concept-英语：形容词比较级与最高级
- actor: hermes
- 更新: wiki/domains/01-school/concepts/english-形容词比较级与最.md, wiki/log.md, wiki/encyclopedia.md

## [2026-07-26] ingest | 百科 | concept-英语：频度副词
- actor: hermes
- 更新: wiki/domains/01-school/concepts/english-频度副词.md, wiki/log.md, wiki/encyclopedia.md

## [2026-07-26] ingest | 百科 | concept-英语：祈使句
- actor: hermes
- 更新: wiki/domains/01-school/concepts/english-祈使句.md, wiki/log.md, wiki/encyclopedia.md

## [2026-07-26] ingest | 百科 | concept-英语：There be 句型
- actor: hermes
- 更新: wiki/domains/01-school/concepts/english-There be.md, wiki/log.md, wiki/encyclopedia.md

## [2026-07-26] ingest | 百科 | concept-英语：时间与条件状语从句
- actor: hermes
- 更新: wiki/domains/01-school/concepts/english-时间与条件状语从.md, wiki/log.md, wiki/encyclopedia.md

## [2026-07-26] ingest | 百科 | concept-数学：有理数与数轴
- actor: hermes
- 更新: wiki/domains/01-school/concepts/math-有理数与数轴.md, wiki/log.md, wiki/encyclopedia.md

## [2026-07-26] ingest | 百科 | concept-数学：绝对值
- actor: hermes
- 更新: wiki/domains/01-school/concepts/math-绝对值.md, wiki/log.md, wiki/encyclopedia.md

## [2026-07-26] ingest | 百科 | concept-数学：有理数运算
- actor: hermes
- 更新: wiki/domains/01-school/concepts/math-有理数运算.md, wiki/log.md, wiki/encyclopedia.md

## [2026-07-26] ingest | 百科 | concept-数学：科学记数法与近似数
- actor: hermes
- 更新: wiki/domains/01-school/concepts/math-科学记数法与近似数.md, wiki/log.md, wiki/encyclopedia.md

## [2026-07-26] ingest | 百科 | concept-数学：整式（单项式与多项式）
- actor: hermes
- 更新: wiki/domains/01-school/concepts/math-整式-单项式与多项式.md, wiki/log.md, wiki/encyclopedia.md

## [2026-07-26] ingest | 百科 | concept-数学：等式的基本性质
- actor: hermes
- 更新: wiki/domains/01-school/concepts/math-等式的基本性质.md, wiki/log.md, wiki/encyclopedia.md

## [2026-07-26] ingest | 百科 | concept-数学：一元一次方程
- actor: hermes
- 更新: wiki/domains/01-school/concepts/math-一元一次方程.md, wiki/log.md, wiki/encyclopedia.md

## [2026-07-26] ingest | 百科 | concept-数学：一元一次方程应用题
- actor: hermes
- 更新: wiki/domains/01-school/concepts/math-一元一次方程应用题.md, wiki/log.md, wiki/encyclopedia.md

## [2026-07-26] ingest | 百科 | concept-数学：二元一次方程组
- actor: hermes
- 更新: wiki/domains/01-school/concepts/math-二元一次方程组.md, wiki/log.md, wiki/encyclopedia.md

## [2026-07-26] ingest | 百科 | concept-数学：消元法（代入消元、加减消元）
- actor: hermes
- 更新: wiki/domains/01-school/concepts/math-消元法-代入消元-加减消元.md, wiki/log.md, wiki/encyclopedia.md

## [2026-07-26] ingest | 百科 | concept-数学：点、线、面、体
- actor: hermes
- 更新: wiki/domains/01-school/concepts/math-点-线-面-体.md, wiki/log.md, wiki/encyclopedia.md

## [2026-07-26] ingest | 百科 | concept-数学：直线、射线、线段
- actor: hermes
- 更新: wiki/domains/01-school/concepts/math-直线-射线-线段.md, wiki/log.md, wiki/encyclopedia.md

## [2026-07-26] ingest | 百科 | concept-数学：角
- actor: hermes
- 更新: wiki/domains/01-school/concepts/math-角.md, wiki/log.md, wiki/encyclopedia.md

## [2026-07-26] ingest | 百科 | concept-数学：相交线与垂直
- actor: hermes
- 更新: wiki/domains/01-school/concepts/math-相交线与垂直.md, wiki/log.md, wiki/encyclopedia.md

## [2026-07-26] ingest | 百科 | concept-数学：平行线（全书最核心的"关系生成器"）
- actor: hermes
- 更新: wiki/domains/01-school/concepts/math-平行线-全书最核心的-关系生成器.md, wiki/log.md, wiki/encyclopedia.md

## [2026-07-26] ingest | 百科 | concept-数学：平面直角坐标系
- actor: hermes
- 更新: wiki/domains/01-school/concepts/math-平面直角坐标系.md, wiki/log.md, wiki/encyclopedia.md

## [2026-07-26] ingest | 百科 | concept-数学：函数的概念
- actor: hermes
- 更新: wiki/domains/01-school/concepts/math-函数的概念.md, wiki/log.md, wiki/encyclopedia.md

## [2026-07-26] ingest | 百科 | concept-数学：正比例函数 $y=kx$
- actor: hermes
- 更新: wiki/domains/01-school/concepts/math-正比例函数-y-kx.md, wiki/log.md, wiki/encyclopedia.md

## [2026-07-26] ingest | 百科 | concept-数学：一次函数 $y=kx+b$
- actor: hermes
- 更新: wiki/domains/01-school/concepts/math-一次函数-y-kx-b.md, wiki/log.md, wiki/encyclopedia.md

## [2026-07-26] ingest | 百科 | concept-数学：一次函数与方程/不等式的关系
- actor: hermes
- 更新: wiki/domains/01-school/concepts/math-一次函数与方程-不等式的关系.md, wiki/log.md, wiki/encyclopedia.md

## [2026-07-26] ingest | 百科 | concept-数学：数据收集方法（全面调查 vs 抽样调查）
- actor: hermes
- 更新: wiki/domains/01-school/concepts/math-数据收集方法-全面调查-vs-抽样调查.md, wiki/log.md, wiki/encyclopedia.md

## [2026-07-26] ingest | 百科 | concept-数学：频数与频率
- actor: hermes
- 更新: wiki/domains/01-school/concepts/math-频数与频率.md, wiki/log.md, wiki/encyclopedia.md

## [2026-07-26] ingest | 百科 | concept-数学：统计图表
- actor: hermes
- 更新: wiki/domains/01-school/concepts/math-统计图表.md, wiki/log.md, wiki/encyclopedia.md

## [2026-07-26] ingest | 百科 | concept-数学：平均数（算术平均数与加权平均数）
- actor: hermes
- 更新: wiki/domains/01-school/concepts/math-平均数-算术平均数与加权平均数.md, wiki/log.md, wiki/encyclopedia.md

## [2026-07-26] ingest | 百科 | concept-数学：中位数与众数
- actor: hermes
- 更新: wiki/domains/01-school/concepts/math-中位数与众数.md, wiki/log.md, wiki/encyclopedia.md

## [2026-07-26] ingest | 百科 | concept-生物：生命的基本特征
- actor: hermes
- 更新: wiki/domains/01-school/concepts/bio-生命的基本特征.md, wiki/log.md, wiki/encyclopedia.md

## [2026-07-26] ingest | 百科 | concept-生物：细胞结构与功能
- actor: hermes
- 更新: wiki/domains/01-school/concepts/bio-细胞结构与功能.md, wiki/log.md, wiki/encyclopedia.md

## [2026-07-26] ingest | 百科 | concept-生物：细胞分裂与生长
- actor: hermes
- 更新: wiki/domains/01-school/concepts/bio-细胞分裂与生长.md, wiki/log.md, wiki/encyclopedia.md

## [2026-07-26] ingest | 百科 | concept-生物：生物分类
- actor: hermes
- 更新: wiki/domains/01-school/concepts/bio-生物分类.md, wiki/log.md, wiki/encyclopedia.md

## [2026-07-26] ingest | 百科 | concept-生物：植物三大作用
- actor: hermes
- 更新: wiki/domains/01-school/concepts/bio-植物三大作用.md, wiki/log.md, wiki/encyclopedia.md

## [2026-07-26] ingest | 百科 | concept-生物：人体消化系统
- actor: hermes
- 更新: wiki/domains/01-school/concepts/bio-人体消化系统.md, wiki/log.md, wiki/encyclopedia.md

## [2026-07-26] ingest | 百科 | concept-生物：人体循环系统
- actor: hermes
- 更新: wiki/domains/01-school/concepts/bio-人体循环系统.md, wiki/log.md, wiki/encyclopedia.md

## [2026-07-26] ingest | 百科 | concept-生物：人体呼吸系统
- actor: hermes
- 更新: wiki/domains/01-school/concepts/bio-人体呼吸系统.md, wiki/log.md, wiki/encyclopedia.md

## [2026-07-26] ingest | 百科 | concept-生物：神经系统与反射
- actor: hermes
- 更新: wiki/domains/01-school/concepts/bio-神经系统与反射.md, wiki/log.md, wiki/encyclopedia.md

## [2026-07-26] ingest | 百科 | concept-生物：传染病与免疫
- actor: hermes
- 更新: wiki/domains/01-school/concepts/bio-传染病与免疫.md, wiki/log.md, wiki/encyclopedia.md

## [2026-07-26] ingest | 百科 | concept-地理：地球与地球仪
- actor: hermes
- 更新: wiki/domains/01-school/concepts/geo-地球与地球仪.md, wiki/log.md, wiki/encyclopedia.md

## [2026-07-26] ingest | 百科 | concept-地理：地图三要素
- actor: hermes
- 更新: wiki/domains/01-school/concepts/geo-地图三要素.md, wiki/log.md, wiki/encyclopedia.md

## [2026-07-26] ingest | 百科 | concept-地理：陆地和海洋
- actor: hermes
- 更新: wiki/domains/01-school/concepts/geo-陆地和海洋.md, wiki/log.md, wiki/encyclopedia.md

## [2026-07-26] ingest | 百科 | concept-地理：天气与气候
- actor: hermes
- 更新: wiki/domains/01-school/concepts/geo-天气与气候.md, wiki/log.md, wiki/encyclopedia.md

## [2026-07-26] ingest | 百科 | concept-地理：世界人口
- actor: hermes
- 更新: wiki/domains/01-school/concepts/geo-世界人口.md, wiki/log.md, wiki/encyclopedia.md

## [2026-07-26] ingest | 百科 | concept-地理：中国地理概况
- actor: hermes
- 更新: wiki/domains/01-school/concepts/geo-中国地理概况.md, wiki/log.md, wiki/encyclopedia.md

## [2026-07-26] ingest | 百科 | concept-地理：中国气候
- actor: hermes
- 更新: wiki/domains/01-school/concepts/geo-中国气候.md, wiki/log.md, wiki/encyclopedia.md

## [2026-07-26] ingest | 百科 | concept-地理：中国自然资源
- actor: hermes
- 更新: wiki/domains/01-school/concepts/geo-中国自然资源.md, wiki/log.md, wiki/encyclopedia.md

## [2026-07-26] ingest | 百科 | concept-地理：中国经济发展
- actor: hermes
- 更新: wiki/domains/01-school/concepts/geo-中国经济发展.md, wiki/log.md, wiki/encyclopedia.md

## [2026-07-26] ingest | 百科 | concept-地理：世界区域地理
- actor: hermes
- 更新: wiki/domains/01-school/concepts/geo-世界区域地理.md, wiki/log.md, wiki/encyclopedia.md

## [2026-07-26] ingest | 百科 | concept-历史：史前时期
- actor: hermes
- 更新: wiki/domains/01-school/concepts/hist-史前时期.md, wiki/log.md, wiki/encyclopedia.md

## [2026-07-26] ingest | 百科 | concept-历史：夏商周
- actor: hermes
- 更新: wiki/domains/01-school/concepts/hist-夏商周.md, wiki/log.md, wiki/encyclopedia.md

## [2026-07-26] ingest | 百科 | concept-历史：秦统一中国
- actor: hermes
- 更新: wiki/domains/01-school/concepts/hist-秦统一中国.md, wiki/log.md, wiki/encyclopedia.md

## [2026-07-26] ingest | 百科 | concept-历史：秦汉时期
- actor: hermes
- 更新: wiki/domains/01-school/concepts/hist-秦汉时期.md, wiki/log.md, wiki/encyclopedia.md

## [2026-07-26] ingest | 百科 | concept-历史：三国两晋南北朝
- actor: hermes
- 更新: wiki/domains/01-school/concepts/hist-三国两晋南北朝.md, wiki/log.md, wiki/encyclopedia.md

## [2026-07-26] ingest | 百科 | concept-历史：隋唐时期
- actor: hermes
- 更新: wiki/domains/01-school/concepts/hist-隋唐时期.md, wiki/log.md, wiki/encyclopedia.md

## [2026-07-26] ingest | 百科 | concept-历史：宋元时期
- actor: hermes
- 更新: wiki/domains/01-school/concepts/hist-宋元时期.md, wiki/log.md, wiki/encyclopedia.md

## [2026-07-26] ingest | 百科 | concept-历史：明清时期
- actor: hermes
- 更新: wiki/domains/01-school/concepts/hist-明清时期.md, wiki/log.md, wiki/encyclopedia.md

## [2026-07-26] ingest | 百科 | concept-历史：中国近代史开端
- actor: hermes
- 更新: wiki/domains/01-school/concepts/hist-中国近代史开端.md, wiki/log.md, wiki/encyclopedia.md

## [2026-07-26] ingest | 百科 | concept-历史：辛亥革命与新文化运动
- actor: hermes
- 更新: wiki/domains/01-school/concepts/hist-辛亥革命与新文化.md, wiki/log.md, wiki/encyclopedia.md

## [2026-07-26] ingest | 百科 | concept-化学：物质的变化与性质
- actor: hermes
- 更新: wiki/domains/01-school/concepts/chem-物质的变化与性质.md, wiki/log.md, wiki/encyclopedia.md

## [2026-07-26] ingest | 百科 | concept-化学：空气与氧气
- actor: hermes
- 更新: wiki/domains/01-school/concepts/chem-空气与氧气.md, wiki/log.md, wiki/encyclopedia.md

## [2026-07-26] ingest | 百科 | concept-化学：水与溶液
- actor: hermes
- 更新: wiki/domains/01-school/concepts/chem-水与溶液.md, wiki/log.md, wiki/encyclopedia.md

## [2026-07-26] ingest | 百科 | concept-化学：碳和碳的氧化物
- actor: hermes
- 更新: wiki/domains/01-school/concepts/chem-碳和碳的氧化物.md, wiki/log.md, wiki/encyclopedia.md

## [2026-07-26] ingest | 百科 | concept-化学：金属与金属材料
- actor: hermes
- 更新: wiki/domains/01-school/concepts/chem-金属与金属材料.md, wiki/log.md, wiki/encyclopedia.md

## [2026-07-26] ingest | 百科 | concept-化学：酸碱盐
- actor: hermes
- 更新: wiki/domains/01-school/concepts/chem-酸碱盐.md, wiki/log.md, wiki/encyclopedia.md

## [2026-07-26] ingest | 百科 | concept-化学：化学方程式与计算
- actor: hermes
- 更新: wiki/domains/01-school/concepts/chem-化学方程式与计算.md, wiki/log.md, wiki/encyclopedia.md

## [2026-07-26] ingest | 百科 | concept-化学：微粒构成物质
- actor: hermes
- 更新: wiki/domains/01-school/concepts/chem-微粒构成物质.md, wiki/log.md, wiki/encyclopedia.md
## [2026-07-21] import | 中考12部名著快速备考
- actor: hermes
- 来源: D:\data\reading-quickref\
- 归入: wiki/domains/01-school/reading-quickref/（12部中考名著，含故事速览+四层框架考点）
- 更新: wiki/domains/01-school/reading-guides.md, wiki/index.md


## [2026-12-25] ingest | 百科 | concept-物理：力、质量、惯性与概念边界
- person: shared
- actor: opencode
- source: https://chat.deepseek.com/share/omq9i3eham7ks3y9uv
- 更新: wiki/domains/01-school/concepts/physics-力-质量-惯性概念边界.md（新建）, wiki/domains/01-school/concepts/physics-力与运动.md, wiki/domains/01-school/concepts/physics-质量和密度.md, wiki/encyclopedia.md, wiki/index.md, wiki/log.md

## [2026-12-25] ingest | 百科 | concept-物理：受力分析与施力方（压力 vs 重力）
- person: shared
- actor: opencode
- source: https://chat.deepseek.com/share/i0cpwdgywlsf1dudw0
- 更新: wiki/domains/01-school/concepts/physics-受力分析与施力方.md（新建）, wiki/domains/01-school/concepts/physics-力与运动.md, wiki/domains/01-school/concepts/physics-压强.md, wiki/domains/01-school/concepts/physics-力-质量-惯性概念边界.md, wiki/encyclopedia.md, wiki/index.md, wiki/log.md
