# -*- coding: utf-8 -*-
"""生成回顾性开题报告 PPT（清新简洁风）。

按项目开始前的视角，用已完成项目的素材回述开题时的思路。
风格：浅色清爽底 + 明亮强调色，正式答辩用，颜色略克制。

运行：python tools/make_opening_ppt.py
注意：本文件字符串一律用「」做引号，不使用 ASCII 双引号。
"""

import os

from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.util import Inches, Pt

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FIG = os.path.join(ROOT, "seckill-order-queue", "docs", "figures")
OUT_DIR = os.path.join(ROOT, "reports")
OUT = os.path.join(OUT_DIR, "开题报告-电商秒杀订单队列优化.pptx")

# ---------------------------------------------------------------- 清新配色
BG = RGBColor(0xFB, 0xFB, 0xF7)      # 米白底
INK = RGBColor(0x2B, 0x3A, 0x4A)     # 深墨
TEAL = RGBColor(0x17, 0x74, 0x66)    # 主色 青绿
TEAL_D = RGBColor(0x0E, 0x53, 0x50)  # 深青
CORAL = RGBColor(0xE8, 0x6A, 0x5C)   # 强调 珊瑚橙
CORAL_D = RGBColor(0xC9, 0x51, 0x43)
AMBER = RGBColor(0xE9, 0xA9, 0x3A)   # 点缀 琥珀
MUTED = RGBColor(0x6B, 0x7A, 0x86)   # 次要文字
PALE = RGBColor(0xE9, 0xF0, 0xED)    # 极浅青灰卡片
PALE_C = RGBColor(0xFB, 0xF0, 0xEC)  # 极浅珊瑚卡片
WHITE = RGBColor(0xFF, 0xFF, 0xFF)

FONT = "Microsoft YaHei"
W, H = 13.333, 7.5

prs = Presentation()
prs.slide_width = Inches(W)
prs.slide_height = Inches(H)
BLANK = prs.slide_layouts[6]


def rect(slide, x, y, w, h, fill=None, line=None, lw=1.0,
         shape=MSO_SHAPE.RECTANGLE):
    s = slide.shapes.add_shape(shape, Inches(x), Inches(y), Inches(w), Inches(h))
    if fill is None:
        s.fill.background()
    else:
        s.fill.solid()
        s.fill.fore_color.rgb = fill
    if line is None:
        s.line.fill.background()
    else:
        s.line.color.rgb = line
        s.line.width = Pt(lw)
    s.shadow.inherit = False
    s.text_frame.word_wrap = True
    return s


def tbox(slide, x, y, w, h, anchor=MSO_ANCHOR.TOP):
    s = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = s.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = anchor
    tf.margin_left = 0
    tf.margin_right = 0
    tf.margin_top = 0
    tf.margin_bottom = 0
    return tf


def par(tf, first=False, space_before=0, space_after=0, align=PP_ALIGN.LEFT,
        line_spacing=1.2):
    p = tf.paragraphs[0] if first else tf.add_paragraph()
    p.space_before = Pt(space_before)
    p.space_after = Pt(space_after)
    p.alignment = align
    p.line_spacing = line_spacing
    return p


def run(p, text, size=14, bold=False, color=INK, italic=False):
    r = p.add_run()
    r.text = text
    r.font.size = Pt(size)
    r.font.bold = bold
    r.font.italic = italic
    r.font.color.rgb = color
    r.font.name = FONT
    return r


def pageno(slide, idx, total):
    tf = tbox(slide, 12.6, 7.02, 0.6, 0.4)
    p = par(tf, first=True, align=PP_ALIGN.RIGHT)
    run(p, f"{idx} / {total}", size=9, color=MUTED)


def slide_base(total, idx=None):
    """清新型母版：左上角小色块 + 右下角页码。"""
    s = prs.slides.add_slide(BLANK)
    rect(s, 0.0, 0.0, 0.18, H, fill=TEAL)
    rect(s, 0.0, 0.0, W, 0.12, fill=TEAL)
    if idx:
        pageno(s, idx, total)
    return s


def kicker_title(slide, kicker, title, sub=None):
    """每页统一的栏目名 + 大标题。"""
    tf = tbox(slide, 0.7, 0.42, 11.9, 1.0)
    p = par(tf, first=True)
    run(p, kicker, size=13, bold=True, color=TEAL)
    p2 = par(tf, space_before=2)
    run(p2, title, size=26, bold=True, color=INK)
    if sub:
        p3 = par(tf, space_before=4)
        run(p3, sub, size=12, color=MUTED)
    rect(slide, 0.72, 1.52, 1.7, 0.045, fill=CORAL)


def bullet_block(tf, items, size=14, gap=8, color=INK, line_spacing=1.35,
                 dot=TEAL, dot_size=7):
    """带圆点的条目列表。items: [(text)], 允许 ('·', text) 变体。"""
    first = True
    for it in items:
        p = par(tf, first=first, space_after=gap, line_spacing=line_spacing)
        first = False
        if isinstance(it, tuple):
            mark, text = it
            run(p, mark + " ", size=dot_size, bold=True, color=dot)
            run(p, text, size=size, color=color)
        else:
            run(p, "● ", size=dot_size, bold=True, color=dot)
            run(p, it, size=size, color=color)


def card(slide, x, y, w, h, fill=PALE, line=None):
    """圆角卡片。"""
    return rect(slide, x, y, w, h, fill=fill, line=line,
                shape=MSO_SHAPE.ROUNDED_RECTANGLE)


# ..................................................... 第 1 页 封面
def cover():
    s = slide_base(9, None)
    circ = s.shapes.add_shape(MSO_SHAPE.OVAL, Inches(10.6), Inches(-1.6),
                              Inches(4.4), Inches(4.4))
    circ.fill.solid(); circ.fill.fore_color.rgb = PALE; circ.line.fill.background()
    circ.shadow.inherit = False
    circ2 = s.shapes.add_shape(MSO_SHAPE.OVAL, Inches(-1.4), Inches(5.2),
                               Inches(3.0), Inches(3.0))
    circ2.fill.solid(); circ2.fill.fore_color.rgb = PALE_C; circ2.line.fill.background()
    circ2.shadow.inherit = False
    tf = tbox(s, 1.2, 2.1, 10.9, 3.2)
    p = par(tf, first=True, align=PP_ALIGN.CENTER)
    run(p, "2026-2027 学年第一学期  ·  《编程能力提升》期末项目开题", size=13, color=TEAL, bold=True)
    p = par(tf, space_before=18, align=PP_ALIGN.CENTER)
    run(p, "电商「秒杀」系统的订单处理队列优化", size=34, bold=True, color=INK)
    p = par(tf, space_before=10, align=PP_ALIGN.CENTER)
    run(p, "Seckill Order-Processing Queue Optimization", size=14, italic=True, color=MUTED)
    p = par(tf, space_before=30, align=PP_ALIGN.CENTER)
    run(p, "小组成员：石望成（组长） · 朱康萌", size=15, bold=True, color=TEAL_D)
    p = par(tf, space_before=2, align=PP_ALIGN.CENTER)
    run(p, "网络空间安全专业", size=12, color=MUTED)
    p = par(tf, space_before=22, align=PP_ALIGN.CENTER)
    run(p, "开题报告", size=12, color=MUTED)


# ..................................................... 第 2 页 目录
def toc():
    s = slide_base(9, 2)
    kicker_title(s, "CONTENTS", "目录")
    entries = [
        ("01", "选题背景与研究目标", "为什么做 · 三条设计红线"),
        ("02", "技术选型与技术路线", "Java 21 + JUC 组件选型"),
        ("03", "系统总体架构设计思路", "核心链路与可观测性"),
        ("04", "实验设计与评测方案", "7 组实验 · 3 个评测口径"),
        ("05", "进度计划与人员分工", "阶段安排 · 分工划分"),
        ("06", "预期成果与风险预案", "可交付物 · 主要风险"),
    ]
    x0, y0 = 1.0, 2.45
    for i, (num, title, sub) in enumerate(entries):
        col, row = i % 2, i // 2
        x = x0 + col * 6.1
        y = y0 + row * 1.5
        card(s, x, y, 5.75, 1.28, fill=PALE if row % 2 == 0 else PALE_C)
        tf = tbox(s, x + 0.25, y + 0.18, 5.3, 0.95)
        p = par(tf, first=True)
        run(p, num + "   ", size=20, bold=True, color=CORAL)
        run(p, title, size=16, bold=True, color=INK)
        p2 = par(tf, space_before=2)
        run(p2, sub, size=11, color=MUTED)


# ..................................................... 第 3 页 选题背景与研究目标
def topic():
    s = slide_base(9, 3)
    kicker_title(s, "选题背景 · 研究目标", "为什么选这个题，要解决什么")
    # 左：背景
    card(s, 0.7, 1.85, 6.0, 4.6, fill=PALE)
    tf = tbox(s, 0.95, 2.05, 5.5, 4.2)
    p = par(tf, first=True); run(p, "选题背景", size=16, bold=True, color=TEAL_D)
    bullet_block(tf, [
        "电商秒杀在极短时间内涌入海量并发请求，是典型的「高并发 + 强一致」场景",
        "订单处理是秒杀的瓶颈：扣库存、建单、落库都集中在同一批请求上",
        "题目聚焦「订单处理队列」这一单点，研究队列与并发结构的选型与优化",
    ], size=12.5, gap=10)
    # 右：研究目标
    card(s, 6.95, 1.85, 5.7, 4.6, fill=PALE_C)
    tf = tbox(s, 7.2, 2.05, 5.2, 4.2)
    p = par(tf, first=True); run(p, "研究目标 · 三条红线", size=16, bold=True, color=CORAL_D)
    bullet_block(tf, [
        "Ⅰ  绝不超卖：库存扣减原子，宁拒不多卖",
        "Ⅱ  组件可替换：队列/库存/去重/限流都可独立对比",
        "Ⅲ  必须可观测：采样低开销、可开关，不污染被测对象",
    ], size=12.5, gap=10)
    # 底部一句主旨
    tf = tbox(s, 0.7, 6.55, 11.9, 0.7)
    p = par(tf, first=True, align=PP_ALIGN.CENTER)
    run(p, "一句话主旨：", size=13, bold=True, color=TEAL)
    run(p, "把「秒杀」的激烈并发挡在后端队列之外，让订单处理既快又不乱。", size=13, color=INK)


# ..................................................... 第 4 页 技术选型
def tech():
    s = slide_base(9, 4)
    kicker_title(s, "技术选型 · 技术路线", "Java 21 + JUC，组件各自做成可替换实验单元")
    card(s, 0.7, 1.9, 5.9, 1.7, fill=PALE)
    tf = tbox(s, 0.95, 2.05, 5.4, 1.4)
    p = par(tf, first=True); run(p, "语言 / 运行环境", size=15, bold=True, color=TEAL_D)
    p2 = par(tf, space_before=5)
    run(p2, "Java 21（LTS）· JUC 并发工具 · H2 内嵌数据库 · Maven", size=12, color=INK)
    card(s, 6.75, 1.9, 5.9, 1.7, fill=PALE_C)
    tf = tbox(s, 7.0, 2.05, 5.4, 1.4)
    p = par(tf, first=True); run(p, "并发模型", size=15, bold=True, color=CORAL_D)
    p2 = par(tf, space_before=5)
    run(p2, "生产者-消费者队列 + 固定线程池消费者 + 时延直方图采样", size=12, color=INK)
    labs = [
        ("任务队列", "Array / LinkedBlocking / LinkedTransfer / 自写 MPSC 环形", PALE),
        ("库存扣减", "synchronized / ReentrantLock / StampedLock / CAS / LongAdder（含 unsafe 反例）", PALE),
        ("去重", "ConcurrentHashMap 精确去重 / 布隆过滤器", PALE),
        ("限流", "令牌桶 / 滑动窗口", PALE),
        ("存储", "内存 / H2（真实落库与对账）", PALE),
    ]
    y = 3.85
    for lab, d, c in labs:
        card(s, 0.7, y, 11.93, 0.6, fill=c)
        tf = tbox(s, 0.95, y + 0.08, 3.1, 0.5)
        p = par(tf, first=True); run(p, lab, size=11.5, bold=True, color=TEAL_D)
        tf2 = tbox(s, 3.7, y + 0.08, 8.7, 0.5)
        p2 = par(tf2, first=True); run(p2, d, size=11.5, color=INK)
        y += 0.52


# ..................................................... 第 5 页 系统架构
def arch():
    s = slide_base(9, 5)
    kicker_title(s, "系统总体架构设计思路", "核心链路六步，失败分支各自补偿")
    steps = ["限流", "去重", "扣库存", "建单入队", "消费落库", "扫超时"]
    x = 0.7
    for i, st in enumerate(steps):
        card(s, x, 2.0, 1.7, 0.9, fill=TEAL if i == 3 else PALE)
        tf = tbox(s, x, 2.16, 1.7, 0.6)
        p = par(tf, first=True, align=PP_ALIGN.CENTER)
        run(p, st, size=13, bold=True, color=WHITE if i == 3 else TEAL_D)
        if i < 5:
            t2 = tbox(s, x + 1.7, 2.24, 0.32, 0.5)
            p2 = par(t2, first=True, align=PP_ALIGN.CENTER); run(p2, "→", size=14, bold=True, color=CORAL)
        x += 1.7 + 0.36
    tf = tbox(s, 0.7, 3.05, 11.9, 0.5)
    p = par(tf, first=True, align=PP_ALIGN.CENTER)
    run(p, "②③④ 是核心临界区：去重、扣减、建单都必须原子，入队失败要回补库存。", size=12.5, color=MUTED)
    cards = [
        ("入队失败", "if ( !queue.offer(task) ) { stock.restore(); } 队列满即回补，快速拒绝", PALE),
        ("库存不足", "扣减失败直接返回「已售罄」，不进入队列，避免无效占用", PALE),
        ("超时未消费", "订单表扫描超时项置「关闭」，库存回补，始终保持对账等式", PALE),
    ]
    for i, (t, d, c) in enumerate(cards):
        x = 0.7 + i * 4.15
        card(s, x, 3.7, 3.9, 1.9, fill=c)
        tf = tbox(s, x + 0.25, 3.85, 3.4, 1.6)
        p = par(tf, first=True); run(p, t, size=14, bold=True, color=CORAL_D)
        p2 = par(tf, space_before=6, line_spacing=1.3); run(p2, d, size=11.5, color=INK)
    card(s, 0.7, 5.85, 7.6, 1.1, fill=PALE)
    tf = tbox(s, 0.95, 6.0, 7.1, 0.85)
    p = par(tf, first=True)
    run(p, "可观测性：", size=12.5, bold=True, color=TEAL_D)
    run(p, "用时延直方图 + 队列深度 + 分阶段计数；采样可开关，避免观测污染性能", size=12, color=INK)
    card(s, 8.5, 5.85, 4.13, 1.1, fill=PALE_C)
    tf = tbox(s, 8.75, 6.0, 3.6, 0.85)
    p = par(tf, first=True)
    run(p, "对账恒等式", size=12.5, bold=True, color=CORAL_D)
    p2 = par(tf, space_before=3)
    run(p2, "剩余 + 已售 + 已关 + 死信 = 初始", size=11, color=INK)


# ..................................................... 第 6 页 实验设计
def experiment():
    s = slide_base(9, 6)
    kicker_title(s, "实验设计与评测方案", "7 组实验 · 两个评测口径 · 坚持用数据下结论")
    cols = [
        ("评测口径", ["总请求吞吐 tps（含被拒）", "有效成交吞吐 order_tps", "一致性判据（不超卖·不重复）"], PALE),
        ("微基准", ["E1 队列吞吐 / 背压重试", "E3 线程池规模", "E2 库存扣减五种实现"], PALE_C),
        ("端到端", ["E4 限流   E5 去重", "E6 正确性（故障注入）", "E7 极端流量冲击"], PALE),
    ]
    x = 0.7
    for title, items, c in cols:
        card(s, x, 1.95, 3.9, 3.7, fill=c)
        tf = tbox(s, x + 0.25, 2.1, 3.4, 3.4)
        p = par(tf, first=True); run(p, title, size=15, bold=True, color=TEAL_D)
        bullet_block(tf, items, size=12, gap=9)
        x += 4.15
    tf = tbox(s, 0.7, 5.9, 11.9, 1.2)
    p = par(tf, first=True)
    run(p, "一个关键设计：", size=13, bold=True, color=TEAL)
    p2 = par(tf, space_before=4, line_spacing=1.3)
    run(p2, "观测本身也可能污染被测对象——因此评测指标同样要被「实验」验证（例如队列深度采样对无界队列的性能反向影响）。",
        size=12.5, color=INK)


# ..................................................... 第 7 页 进度计划与分工
def schedule():
    s = slide_base(9, 7)
    kicker_title(s, "进度计划与人员分工", "阶段安排 + 双人分工")
    stages = [
        ("阶段 1", "方案设计", "拆解题目、三条红线、实验矩阵设计"),
        ("阶段 2", "核心引擎", "限流/去重/扣减/队列/落库 + 单测"),
        ("阶段 3", "实验执行", "99 组配置采集 + 数据分析"),
        ("阶段 4", "面板与演示", "Web 监控面板 + 现场 demo + 报告"),
    ]
    for i, (ph, t, d) in enumerate(stages):
        x = 0.7 + i * 3.15
        card(s, x, 2.0, 2.9, 2.5, fill=PALE if i % 2 == 0 else PALE_C)
        tf = tbox(s, x + 0.22, 2.18, 2.5, 2.2)
        p = par(tf, first=True); run(p, ph, size=11, bold=True, color=CORAL)
        p2 = par(tf, space_before=3); run(p2, t, size=15, bold=True, color=INK)
        p3 = par(tf, space_before=8, line_spacing=1.3); run(p3, d, size=11.5, color=MUTED)
    divs = [
        ("石望成（组长）", "题目拆解 · 核心引擎 · E1~E5 实验 · 报告第 2 章", PALE),
        ("朱康萌", "Web 面板 · MPSC 队列 · E6/E7 · 图表与报告 3/4 章", PALE_C),
    ]
    for i, (who, d, c) in enumerate(divs):
        y = 4.85 + i * 1.0
        card(s, 0.7, y, 11.93, 0.85, fill=c)
        tf = tbox(s, 0.95, y + 0.1, 3.4, 0.7)
        p = par(tf, first=True); run(p, who, size=13, bold=True, color=TEAL_D)
        tf2 = tbox(s, 4.2, y + 0.1, 8.2, 0.7)
        p2 = par(tf2, first=True); run(p2, d, size=11.5, color=INK)


# ..................................................... 第 8 页 预期成果与风险
def outcome():
    s = slide_base(9, 8)
    kicker_title(s, "预期成果与风险预案", "可交付物 + 主要风险提前想清楚")
    card(s, 0.7, 1.95, 6.0, 4.3, fill=PALE)
    tf = tbox(s, 0.95, 2.1, 5.5, 4.0)
    p = par(tf, first=True); run(p, "预期成果", size=15, bold=True, color=TEAL_D)
    bullet_block(tf, [
        "可运行的秒杀订单处理引擎 + Web 监控面板",
        "可对比的组件选型实验与数据（队列/库存/去重/限流）",
        "GB8567 格式项目开发总结报告",
        "周度进度汇报 PPT + 现场可跑 demo",
    ], size=12, gap=9)
    card(s, 6.95, 1.95, 5.7, 4.3, fill=PALE_C)
    tf = tbox(s, 7.2, 2.1, 5.2, 4.0)
    p = par(tf, first=True); run(p, "主要风险与预案", size=15, bold=True, color=CORAL_D)
    bullet_block(tf, [
        ("观测污染：", "评测指标本身可能改变被测对象 → 采样可开关、双跑对照"),
        ("选型不确定：", "哪种队列/扣减最快事前难定 → 组件接口化，先测后选"),
        ("极端流量不稳定：", "超卖属概率事件 → 写探针放大复现，结论用数据说话"),
    ], size=11.5, gap=9)


# ..................................................... 第 9 页 结束
def end():
    s = slide_base(9, 9)
    circ = s.shapes.add_shape(MSO_SHAPE.OVAL, Inches(10.8), Inches(-1.4),
                              Inches(4.0), Inches(4.0))
    circ.fill.solid(); circ.fill.fore_color.rgb = PALE; circ.line.fill.background()
    circ.shadow.inherit = False
    tf = tbox(s, 1.2, 2.6, 10.9, 2.2)
    p = par(tf, first=True, align=PP_ALIGN.CENTER)
    run(p, "敬请各位老师、同学指正！", size=28, bold=True, color=INK)
    p = par(tf, space_before=14, align=PP_ALIGN.CENTER)
    run(p, "谢谢观看", size=16, color=MUTED)
    p = par(tf, space_before=26, align=PP_ALIGN.CENTER)
    run(p, "电商「秒杀」系统的订单处理队列优化  ·  开题报告", size=12, color=TEAL)


# ..................................................... main
def main():
    cover()
    toc()
    topic()
    tech()
    arch()
    experiment()
    schedule()
    outcome()
    end()
    os.makedirs(OUT_DIR, exist_ok=True)
    prs.save(OUT)
    print("已生成", OUT, "共", len(prs.slides._sldIdLst), "页")


if __name__ == "__main__":
    main()