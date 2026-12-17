# -*- coding: utf-8 -*-
"""生成课堂项目汇报 PPT（10 分钟双人陈述，含逐页讲稿备注）。

运行：python tools/make_final_ppt.py
数据与论点全部来自 seckill-order-queue/docs/03-实验分析.md 与项目报告。
"""

import os

from PIL import Image
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.util import Inches, Pt

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FIG = os.path.join(ROOT, "seckill-order-queue", "docs", "figures")
OUT_DIR = os.path.join(ROOT, "reports")
OUT = os.path.join(OUT_DIR, "课堂项目汇报-秒杀订单队列优化.pptx")

INK = RGBColor(0x14, 0x1C, 0x28)
ACCENT = RGBColor(0x1F, 0x4E, 0x79)
BLUE = RGBColor(0x4D, 0x6B, 0xFE)
WARM = RGBColor(0xB0, 0x3A, 0x2E)
MUTED = RGBColor(0x6B, 0x76, 0x84)
LIGHT = RGBColor(0xF1, 0xF4, 0xF8)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)
LINE = RGBColor(0xD5, 0xDD, 0xE5)
SOFT = RGBColor(0x44, 0x50, 0x5E)

FONT = "Microsoft YaHei"
W, H = 13.333, 7.5

prs = Presentation()
prs.slide_width = Inches(W)
prs.slide_height = Inches(H)
BLANK = prs.slide_layouts[6]


# ---------------------------------------------------------------- 基础绘图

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
        line_spacing=1.18):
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


def slide(title=None, kicker=None):
    s = prs.slides.add_slide(BLANK)
    if kicker:
        tf = tbox(s, 0.85, 0.40, 10.5, 0.3)
        run(par(tf, first=True), kicker, 11.5, True, ACCENT)
    if title:
        tf = tbox(s, 0.85, 0.68, 11.9, 0.62)
        run(par(tf, first=True), title, 25, True, INK)
        rect(s, 0.87, 1.38, 0.92, 0.045, fill=ACCENT)
    return s


def pageno(s, n):
    tf = tbox(s, 11.9, 6.95, 0.9, 0.3)
    run(par(tf, first=True, align=PP_ALIGN.RIGHT), f"{n:02d}", 10.5, False, MUTED)


def pic(s, name, x, y, w):
    path = os.path.join(FIG, name)
    iw, ih = Image.open(path).size
    h = w * ih / iw
    s.shapes.add_picture(path, Inches(x), Inches(y), width=Inches(w))
    return h


def caption(s, x, y, w, text):
    tf = tbox(s, x, y, w, 0.32)
    run(par(tf, first=True, align=PP_ALIGN.CENTER), text, 9.5, False, MUTED)


def table(slide, x, y, w, rows, col_w, header=True, fs=11.5,
          row_h=0.42, head_fill=ACCENT, alt=True):
    n_r, n_c = len(rows), len(rows[0])
    gt = slide.shapes.add_table(n_r, n_c, Inches(x), Inches(y),
                                Inches(w), Inches(row_h * n_r)).table
    gt.first_row = header
    for j, cw in enumerate(col_w):
        gt.columns[j].width = Inches(w * cw / sum(col_w))
    for i in range(n_r):
        gt.rows[i].height = Inches(row_h)
        for j in range(n_c):
            cell = gt.cell(i, j)
            cell.text = ""
            cell.margin_left = Inches(0.09)
            cell.margin_right = Inches(0.07)
            cell.margin_top = Inches(0.02)
            cell.margin_bottom = Inches(0.02)
            cell.vertical_anchor = MSO_ANCHOR.MIDDLE
            cell.fill.solid()
            if header and i == 0:
                cell.fill.fore_color.rgb = head_fill
            elif alt and i % 2 == 0:
                cell.fill.fore_color.rgb = LIGHT
            else:
                cell.fill.fore_color.rgb = WHITE
            tf = cell.text_frame
            tf.word_wrap = True
            p = tf.paragraphs[0]
            p.alignment = PP_ALIGN.LEFT
            r = p.add_run()
            r.text = str(rows[i][j])
            r.font.size = Pt(fs)
            r.font.name = FONT
            r.font.bold = (header and i == 0) or (j == 0 and header)
            r.font.color.rgb = WHITE if (header and i == 0) else INK
    return gt


def notes(s, text):
    s.notes_slide.notes_text_frame.text = text


def card(s, x, y, w, h, tag, head, body, tag_color=ACCENT, fs_head=15,
         fs_body=11.5):
    """浅底信息卡：小标签 + 标题 + 正文。"""
    rect(s, x, y, w, h, fill=LIGHT)
    rect(s, x, y, 0.06, h, fill=tag_color)
    tf = tbox(s, x + 0.28, y + 0.16, w - 0.48, 0.26)
    run(par(tf, first=True), tag, 10, True, tag_color)
    tf = tbox(s, x + 0.28, y + 0.46, w - 0.48, 0.4)
    run(par(tf, first=True), head, fs_head, True, INK)
    tf = tbox(s, x + 0.28, y + 0.92, w - 0.48, h - 1.05)
    p = par(tf, first=True, line_spacing=1.42)
    run(p, body, fs_body, False, SOFT)


def takeaway(s, x, y, w, h, label, text, color=BLUE):
    rect(s, x, y, w, h, fill=WHITE, line=color, lw=1.25)
    tf = tbox(s, x + 0.25, y + 0.13, w - 0.5, 0.3)
    run(par(tf, first=True), label, 10.5, True, color)
    tf = tbox(s, x + 0.25, y + 0.44, w - 0.5, h - 0.52)
    run(par(tf, first=True, line_spacing=1.36), text, 12.5, True, INK)


# ================================================================ 01 封面

s = prs.slides.add_slide(BLANK)
rect(s, 0, 0, W, H, fill=INK)
rect(s, 0, 0, 0.28, H, fill=BLUE)

tf = tbox(s, 1.15, 1.15, 10.0, 0.35)
run(par(tf, first=True), "编程能力提升 · 期末项目课堂汇报", 13, True,
    RGBColor(0x9D, 0xB0, 0xD8))

tf = tbox(s, 1.15, 1.95, 10.8, 1.9)
p = par(tf, first=True, line_spacing=1.12)
run(p, "电商「秒杀」系统的", 38, True, WHITE)
p2 = par(tf, space_before=2, line_spacing=1.12)
run(p2, "订单处理队列优化", 38, True, WHITE)

rect(s, 1.17, 4.22, 1.5, 0.05, fill=BLUE)

tf = tbox(s, 1.15, 4.52, 10.5, 0.5)
run(par(tf, first=True),
    "选题 #15　·　从并发原语选型到端到端正确性验证", 15.5, False,
    RGBColor(0xB6, 0xC2, 0xD0))

tf = tbox(s, 1.15, 5.95, 10.5, 0.9)
p = par(tf, first=True)
run(p, "汇报人：", 12, False, RGBColor(0x8A, 0x96, 0xA4))
run(p, "石望成　朱康萌", 12, True, RGBColor(0xD8, 0xE1, 0xEC))
p = par(tf, space_before=5)
run(p, "指导教师：薛岗　|　Java 21 + JUC　|　2026 年 12 月", 12, False,
    RGBColor(0x8A, 0x96, 0xA4))

notes(s, "各位老师、同学好。我们汇报的题目是电商秒杀系统的订单处理队列优化。"
         "这个项目我们做了七组实验、九十九个配置，今天用十分钟讲清楚四件事："
         "已有方法是什么，我们各自做了什么，验证怎么做的，以及数据告诉了我们什么。"
         "我负责题目拆解、实验矩阵和核心引擎，朱康萌负责 Web 面板、自写环形队列和两组实验。")

# ================================================================ 02 汇报地图

s = slide("汇报内容", "CONTENTS")

items = [
    ("01", "背景及研究现状", "秒杀难在哪 · 已有技术方法与本项目切入点", "石望成"),
    ("02", "个人工作陈述", "石望成：核心引擎与实验框架　|　朱康萌：监控面板与自写队列", "两人各 2 分钟"),
    ("03", "实验或验证情况", "七组 99 个配置 · 单元测试与 E6 正确性实验", "石望成"),
    ("04", "性能分析及说明", "三个反直觉发现 · 默认配置为什么这样选", "朱康萌"),
]

y = 1.85
for num, name, desc, who in items:
    rect(s, 0.87, y, 0.62, 0.62, fill=LIGHT, shape=MSO_SHAPE.OVAL)
    tf = tbox(s, 0.87, y + 0.15, 0.62, 0.36)
    run(par(tf, first=True, align=PP_ALIGN.CENTER), num, 13, True, BLUE)

    tf = tbox(s, 1.72, y + 0.02, 8.6, 0.36)
    run(par(tf, first=True), name, 17, True, INK)
    tf = tbox(s, 1.72, y + 0.38, 8.9, 0.32)
    run(par(tf, first=True), desc, 12, False, MUTED)

    tf = tbox(s, 10.4, y + 0.12, 2.1, 0.4)
    run(par(tf, first=True, align=PP_ALIGN.RIGHT), who, 11.5, True, ACCENT)
    y += 1.05

rect(s, 0.87, 6.25, 11.9, 0.02, fill=LINE)
tf = tbox(s, 0.87, 6.42, 11.9, 0.4)
run(par(tf, first=True),
    "全程约 10 分钟：背景 1.5′ → 个人工作 4′ → 验证 2′ → 性能分析 2.5′",
    11.5, False, MUTED)

notes(s, "先说一下我们怎么分配这十分钟。第一部分背景由我讲，大概一分半；"
         "第二部分个人陈述各两分钟；第三部分实验验证由我讲两分钟；"
         "最后性能分析由朱康萌讲两分半。四段提纲正好对应四页目录。")

# ================================================================ 03 背景

s = slide("背景：秒杀到底难在哪", "01  背景及研究现状")

rect(s, 0.87, 1.80, 5.55, 4.35, fill=LIGHT)
tf = tbox(s, 1.15, 2.02, 5.0, 0.32)
run(par(tf, first=True), "秒杀的业务形态", 11.5, True, ACCENT)

tf = tbox(s, 1.15, 2.45, 5.0, 3.5)
p = par(tf, first=True, line_spacing=1.5)
run(p, "库存 1000 件、瞬时流量 20 万", 17, True, INK)
p = par(tf, space_before=12, line_spacing=1.6)
run(p, "同一时刻挤进来的请求，绝大多数注定失败："
       "要么没货了，要么是重复请求。但系统必须在极短时间内给出明确答复。",
    12.5, False, SOFT)
p = par(tf, space_before=14, line_spacing=1.6)
run(p, "三条硬约束：", 12.5, True, INK)
p = par(tf, space_before=6, line_spacing=1.6)
run(p, "① 绝不超卖　　② 峰值不崩　　③ 事后可对账",
    12.5, False, WARM)

tf = tbox(s, 6.80, 1.80, 5.95, 0.34)
run(par(tf, first=True), "三个技术难点", 11.5, True, ACCENT)

problems = [
    ("并发正确性", "库存扣减是「先判断再扣」的条件操作。判断与扣减之间只要有窗口，"
                   "高并发下就必然超卖。"),
    ("瞬时过载", "流量陡增时，同步落库、同步建单会把请求线程堵死。"
                 "需要队列削峰，但队列本身也可能被打满。"),
    ("可观测性", "统计口径不对会给出看似合理、实则错误的数字。"
                 "「吞吐高」不代表卖出货了。"),
]
y = 2.20
for name, body in problems:
    rect(s, 6.80, y + 0.04, 0.055, 0.98, fill=ACCENT)
    tf = tbox(s, 7.03, y, 5.85, 1.1)
    p = par(tf, first=True)
    run(p, name, 14.5, True, INK)
    p = par(tf, space_before=4, line_spacing=1.45)
    run(p, body, 11.5, False, SOFT)
    y += 1.30

pageno(s, 3)

notes(s, "秒杀的本质是什么？库存一千件，二十万人同时抢。绝大多数请求注定失败，"
         "但系统必须在几十毫秒内给出答复。所以难在三点：第一是并发正确性，"
         "库存扣减必须先判断再扣，两步之间只要有窗口就必然超卖；"
         "第二是瞬时过载；第三是可观测性——数字算错了比程序崩了更可怕。")

# ================================================================ 04 研究现状

s = slide("研究现状：已有技术方法与本项目的切入点", "01  背景及研究现状")

rows = [
    ["环节", "已有方法", "价值与代价"],
    ["限流", "令牌桶 / 滑动窗口 / 自适应背压",
     "把无效流量挡在最前面；漏桶与本项目恒定压测下行为接近"],
    ["去重", "ConcurrentHashMap 精确去重 / 布隆过滤器",
     "防重复下单；精确版每次请求都要一次 putIfAbsent，布隆版会误拒"],
    ["扣库存", "synchronized / ReentrantLock / StampedLock / CAS / LongAdder",
     "条件扣减需要原子性；不同原语在不同争用下差异悬殊"],
    ["削峰", "ArrayBlockingQueue / LinkedBlockingQueue / LinkedTransferQueue",
     "有界队列天然背压；无界队列把内存风险藏起来"],
    ["落库", "异步消费 + 订单状态机 + 超时回补 + 死信",
     "性能与一致性的分离；补偿路径是正确性的最后防线"],
]
table(s, 0.87, 1.78, 11.9, rows, [1.1, 4.6, 6.2], fs=11.5, row_h=0.62)

rect(s, 0.87, 5.62, 11.9, 0.86, fill=LIGHT)
rect(s, 0.87, 5.62, 0.06, 0.86, fill=BLUE)
tf = tbox(s, 1.15, 5.74, 11.3, 0.66)
p = par(tf, first=True, line_spacing=1.45)
run(p, "本项目的切入点：", 12, True, BLUE)
run(p, "秒杀领域的方法很多，但很少有工作把「组件可替换 + 每轮先验断言 + 观测开销」"
       "三者放进同一套可复现实验里横向比较。我们的目标是让每一种方法都在同一把尺子下量一遍。",
    12, False, INK)

pageno(s, 4)

notes(s, "已有方法可以按链路分成五个环节：限流、去重、扣库存、削峰和落库补偿。"
         "限流有令牌桶、滑动窗口；去重有精确 Map 和布隆过滤器；扣库存是各种并发原语；"
         "削峰是三类队列；落库靠异步消费、状态机和超时回补。这些都是教科书上的技术。"
         "我们的切入点不是发明新算法，而是把它们抽成接口，"
         "在同一套压测代码和同一个正确性判据下横向对比，并且专门检查观测本身带来的开销。")

# ================================================================ 05 研究目标/设计

s = slide("设计要点：三条红线与整体架构", "01 → 02  从选题到实现")

reds = [
    ("绝不超卖", "库存是唯一不可再生的资源。任何优化都不能以少卖或多卖为代价。"),
    ("组件可替换", "库存、队列、去重、限流全部抽成接口，同一套压测换实现就能重跑。"),
    ("必须可观测", "指标、延迟直方图、对账恒等式是核心功能，不是附加项。"),
]
y = 1.80
for i, (name, body) in enumerate(reds, 1):
    rect(s, 0.87, y + 0.04, 0.06, 0.95, fill=BLUE)
    tf = tbox(s, 1.12, y, 4.9, 1.1)
    p = par(tf, first=True)
    run(p, f"红线 {i}　", 10.5, True, BLUE)
    run(p, name, 15, True, INK)
    p = par(tf, space_before=4, line_spacing=1.45)
    run(p, body, 11.5, False, SOFT)
    y += 1.32

rect(s, 6.30, 1.80, 0.02, 4.4, fill=LINE)

tf = tbox(s, 6.55, 1.80, 6.2, 0.34)
run(par(tf, first=True), "技术栈与规模", 11.5, True, ACCENT)
stack = [
    ("语言与并发", "Java 21 + JUC，不使用 Spring"),
    ("存储与接口", "嵌入式 H2 单连接 + JDK HttpServer，8 个 HTTP 接口"),
    ("前端面板", "原生 HTML / CSS / JS + Chart.js，每 2 秒轮询指标"),
    ("代码规模", "36 个 Java 源文件约 4300 行，打包后单 jar 约 2.8 MB"),
    ("对账恒等式", "剩余 + 已售 + 已关闭 + 死信 = 初始库存"),
]
y = 2.20
for k, v in stack:
    tf = tbox(s, 6.55, y, 6.1, 0.32)
    p = par(tf, first=True)
    run(p, k + "　", 11, True, BLUE)
    run(p, v, 11, False, SOFT)
    y += 0.62

takeaway(s, 6.55, 5.45, 6.2, 0.95, "为什么是三段式链路",
         "扣减纳秒级，落库毫秒级，差四个数量级 → 必须异步解耦")

pageno(s, 5)

notes(s, "我们先看三条设计红线：绝不超卖，这是底线；组件可替换，否则没法横向比较；"
         "必须可观测，没有数据就证明不了优化。落到实现上，一句话概括："
         "库存扣减是纳秒级，数据库落库是毫秒级，差了四个数量级，所以必须用队列把两步异步解耦。"
         "对账恒等式是我们每轮实验都要验的判据。")

# ================================================================ 06 个人工作 石望成

s = slide("个人工作陈述｜石望成：核心引擎与实验体系", "02  个人工作陈述")

card(s, 0.87, 1.80, 3.85, 2.35, "01  选题与实验设计",
     "题目拆解 + 实验矩阵",
     "把选题拆成可测量的因素，设计 7 组实验、99 个配置；"
     "明确三个口径：tps 与 order_tps 分开、微基准与端到端分开、"
     "一致性判据先验设定。", ACCENT)

card(s, 4.87, 1.80, 3.85, 2.35, "02  核心引擎",
     "七个环节可替换",
     "实现 SeckillEngine 六个环节、5 种库存策略、2 种限流、"
     "3 种去重、4 种队列适配，以及超时扫描回补与死信补偿。", ACCENT)

card(s, 8.87, 1.80, 3.85, 2.35, "03  测试与数据",
     "单元测试 + E1～E5",
     "编写 JUnit 5 单元测试 9 个；搭建实验框架 LoadHarness / "
     "ExperimentRunner，完成 E1～E5 实验代码与数据采集。", ACCENT)

rect(s, 0.87, 4.42, 11.85, 0.02, fill=LINE)
tf = tbox(s, 0.87, 4.60, 5.6, 0.34)
run(par(tf, first=True), "两个有代表性的实现细节", 11.5, True, ACCENT)

tf = tbox(s, 0.87, 5.00, 5.55, 1.7)
p = par(tf, first=True, line_spacing=1.5)
run(p, "① 入队失败要立刻回补库存：", 12, True, INK)
p = par(tf, space_before=2, line_spacing=1.5)
run(p, "queue.offer(task) 返回 false 时立即 stock.restore()，"
       "返回 REJECTED；落库异常则记死信并回补。", 11, False, SOFT)

tf = tbox(s, 6.95, 5.00, 5.7, 1.7)
p = par(tf, first=True, line_spacing=1.5)
run(p, "② 补偿路径必须能验证：", 12, True, INK)
p = par(tf, space_before=2, line_spacing=1.5)
run(p, "30 秒未支付由 expire-sweeper 关闭并回补；"
       "故障注入用 FailingStore 让 save() 抛异常，验证死信 + 回补。", 11, False, SOFT)

pageno(s, 6)

notes(s, "我负责的部分是三件事。第一是题目拆解和实验矩阵：我把秒杀拆成可以分别测量的因素，"
         "设计七组实验九十九个配置，并且一开始就定了三个口径，避免后面误读数字。"
         "第二是核心引擎，六个环节从限流、去重、扣库存、入队、消费到回补，"
         "底下挂五种库存策略、两种限流、三种去重、四种队列适配。"
         "第三是测试和实验框架，九个百分点单测和 E1 到 E5 的数据采集。"
         "实现上最想强调的一点是补偿：入队失败立刻回补库存，落库异常记死信再回补，"
         "超时未支付也要回补，这三条路径少一条账就平不了。")

# ================================================================ 07 个人工作 朱康萌

s = slide("个人工作陈述｜朱康萌：监控面板与自写队列", "02  个人工作陈述")

card(s, 0.87, 1.80, 5.8, 2.30, "01  Web 监控面板",
     "前端页面 + 接口层 + 图表",
     "原生 HTML/CSS/JS + Chart.js；6 张指标卡、9 项配置表单、"
     "趋势图只保留最近 60 个采样点；每 2 秒拉 /api/metrics，每 3 秒拉 /api/orders。"
     "另外实现 8 个 HTTP 接口与 30 分钟长时运行验证。", BLUE)

card(s, 6.95, 1.80, 5.8, 2.30, "02  自写 MPSC 环形队列",
     "MpscRingQueue：约 115 行",
     "容量取 2 的幂，用 pos & mask 寻址；每槽位一个 AtomicLong seq，"
     "生产者写完置位发布，消费者比 seq 判可读；多消费者用 VarHandle CAS 抢 tail；"
     "head/tail 前后各填 7 个 long 防伪共享。", BLUE)

card(s, 0.87, 4.32, 5.8, 2.15, "03  E6 正确性 + E7 极端流量",
     "两组实验与数据核对",
     "E6 验证超时回补、死信回补、全局对账恒等式；E7 把请求量放大到 100 倍，"
     "观察总吞吐、成交吞吐与尾部延迟的分化。", BLUE)

card(s, 6.95, 4.32, 5.8, 2.15, "04  图表化与交叉核对",
     "谁写实验，谁就不画图",
     "全部实验图表由 CSV 生成；画图时逐项核对原始字段，"
     "抓出了漏抄 order_p99 整列、重复写表头两处问题。", BLUE)

pageno(s, 7)

notes(s, "我负责的部分也有三块。第一是 Web 监控面板，前端用原生技术和 Chart.js，"
         "六个指标卡、九个配置项，面板每两秒拉指标、每三秒拉订单，趋势图只留最近六十个点，"
         "这样连续压三十分钟内存稳定在四十兆左右。"
         "第二是自写 MPSC 环形队列，一百一十五行，核心是每个槽位一个序号做发布，"
         "多消费者用 CAS 抢队尾，前后填充防伪共享。它只支持单生产者，这是设计取舍。"
         "第三是 E6 正确性实验和 E7 极端流量实验。最后，所有图表由 CSV 生成，"
         "做图时交叉核对数字，抓出过漏抄整列的问题。")

# ================================================================ 08 验证情况 1 单元测试

s = slide("验证情况 ①：先证明「对不对」", "03  实验或验证情况")

rect(s, 0.87, 1.80, 5.75, 4.45, fill=LIGHT)
tf = tbox(s, 1.15, 2.00, 5.2, 0.34)
run(par(tf, first=True), "单元测试：JUnit 5 · 9 个用例 · 全部通过", 12, True, ACCENT)
rows = [
    ["被测组件", "测试内容"],
    ["库存扣减", "并发扣减不超卖；unsafe 版本锁定为「确实会错」"],
    ["MpscRingQueue", "单生产者顺序、容量非 2 的幂被拒、空队列立即返回"],
    ["补偿路径", "超时回补后库存恢复；落库异常进死信"],
]
table(s, 1.15, 2.52, 5.2, rows, [1.7, 3.5], fs=11, row_h=0.62)

tf = tbox(s, 1.15, 5.25, 5.2, 0.95)
p = par(tf, first=True, line_spacing=1.4)
run(p, "结果：Tests run: 9, Failures: 0, Errors: 0", 12, True, INK)
p = par(tf, space_before=3, line_spacing=1.4)
run(p, "其中一个用例刻意断言 unsafe 版本会出错——锁定缺陷，防止它被「顺手修好」。",
    10.5, False, MUTED)

tf = tbox(s, 6.95, 1.80, 5.8, 0.34)
run(par(tf, first=True), "集成验证 E6：故障注入 + 对账恒等式", 12, True, ACCENT)
rows2 = [
    ["场景", "初始", "请求", "成功", "结果"],
    ["超时未支付回补", "100", "1000", "100", "关闭 100，库存回 100 ✓"],
    ["落库失败进死信", "50", "200", "50", "死信 50，库存回 50 ✓"],
    ["全局对账", "1000", "200000", "1000", "状态和 200000 ✓"],
]
table(s, 6.95, 2.20, 5.8, rows2, [1.55, 0.6, 0.8, 0.6, 2.25], fs=10, row_h=0.60)

tf = tbox(s, 6.95, 4.62, 5.8, 0.34)
run(par(tf, first=True), "判据（先验设定）：", 11, True, INK)
tf = tbox(s, 6.95, 4.94, 5.8, 0.36)
run(par(tf, first=True), "oversold == 0　且　duplicate_orders == 0", 14, True, BLUE)
tf = tbox(s, 6.95, 5.38, 5.8, 0.8)
run(par(tf, first=True, line_spacing=1.4),
    "不成立的整轮数据作废。99 个配置里只有 3 个不成立，"
    "全部是刻意设置的负面对照。", 11, False, SOFT)

pageno(s, 8)

notes(s, "验证分两层。第一层是单元测试，九个用例全部通过，"
         "覆盖库存扣减、环形队列和补偿路径。特别说一个用例：它刻意断言 unsafe 版本会出错，"
         "叫锁定缺陷，目的是不让后面的人把它顺手改对。第二层是 E6 正确性实验，"
         "三组场景：超时回补、落库失败进死信、二十万请求全局对账，全部满足库存恒等式。"
         "我们的判据是先验设定的：超卖为零、重复订单为零，不成立整轮作废。"
         "九十九个配置里只有三个不成立，都是故意设的对照组。")

# ================================================================ 09 验证情况 2 超卖探针

s = slide("验证情况 ②：探针如何抓住一个会漏检的 bug", "03  实验或验证情况")

tf = tbox(s, 0.87, 1.78, 6.1, 0.36)
run(par(tf, first=True), "End-to-end 压测（库存 1000 / 20 万请求）", 12, True, ACCENT)
pic(s, "fig4-超卖探针.png", 0.95, 2.22, 5.45)

tf = tbox(s, 6.95, 1.78, 5.85, 0.36)
run(par(tf, first=True), "端到端复现：同一配置重复 40 次", 12, True, ACCENT)
rows = [
    ["库存实现", "重复", "超卖次数", "复现率", "最多超卖"],
    ["AdderUnsafe", "40", "2", "5.0%", "1 件"],
    ["CAS", "40", "0", "0%", "0 件"],
]
table(s, 6.95, 2.22, 5.75, rows, [1.9, 0.7, 1.1, 1.0, 1.1], fs=11.5, row_h=0.52)

tf = tbox(s, 6.95, 4.05, 5.8, 0.34)
run(par(tf, first=True), "为什么 E2 的 26 组压测「看起来没问题」", 11.5, True, INK)
tf = tbox(s, 6.95, 4.42, 5.8, 1.1)
run(par(tf, first=True, line_spacing=1.45),
    "sold.sum() 与 sold.increment() 之间的竞态窗口只有十几纳秒，"
    "正常请求路径要几微秒；单次运行撞上的概率很低。", 11, False, SOFT)

takeaway(s, 6.95, 5.72, 5.8, 0.72, "结论",
         "压测通过 ≠ 没有 bug；正确性要靠 CAS / 锁在设计上不给出窗口", BLUE)

pageno(s, 9)

notes(s, "这一页是我们觉得最有价值的一个发现。unsafe 的 LongAdder 写法，"
         "在 E2 的二十六组压测里超卖全是零。如果就此收工，会得出错误的结论。"
         "我们写了一个探针，把限流、去重、入队、落库全部剥掉，只留扣库存的紧循环，"
         "结果只有二百五十六线程时复现出两件超卖，线程数翻到五百一十二反而不出现。"
         "后来补做的端到端实验，四十次里出现两次，复现率百分之五。"
         "这说明单次跑通的信息量极低，正确性必须靠设计上不给出竞态窗口。")

# ================================================================ 10 性能分析 1 队列

s = slide("性能分析 ①：排名反转，问题在观测本身", "04  性能分析及说明")

tf = tbox(s, 0.87, 1.78, 7.9, 0.34)
run(par(tf, first=True), "队列深度采样开关的 A/B 对比（order_tps，单位：单/秒）", 11.5, True, ACCENT)
pic(s, "fig2b-采样开关对比.png", 0.85, 2.30, 7.30)

tf = tbox(s, 9.30, 1.78, 3.45, 4.2)
p = par(tf, first=True, line_spacing=1.35)
run(p, "现象", 11, True, ACCENT)
p = par(tf, space_before=3, line_spacing=1.5)
run(p, "同一份代码，LTQ 一次垫底、一次第二，结论反了。", 11.5, False, SOFT)
p = par(tf, space_before=12, line_spacing=1.35)
run(p, "根因", 11, True, ACCENT)
p = par(tf, space_before=3, line_spacing=1.5)
run(p, "每次入队调 queue.size()；LTQ 的 size() 要加锁遍历整条链表，"
       "队列积压两百万节点，采样成了主要开销。", 11.5, False, SOFT)
p = par(tf, space_before=12, line_spacing=1.35)
run(p, "A/B 验证", 11, True, ACCENT)
p = par(tf, space_before=3, line_spacing=1.5)
run(p, "关掉采样后 LTQ 从 56 万跳到 402 万，三档线程数稳定在 380 万以上。", 11.5, False, SOFT)

takeaway(s, 0.87, 5.62, 11.85, 0.72, "选型结论",
         "最终默认仍选 ArrayBlockingQueue：有界、O(1) 的 size()、GC 友好——基准测试回答「谁快」，选型回答「谁合适」")

pageno(s, 10)

notes(s, "性能分析第一页是队列。我们第一次把四种队列装进引擎，"
         "发现 LinkedTransferQueue 的成交吞吐只有三十多万，排最后，可它在纯微基准里是最快的。"
         "重跑一次又变成五十六万，排第二。我们追下去发现根因是引擎每入队一次就调一次 size() "
         "更新面板的队列深度，而 LTQ 的 size() 要加锁遍历整条链表，队列里积压两百万节点，"
         "等于每入队一次就遍历两百万节点。加了个开关做 A/B，关掉采样后 LTQ 从五十多万跳到四百万，"
         "三档线程数都稳定在三百八十万以上。结论是观测本身会改变被测对象。"
         "但最终我们仍然选有界的 ArrayBlockingQueue：它不是最快的，却是最合适的——"
         "有界意味着满就拒、天然背压，size 是 O(1)，监控对它是无害的。")

# ================================================================ 11 性能分析 2 库存

s = slide("性能分析 ②：条件扣减里，快的不一定用得上", "04  性能分析及说明")

tf = tbox(s, 0.87, 1.78, 7.6, 0.34)
run(par(tf, first=True), "五种库存扣减策略：并发线程数与成交吞吐（单/秒）", 11.5, True, ACCENT)
pic(s, "fig3-库存扣减策略对比.png", 0.85, 2.20, 6.6)

tf = tbox(s, 7.80, 1.80, 5.0, 4.2)
p = par(tf, first=True, line_spacing=1.35)
run(p, "① LongAdder 是反例", 11.5, True, WARM)
p = par(tf, space_before=4, line_spacing=1.55)
run(p, "它擅长无条件计数，没有 CAS；条件扣减只能外加锁，是结构性劣势。", 11.5, False, SOFT)
p = par(tf, space_before=14, line_spacing=1.35)
run(p, "② StampedLock 输给 CAS", 11.5, True, ACCENT)
p = par(tf, space_before=4, line_spacing=1.55)
run(p, "几乎每次都要写，乐观读 validate 失败后降级成读锁，反而比 CAS 更慢。", 11.5, False, SOFT)
p = par(tf, space_before=14, line_spacing=1.35)
run(p, "③ synchronized 低并发不慢", 11.5, True, ACCENT)
p = par(tf, space_before=4, line_spacing=1.55)
run(p, "单线程时与 CAS 只差约 12%；它慢在高度争用下，不是任何时候都慢。", 11.5, False, SOFT)

takeaway(s, 0.87, 5.72, 11.85, 0.72, "一句话",
         "「更快的原子类」≠「能解决更强的问题」；默认选 CAS 扣减，胜在无锁且不挂起线程")

pageno(s, 11)

notes(s, "第二页是库存扣减的五种策略横向对比。有三个反直觉的地方。"
         "第一，LongAdder 并不是最快的，因为库存扣减是条件扣减，要先判断有没有货再决定扣不扣，"
         "而 LongAdder 没有 CAS，只能外加锁，一上锁分段优势就没了，这是结构性劣势。"
         "第二，StampedLock 的乐观读在高并发写的时候会频繁降级成读锁，反而不如直接 CAS。"
         "第三，synchronized 在单线程下并不比 CAS 慢多少，低争用时几乎没有额外成本。"
         "所以默认配置我们选了 CAS，而 LongAdder 的用法保留在代码里做反例。")

# ================================================================ 12 性能分析 3 极端流量

s = slide("性能分析 ③：100 倍流量，成交能力反而下降 26 倍", "04  性能分析及说明")

ff = "fig8-极端流量.png"
iw, ih = Image.open(os.path.join(FIG, ff)).size
pw = 10.2
ph = pw * ih / iw
s.shapes.add_picture(os.path.join(FIG, ff), Inches((W - pw) / 2), Inches(1.66), width=Inches(pw))
caption(s, (W - pw) / 2, 1.66 + ph + 0.02, pw, "图：库存固定 1000，请求量从 20 万放大到 2000 万")

tf = tbox(s, 0.87, 1.66 + ph + 0.42, 11.9, 1.9)
p = par(tf, first=True, line_spacing=1.45)
run(p, "三个数字往三个方向走：", 12, True, INK)
p = par(tf, space_before=7, line_spacing=1.6)
run(p, "· 总吞吐涨 3.75 倍，看着像「扛住了」　"
       "· 成交吞吐 21,778 → 817（跌 26 倍）　"
       "· 售罄后空转 21.5 → 1178.3 ms（涨 55 倍）", 11.5, False, SOFT)
p = par(tf, space_before=11, line_spacing=1.55)
run(p, "结论：库存 45 ms 就卖光了，之后 1.18 秒系统一直在「读库存→没货→返回售罄」。"
       "优化方向不是换更快的队列，而是把无效流量挡在更前面的限流与售罄标记前置。",
    11.5, False, WARM)

pageno(s, 12)

notes(s, "第三页是极端流量。库存固定一千，请求量从二十万放大到两千万，一百倍。"
         "三个指标走出完全不同的曲线：总吞吐涨了三点七五倍，看起来是好事；"
         "但有效成交从两万一千多掉到八百一十七，跌了二十六倍；售罄后空转时间从二十毫秒涨到一点一八秒。"
         "换句话说，库存四十五毫秒就卖光了，之后的一点一八秒系统都在处理注定失败的请求。"
         "这不是程序 bug，而是议题本身：多出来的九十九倍流量全是无效流量，"
         "真正的优化方向是把无效流量挡在更前面，也就是限流和售罄标记前置。")

# ================================================================ 13 结论

s = slide("结论与不足", "04  性能分析及说明")

tf = tbox(s, 0.87, 1.80, 5.9, 0.34)
run(par(tf, first=True), "三条结论", 12, True, ACCENT)
conclusions = [
    ("正确性先于性能", "CAS / 锁在设计上不给出竞态窗口；压测通过不等于没有 bug。"),
    ("测量工具本身要先验证", "17 个问题里有 8 个是「不报错但给出错误数字」，靠对账与交叉验证抓出。"),
    ("选型看约束，不看峰值", "有界 ABQ 队列 + CAS 扣减 + 精确去重构成默认配置；限流按需开启。"),
]
y = 2.22
for name, body in conclusions:
    rect(s, 0.87, y + 0.04, 0.055, 0.95, fill=BLUE)
    tf = tbox(s, 1.12, y, 5.65, 1.1)
    p = par(tf, first=True)
    run(p, name, 14, True, INK)
    p = par(tf, space_before=3, line_spacing=1.4)
    run(p, body, 11, False, SOFT)
    y += 1.35

rect(s, 6.95, 1.80, 5.8, 4.5, fill=LIGHT)
tf = tbox(s, 7.22, 1.98, 5.3, 0.34)
run(par(tf, first=True), "诚实列出的不足与后续", 12, True, WARM)
limits = [
    "只报中位数、没有误差棒，同配置波动可达 ±30%，单个格子的差异不可信；",
    "E7 的 100 倍档样本偏少，且 H2 单连接存储的吞吐不能外推到生产；",
    "漏桶与自适应背压未实现，恒定压测下与令牌桶差别不明显；",
    "后续：每组 10 次以上报均值与标准差；换连接池数据库；限流与售罄标记前置到网关层。",
]
tf = tbox(s, 7.22, 2.46, 5.3, 3.7)
for i, t in enumerate(limits):
    p = par(tf, first=(i == 0), space_before=(0 if i == 0 else 9), line_spacing=1.5)
    run(p, f"{i + 1}. ", 11, True, WARM)
    run(p, t, 11, False, SOFT)

pageno(s, 13)

notes(s, "最后总结三句话。第一，正确性先于性能：正确性靠设计上不给出竞态窗口，"
         "而不是靠压测通过。第二，测量工具本身要先被验证，这个项目十七个问题里有八个是"
         "不报错但给出错误数字的类型，靠对账和交叉验证才抓出来。第三，选型看约束不看峰值。"
         "不足也很明确：没有误差棒，单连接存储不能外推，漏桶和自适应背压没做。"
         "后续方向是报均值和标准差、换连接池、把限流和售罄标记前置。"
         "我们的汇报就到这里，谢谢各位老师和同学，欢迎提问。")

# ================================================================ 保存

os.makedirs(OUT_DIR, exist_ok=True)
prs.save(OUT)
print("saved", OUT, "slides", len(prs.slides))
