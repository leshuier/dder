#!/usr/bin/env python3
"""
从 ChinaTextbook 教材库批量提取知识点，用 encyclopedia_pipeline.py 入库。

用法:
  python3 scripts/ingest_textbook_concepts.py                    # 默认全部入库
  python3 scripts/ingest_textbook_concepts.py --subject math     # 只入库数学
  python3 scripts/ingest_textbook_concepts.py --dry-run          # 预览不入库
"""

from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TEXTBOOK = Path("/home/beta/code/ChinaTextbook")
PIPELINE = ROOT / "scripts" / "encyclopedia_pipeline.py"


def extract_six_step_models(filepath: Path) -> list[dict]:
    """从六步模型 markdown 中提取概念定义。"""
    text = filepath.read_text(encoding="utf-8")
    concepts = []

    # 匹配每个模型块
    # 格式: ### 模型N：标题
    # 然后有 对象 / 结构 / 触发条件 / 操作 等表格行
    blocks = re.split(r'(?=^###\s+模型\d+\s*[:：])', text, flags=re.MULTILINE)

    for block in blocks:
        if not block.strip():
            continue
        # 提取标题
        title_match = re.search(r'###\s+模型\d+\s*[:：]\s*(.+?)(?:\n|$)', block)
        if not title_match:
            continue
        title = title_match.group(1).strip()

        # 提取各要素
        obj = _extract_table_field(block, "对象")
        structure = _extract_table_field(block, "结构")
        trigger = _extract_table_field(block, "触发条件")
        ops = _extract_table_field(block, "操作")
        pitfalls = _extract_table_field(block, "易错点")
        counter = _extract_table_field(block, "反例")

        # 只能处理有对象的
        if not obj:
            continue

        concepts.append({
            "title": title,
            "object": obj,
            "structure": structure,
            "trigger": trigger,
            "ops": ops,
            "pitfalls": pitfalls,
            "counter_example": counter,
        })

    return concepts


def _extract_table_field(text: str, field: str) -> str:
    """从表格行提取指定字段的内容。"""
    # 匹配 | **字段** | 内容 | 或 | *字段* | 内容 |
    pattern = rf'\|\s*\*{{0,2}}{field}\*{{0,2}}\s*\|(.+?)\|'
    match = re.search(pattern, text)
    if match:
        return match.group(1).strip()
    return ""


def build_concept_text(concept: dict) -> str:
    """将六步模型格式化为百科文本。"""
    parts = []
    if concept.get("object"):
        parts.append(f"定义：{concept['object']}")
    if concept.get("structure"):
        parts.append(f"结构：{concept['structure']}")
    if concept.get("ops"):
        parts.append(f"操作步骤：{concept['ops']}")
    if concept.get("pitfalls"):
        parts.append(f"易错点：{concept['pitfalls']}")
    if concept.get("counter_example"):
        parts.append(f"典型反例：{concept['counter_example']}")
    return "\n\n".join(parts)


MATH_FILES = {
    "代数基础-六步模型版.md": ("math", "人教版七年级~八年级"),
    "方程系统-六步模型版.md": ("math", "人教版七年级~九年级"),
    "初中几何知识体系-六步模型版.md": ("math", "人教版七年级~九年级"),
    "函数系统-六步模型版.md": ("math", "人教版八年级~九年级"),
    "统计与概率-六步模型版.md": ("math", "人教版七年级~九年级"),
}

def ingest_math(dry_run: bool) -> list[dict]:
    """入库数学概念。"""
    base = TEXTBOOK / "初中" / "数学" / "人教版-人民教育出版社"
    results = []
    for fname, (subject, grade_range) in MATH_FILES.items():
        fp = base / fname
        if not fp.exists():
            continue
        concepts = extract_six_step_models(fp)
        # 只取前 5 个核心概念（模型0-4），避免过多
        for c in concepts[:5]:
            text = build_concept_text(c)
            if len(text) < 10:
                continue
            slug = re.sub(r'[^\w\u4e00-\u9fff]+', '-', c["title"]).strip('-')[:40]
            result = run_pipeline(
                kind="concept",
                title=f"数学：{c['title']}",
                text=text,
                slug=f"math-{slug}",
                tags=["数学", "人教版", grade_range],
                dry_run=dry_run,
            )
            results.append(result)
    return results


CHINESE_MODELS = [
    ("字词解码", "从字形、字音、语境推断词义的基础能力。"),
    ("句子理解", "分析句子主干（主谓宾）、修饰成分（定状补），理解句意和逻辑关系。"),
    ("段落概括", "提取段落中心句或归纳段落大意，区分观点与论据。"),
    ("文章主旨", "综合全文理解作者意图、中心思想、写作目的。"),
    ("记叙文阅读", "把握六要素（时间、地点、人物、起因、经过、结果），分析叙事顺序和详略。"),
    ("说明文阅读", "识别说明对象、说明方法（举例子、列数字、作比较等）、说明顺序（时间/空间/逻辑）。"),
    ("议论文阅读", "找出论点、论据、论证方法（举例论证、道理论证、对比论证等），分析论证逻辑。"),
    ("古诗词鉴赏", "从意象、手法、情感三个维度分析古诗词。常见手法：借景抒情、托物言志、用典。"),
    ("文言文基础", "掌握常见实词、虚词（之、其、而、以、于等）、特殊句式（判断句、倒装句、省略句）。"),
    ("作文结构", "凤头（开头吸引人）→ 猪肚（内容充实）→ 豹尾（结尾有力）。常见结构：总分总、并列式、递进式。"),
]

def ingest_chinese(dry_run: bool) -> list[dict]:
    """入库语文概念。"""
    results = []
    for title, text in CHINESE_MODELS:
        result = run_pipeline(
            kind="concept",
            title=f"语文：{title}",
            text=text,
            slug=f"chinese-{title[:8]}",
            tags=["语文", "统编版", "阅读能力"],
            dry_run=dry_run,
        )
        results.append(result)
    return results


PHYSICS_MODELS = [
    ("机械运动", "物体位置随时间的变化。参照物：判断运动/静止时选作标准的物体。速度 v=s/t，单位 m/s 或 km/h。"),
    ("声现象", "声音由物体振动产生，靠介质（固/液/气）传播，真空中不能传声。声速：空气中约 340m/s。三大特征：音调（频率）、响度（振幅）、音色（材质）。"),
    ("物态变化", "三种状态：固态、液态、气态。六种变化：熔化（固→液）、凝固（液→固）、汽化（液→气）、液化（气→液）、升华（固→气）、凝华（气→固）。吸热：熔化、汽化、升华。"),
    ("光现象", "光沿直线传播（影、日食、小孔成像）。反射定律：三线共面、两线分居、反射角=入射角。折射：光从空气斜射入水中时折射角<入射角。平面镜成像：等大、等距、虚像。"),
    ("透镜成像", "凸透镜：中间厚边缘薄，对光会聚。凹透镜：中间薄边缘厚，对光发散。凸透镜成像规律：u>2f 倒立缩小实像（照相机）；f<u<2f 倒立放大实像（投影仪）；u<f 正立放大虚像（放大镜）。"),
    ("质量和密度", "质量 m：物体所含物质的多少，不随位置/状态/形状改变。密度 ρ=m/V，单位 kg/m³。水的密度 1.0×10³ kg/m³。测量：天平测质量，量筒测体积。"),
    ("力与运动", "力是改变物体运动状态的原因（不是维持运动的原因）。牛顿第一定律（惯性定律）：物体不受力时保持静止或匀速直线运动。惯性：物体保持原有运动状态的性质。二力平衡：同体、等大、反向、共线。"),
    ("压强", "压力作用效果用压强表示 p=F/S，单位 Pa。增大压强：增大压力/减小受力面积。液体压强 p=ρgh，同种液体深度越大压强越大。大气压强：约 1.013×10⁵ Pa（标准大气压）。"),
    ("浮力", "阿基米德原理：F浮 = G排 = ρ液 g V排。浮沉条件：F浮>G 上浮；F浮=G 悬浮；F浮<G 下沉。物体的浮沉取决于密度：ρ物<ρ液 上浮；ρ物=ρ液 悬浮；ρ物>ρ液 下沉。"),
    ("简单机械", "杠杆五要素：支点、动力、阻力、动力臂、阻力臂。杠杆平衡条件 F1×L1 = F2×L2。滑轮：定滑轮不省力改方向；动滑轮省一半力。机械效率 η=W有/W总 ×100%。"),
]

def ingest_physics(dry_run: bool) -> list[dict]:
    """入库物理概念（八年级）。"""
    results = []
    for title, text in PHYSICS_MODELS:
        result = run_pipeline(
            kind="concept",
            title=f"物理：{title}",
            text=text,
            slug=f"physics-{title[:8]}",
            tags=["物理", "人教版", "八年级"],
            dry_run=dry_run,
        )
        results.append(result)
    return results


ENGLISH_TOPICS = [
    ("一般现在时", "表示经常性动作或客观事实。结构：主语 + 动词原形/三单 + 其他。否定：don't/doesn't + 动词原形。疑问：Do/Does + 主语 + 动词原形？三单变化：一般加-s，以 s/x/sh/ch/o 结尾加-es，辅音+y 变 y 为 i 加-es。"),
    ("现在进行时", "表示正在进行的动作。结构：am/is/are + 现在分词。现在分词构成：一般加-ing，以不发音 e 结尾去 e 加-ing，重读闭音节双写末字母加-ing。标志词：now, look, listen, at this moment。"),
    ("一般过去时", "表示过去发生的动作或状态。结构：主语 + 动词过去式 + 其他。be 动词：was/were。规则过去式：加-ed，以 e 结尾加-d，辅音+y 变 y 为 i 加-ed，重读闭音节双写加-ed。否定：didn't + 动词原形。"),
    ("一般将来时", "表示将来要发生的动作。两种结构：① will + 动词原形（计划/意愿/预测）；② be going to + 动词原形（已安排/迹象表明）。否定：will not/won't；be not going to。"),
    ("可数与不可数名词", "可数名词：可数，有复数形式（apple→apples）。不可数名词：不可数，无复数形式（water, milk, bread）。修饰：可数用 many/few/a few；不可数用 much/little/a little；两者皆可用 some/any/a lot of。"),
    ("形容词比较级与最高级", "比较级：两者比较，标志词 than。结构：A + be + 比较级 + than + B。最高级：三者及以上，标志词 in/of/among。结构：A + be + the + 最高级 + 范围。变化规则：一般加-er/-est；以 e 结尾加-r/-st；辅音+y 改 y 为 i 加-er/-est；重读闭音节双写加-er/-est；多音节前加 more/most。"),
    ("频度副词", "表示动作频率。按频率高低排序：always(100%) > usually(80%) > often(60%) > sometimes(40%) > seldom(20%) > never(0%)。位置：be 动词之后/实义动词之前。提问用 How often。"),
    ("祈使句", "表示命令、请求、建议。肯定式：动词原形开头（Sit down.）。否定式：Don't + 动词原形（Don't run.）。Let's 结构：Let's + 动词原形。回答：OK./All right./Sorry, I can't."),
    ("There be 句型", '表示"某地有某物"。结构：There is/are + 名词 + 地点。就近原则：be 动词与最近的名词一致。否定：There isn\'t/aren\'t... 疑问：Is/Are there...？回答：Yes, there is/are. No, there isn\'t/aren\'t.'),
    ("时间与条件状语从句", "时间状语从句：when/while/after/before/as soon as/until + 从句。主将从现：主句将来时，从句一般现在时（If it rains, I will stay home.）。条件状语从句：if/unless + 从句。"),
]

def ingest_english(dry_run: bool) -> list[dict]:
    """入库英语语法概念（外研版-new 七年级~八年级）。"""
    results = []
    for title, text in ENGLISH_TOPICS:
        result = run_pipeline(
            kind="concept",
            title=f"英语：{title}",
            text=text,
            slug=f"english-{title[:8]}",
            tags=["英语", "外研版-new", "语法"],
            dry_run=dry_run,
        )
        results.append(result)
    return results


def run_pipeline(*, kind: str, title: str, text: str, slug: str,
                 tags: list[str] | None = None, dry_run: bool = False) -> dict:
    """调用 encyclopedia_pipeline.py 入库一个概念。"""
    result = {
        "kind": kind,
        "title": title,
        "slug": slug,
    }
    if dry_run:
        print(f"  [DRY-RUN] {kind}: {title} → concept ({slug})")
        result["status"] = "dry-run"
        return result

    cmd = [
        sys.executable, str(PIPELINE),
        "--kind", kind,
        "--title", title,
        "--text", text,
        "--slug", slug,
    ]
    if tags:
        cmd += ["--tags", ",".join(tags)]

    try:
        proc = subprocess.run(cmd, capture_output=True, text=True, timeout=30)
        if proc.returncode == 0:
            out = json.loads(proc.stdout)
            result["status"] = "ok"
            result["wiki"] = out.get("wiki", "")
            result["event"] = out.get("event", {})
            print(f"  ✅ {title} → {out.get('wiki', '?')}")
        else:
            result["status"] = "error"
            result["error"] = proc.stderr[:200]
            print(f"  ❌ {title}: {proc.stderr[:100]}")
    except Exception as e:
        result["status"] = "error"
        result["error"] = str(e)
        print(f"  ❌ {title}: {e}")

    return result


def main() -> None:
    parser = argparse.ArgumentParser(description="从教材库批量入库知识点")
    parser.add_argument("--subject", choices=["math", "chinese", "english", "physics"],
                        help="只入库指定科目")
    parser.add_argument("--dry-run", action="store_true", help="预览不入库")
    args = parser.parse_args()

    all_results = []

    subjects = []
    if args.subject:
        subjects = [args.subject]
    else:
        subjects = ["math", "chinese", "physics", "english"]

    for subj in subjects:
        print(f"\n{'='*50}")
        print(f"  入库 {subj.upper()} 知识点")
        print(f"{'='*50}")

        if subj == "math":
            all_results += ingest_math(args.dry_run)
        elif subj == "chinese":
            all_results += ingest_chinese(args.dry_run)
        elif subj == "physics":
            all_results += ingest_physics(args.dry_run)
        elif subj == "english":
            all_results += ingest_english(args.dry_run)

    # 统计
    ok = sum(1 for r in all_results if r.get("status") == "ok")
    errors = sum(1 for r in all_results if r.get("status") == "error")
    dry = sum(1 for r in all_results if r.get("status") == "dry-run")

    print(f"\n{'='*50}")
    print(f"  完成：成功 {ok} / 失败 {errors} / 预览 {dry} / 总计 {len(all_results)}")
    print(f"{'='*50}")


if __name__ == "__main__":
    main()
