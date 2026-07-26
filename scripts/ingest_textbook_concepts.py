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

BIOLOGY_MODELS = [
    ("生命的基本特征", "生物的生命特征：①需要营养 ②能呼吸 ③排出废物 ④对外界刺激反应 ⑤生长繁殖 ⑥有遗传变异 ⑦除病毒外由细胞构成。"),
    ("细胞结构与功能", "植物细胞：细胞壁（保护支持）、细胞膜（控制物质进出）、细胞质、细胞核（遗传信息库）、叶绿体（光合作用）、液泡（储存物质）。动物细胞无细胞壁/叶绿体/液泡。"),
    ("细胞分裂与生长", "细胞分裂：一个细胞分成两个，遗传物质先复制后均分。细胞生长：细胞体积增大。细胞分化：形成不同组织。"),
    ("生物分类", "从大到小：界门纲目科属种。双名法：属名+种名。五大界：动物界、植物界、真菌界、原核生物界、原生生物界。"),
    ("植物三大作用", "光合作用：CO₂+H₂O→光能叶绿体→有机物+O₂（制造有机物、释放氧气）。呼吸作用：有机物+O₂→CO₂+H₂O+能量（分解有机物、提供能量）。蒸腾作用：水分从气孔散失（促进吸水、降温）。"),
    ("人体消化系统", "消化道：口→咽→食道→胃→小肠→大肠→肛门。消化腺：唾液腺（淀粉酶）、肝脏（胆汁，乳化脂肪）、胰腺（多种酶）。小肠主要吸收场所，含多种消化液。"),
    ("人体循环系统", "血液由血浆和血细胞（红细胞/白细胞/血小板）组成。血管：动脉（离心、壁厚）、静脉（回心、瓣膜）、毛细血管（物质交换）。心脏四腔：左心房/左心室/右心房/右心室。体循环：左心室→全身→右心房。肺循环：右心室→肺→左心房。"),
    ("人体呼吸系统", "呼吸道：鼻→咽→喉→气管→支气管→肺。肺泡是气体交换场所：壁薄、丰富毛细血管。吸气：膈肌收缩、胸腔扩大。呼气：膈肌舒张、胸腔缩小。"),
    ("神经系统与反射", "神经元是基本单位。反射弧：感受器→传入神经→神经中枢→传出神经→效应器。条件反射（后天学习）vs 非条件反射（先天）。"),
    ("传染病与免疫", "病原体：细菌/病毒/寄生虫等。传播三环节：传染源→传播途径→易感人群。免疫三道防线：皮肤黏膜（第一道）、杀菌物质+吞噬细胞（第二道）、免疫器官+免疫细胞（第三道，特异性免疫）。"),
]

GEOGRAPHY_MODELS = [
    ("地球与地球仪", "平均半径6371km，赤道周长约4万km，表面积5.1亿km²。地轴是自转假想轴。经纬网定位：赤道0°纬线分南北半球，本初子午线0°经线分东西经。"),
    ("地图三要素", "比例尺（图上距离/实地距离）、方向（指向标/经纬网/一般上北下南）、图例和注记。比例尺越大，范围越小，内容越详细。"),
    ("陆地和海洋", "七大洲（亚洲最大、大洋洲最小）：亚非北南美，南极欧大洋。四大洋（太平洋最大、北冰洋最小）。板块构造学说：六大板块交界处多火山地震。"),
    ("天气与气候", "天气：短时间大气状况（晴雨温风）。气候：多年平均天气特征。气温日较差/年较差。降水类型：对流雨/地形雨/锋面雨。影响气候因素：纬度、海陆、地形、洋流。"),
    ("世界人口", "人口自然增长率=出生率-死亡率。人口密集区：东亚、南亚、欧洲西部、北美洲东部。人口问题：增长过快（资源紧张）vs 过慢（老龄化）。三大人种：白种/黄种/黑种。"),
    ("中国地理概况", "领土面积约960万km²，世界第三。34个省级行政区：23省、5自治区、4直辖市、2特别行政区。地势西高东低，三级阶梯。人口分布：东多西少（胡焕庸线）。"),
    ("中国气候", "气候类型：温带季风（北方）、亚热带季风（南方）、温带大陆性（西北）、高原山地（青藏）。季风区与非季风区以大兴安岭-阴山-贺兰山-巴颜喀拉山-冈底斯山为界。秦岭-淮河：0°C等温线、800mm等降水量线。"),
    ("中国自然资源", "土地类型：耕地（东部平原）、林地（东北/西南）、草地（西部）、难以利用（西北）。水资源分布：南多北少、东多西少。南水北调工程。能源：煤炭（山西/陕西）、石油（大庆/胜利）、水能（西南）。"),
    ("中国经济发展", "农业：南水稻北小麦，东耕西牧。工业：四大工业基地（辽中南、京津唐、长江三角洲、珠江三角洲）。交通：五纵三横铁路网。高新技术产业：中关村、深圳等。"),
    ("世界区域地理", "东南亚：热带经济作物、马六甲海峡。中东：石油丰富、淡水缺乏、三洲五海之地。欧洲西部：发达国家密集、畜牧业发达。撒哈拉以南非洲：单一商品经济、人口增长快。"),
]

HISTORY_MODELS = [
    ("史前时期", "元谋人（最早，约170万年前）、北京人（约70-20万年前，学会用火）。河姆渡人（长江流域，干栏式建筑、水稻）。半坡人（黄河流域，半地穴式建筑、种粟）。炎黄联盟→华夏族形成。"),
    ("夏商周", "夏朝（禹建立，世袭制取代禅让制）。商朝（甲骨文、青铜器，司母戊鼎/后母戊鼎）。西周（分封制、宗法制、礼乐制）。春秋五霸、战国七雄。铁器牛耕出现→生产力大发展。"),
    ("秦统一中国", "秦始皇统一六国（前221年）。中央集权：皇帝制、三公九卿。地方：郡县制。统一文字（小篆）、货币（半两钱）、度量衡。修长城（抵御匈奴）。焚书坑儒。"),
    ("秦汉时期", "西汉：汉高祖休养生息→文景之治→汉武帝大一统（推恩令、独尊儒术、盐铁专营）。丝绸之路（张骞通西域）。东汉：光武中兴→外戚宦官交替专权→黄巾起义。"),
    ("三国两晋南北朝", "官渡之战（曹操统一北方）→赤壁之战（三国鼎立）→魏蜀吴。西晋短暂统一→八王之乱→五胡内迁→南北朝对峙。孝文帝改革（汉化政策）。《齐民要术》《水经注》。"),
    ("隋唐时期", "隋朝：统一、大运河、科举制创立。唐朝：贞观之治（李世民）→开元盛世（李隆基）。三省六部制、科举完善。民族关系：文成公主入藏。安史之乱→藩镇割据→唐末黄巢起义。"),
    ("宋元时期", "北宋：杯酒释兵权、重文轻武、与辽澶渊之盟。南宋：偏安江南、岳飞抗金。经济：商业繁荣（交子）、经济重心南移。元朝：行省制度、宣政院管西藏、澎湖巡检司管台湾。四大发明。"),
    ("明清时期", "明朝：朱元璋废丞相、设厂卫、郑和下西洋、八股取士、闭关锁国。清朝：康乾盛世、军机处、文字狱、收复台湾（1684年设府）、签订《尼布楚条约》。鸦片战争前危机。"),
    ("中国近代史开端", "鸦片战争（1840-1842）：《南京条约》割香港岛、五口通商、协定关税。太平天国运动（1851-1864）。第二次鸦片战争：火烧圆明园。洋务运动（自强求富）。甲午战争：《马关条约》。戊戌变法（百日维新）。"),
    ("辛亥革命与新文化运动", "辛亥革命（1911）：孙中山、三民主义、推翻帝制、建立民国。新文化运动（1915）：民主科学、打倒孔家店。五四运动（1919）：新民主主义革命开端。中共成立（1921）。"),
]

CHEMISTRY_MODELS = [
    ("物质的变化与性质", "物理变化：无新物质生成（形变/相变）。化学变化：有新物质生成（燃烧/锈蚀）。物理性质：色味态、熔点沸点、密度。化学性质：可燃性、稳定性、酸性碱性。"),
    ("空气与氧气", "空气成分：N₂78%、O₂21%、稀有气体0.94%、CO₂0.03%。氧气制取：加热KMnO₄/分解H₂O₂（MnO₂催化）。氧气性质：支持燃烧、供给呼吸。燃烧条件：可燃物+氧气+温度达着火点。"),
    ("水与溶液", "水的组成：电解水产生H₂:O₂=2:1（体积比）。溶液：均一稳定混合物。溶解度：一定温度下100g溶剂中最多溶解溶质的质量。溶质质量分数=溶质质量/溶液质量×100%。"),
    ("碳和碳的氧化物", "碳单质：金刚石（最硬）、石墨（能导电）、C₆₀。CO₂：灭火、光合作用原料、温室气体（固体干冰）。CO：可燃、有毒（与血红蛋白结合）、还原性（冶铁）。"),
    ("金属与金属材料", "金属物理共性：导电导热延展性、金属光泽。化学性质：与O₂反应、与酸反应（置换）、与盐反应（金属活动性顺序 K Ca Na Mg Al Zn Fe Sn Pb (H) Cu Hg Ag Pt Au）。炼铁：CO还原铁矿石。"),
    ("酸碱盐", "酸：H⁺ + 酸根（盐酸HCl、硫酸H₂SO₄）。碱：OH⁻ + 金属离子（NaOH、Ca(OH)₂）。盐：金属离子+酸根（NaCl、Na₂CO₃）。pH<7酸性，pH>7碱性。中和反应：酸+碱→盐+水。"),
    ("化学方程式与计算", "质量守恒定律：化学反应前后原子种类/数目/质量不变。化学方程式书写：反应物→生成物，配平，标注条件/状态。计算：设未知数→写方程→找关系→列比例→求解。"),
    ("微粒构成物质", "分子：保持物质化学性质的最小粒子。原子：化学变化中的最小粒子。离子：带电的原子（Na⁺、Cl⁻）。元素：质子数相同的一类原子的总称。元素周期表：7个周期、18个族。"),
]


def ingest_biology(dry_run: bool) -> list[dict]:
    """入库生物概念（人教版 七年级~八年级）。"""
    results = []
    for title, text in BIOLOGY_MODELS:
        results.append(run_pipeline(
            kind="concept", title=f"生物：{title}", text=text,
            slug=f"bio-{title[:8]}", tags=["生物", "人教版", "七年级~八年级"],
            dry_run=dry_run,
        ))
    return results


def ingest_geography(dry_run: bool) -> list[dict]:
    """入库地理概念（人教版 七年级~八年级）。"""
    results = []
    for title, text in GEOGRAPHY_MODELS:
        results.append(run_pipeline(
            kind="concept", title=f"地理：{title}", text=text,
            slug=f"geo-{title[:8]}", tags=["地理", "人教版", "七年级~八年级"],
            dry_run=dry_run,
        ))
    return results


def ingest_history(dry_run: bool) -> list[dict]:
    """入库历史概念（统编版 七年级~八年级）。"""
    results = []
    for title, text in HISTORY_MODELS:
        results.append(run_pipeline(
            kind="concept", title=f"历史：{title}", text=text,
            slug=f"hist-{title[:8]}", tags=["历史", "统编版", "七年级~八年级"],
            dry_run=dry_run,
        ))
    return results


def ingest_chemistry(dry_run: bool) -> list[dict]:
    """入库化学概念（人教版 九年级）。"""
    results = []
    for title, text in CHEMISTRY_MODELS:
        results.append(run_pipeline(
            kind="concept", title=f"化学：{title}", text=text,
            slug=f"chem-{title[:8]}", tags=["化学", "人教版", "九年级"],
            dry_run=dry_run,
        ))
    return results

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
    parser.add_argument("--subject", choices=["math", "chinese", "english", "physics",
                        "biology", "geography", "history", "chemistry"],
                        help="只入库指定科目")
    parser.add_argument("--dry-run", action="store_true", help="预览不入库")
    args = parser.parse_args()

    all_results = []

    subjects = []
    if args.subject:
        subjects = [args.subject]
    else:
        subjects = ["math", "chinese", "physics", "english", "biology", "geography", "history", "chemistry"]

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
        elif subj == "biology":
            all_results += ingest_biology(args.dry_run)
        elif subj == "geography":
            all_results += ingest_geography(args.dry_run)
        elif subj == "history":
            all_results += ingest_history(args.dry_run)
        elif subj == "chemistry":
            all_results += ingest_chemistry(args.dry_run)

    # 统计
    ok = sum(1 for r in all_results if r.get("status") == "ok")
    errors = sum(1 for r in all_results if r.get("status") == "error")
    dry = sum(1 for r in all_results if r.get("status") == "dry-run")

    print(f"\n{'='*50}")
    print(f"  完成：成功 {ok} / 失败 {errors} / 预览 {dry} / 总计 {len(all_results)}")
    print(f"{'='*50}")


if __name__ == "__main__":
    main()
