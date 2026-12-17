# -*- coding: utf-8 -*-
"""生成中期进度汇报 PPT。

内容全部来自 docs/01-03 三份文档与 docs/experiments/*.csv 的实测数据。
运行：python tools/make_ppt.py

注意：本文件的字符串里一律用「」做引号，不使用 ASCII 双引号，
因为后者会与 Python 字符串定界符冲突。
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
OUT = os.path.join(OUT_DIR, "中期进度汇报.pptx")

INK = RGBColor(0x1B, 0x24, 0x30)
ACCENT = RGBColor(0x1F, 0x4E, 0x79)
WARM = RGBColor(0xB0, 0x3A, 0x2E)
MUTED = RGBColor(0x6B, 0x76, 0x84)
LIGHT = RGBColor(0xF1, 0xF4, 0xF8)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)
LINE = RGBColor(0xD5, 0xDD, 0xE5)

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
        tf = tbox(s, 0.85, 0.42, 10.0, 0.3)
        run(par(tf, first=True), kicker, 11.5, True, ACCENT)
    if title:
        tf = tbox(s, 0.85, 0.70, 11.9, 0.62)
        run(par(tf, first=True), title, 26, True, INK)
        rect(s, 0.87, 1.40, 0.92, 0.045, fill=ACCENT)
    return s


def pageno(s, n):
    tf = tbox(s, 11.9, 6.88, 0.9, 0.3)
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


# ---------------------------------------------------------------- 01 封面

s = prs.slides.add_slide(BLANK)
rect(s, 0, 0, W, H, fill=RGBColor(0x14, 0x1C, 0x28))
rect(s, 0, 0, 0.28, H, fill=ACCENT)

tf = tbox(s, 1.15, 1.30, 8.0, 0.35)
run(par(tf, first=True), "编程能力提升 · 期末项目中期汇报", 13, True,
    RGBColor(0x7F, 0xA8, 0xD8))

tf = tbox(s, 1.15, 2.05, 10.6, 1.9)
p = par(tf, first=True, line_spacing=1.15)
run(p, "电商「秒杀」系统的", 40, True, WHITE)
p2 = par(tf, space_before=2, line_spacing=1.15)
run(p2, "订单处理队列优化", 40, True, WHITE)

rect(s, 1.17, 4.32, 1.5, 0.05, fill=RGBColor(0xC9, 0x7A, 0x3E))

tf = tbox(s, 1.15, 4.62, 10.4, 0.5)
run(par(tf, first=True), "选题 #15　·　从并发原语选型到端到端正确性验证",
    15.5, False, RGBColor(0xB6, 0xC2, 0xD0))

tf = tbox(s, 1.15, 6.25, 10.4, 0.75)
p = par(tf, first=True)
run(p, "小组成员：", 12, False, RGBColor(0x8A, 0x96, 0xA4))
run(p, "[姓名A]　[姓名B]", 12, True, RGBColor(0xD8, 0xE1, 0xEC))
p = par(tf, space_before=5)
run(p, "指导教师：薛岗　|　Java 21 + JUC　|　2026 年 11 月",
    12, False, RGBColor(0x8A, 0x96, 0xA4))

# ---------------------------------------------------------------- 02 大纲

s = slide("汇报内容", "CONTENTS")

items = [
    ("01", "选题理解", "题目要求 → 我们读出的三条设计红线"),
    ("02", "系统设计", "整体架构与核心链路的六个环节"),
    ("03", "完成情况", "已经跑通的模块与代码规模"),
    ("04", "实验与发现", "7 组实验 99 个配置，三个反直觉结论"),
    ("05", "下一步", "报告、演示与收尾计划"),
]

y = 1.92
for num, name, desc in items:
    rect(s, 0.87, y, 0.62, 0.62, fill=LIGHT, shape=MSO_SHAPE.OVAL)
    tf = tbox(s, 0.87, y + 0.14, 0.62, 0.36)
    run(par(tf, first=True, align=PP_ALIGN.CENTER), num, 13, True, ACCENT)

    tf = tbox(s, 1.72, y + 0.05, 8.4, 0.36)
    run(par(tf, first=True), name, 17, True, INK)
    tf = tbox(s, 1.72, y + 0.40, 9.6, 0.32)
    run(par(tf, first=True), desc, 12, False, MUTED)
    y += 0.98

pageno(s, 2)

# ---------------------------------------------------------------- 03 选题理解

s = slide("选题理解：题目到底在考什么", "PART 01")

rect(s, 0.87, 1.86, 5.15, 4.35, fill=LIGHT)
tf = tbox(s, 1.15, 2.08, 4.6, 0.34)
run(par(tf, first=True), "课程给出的题目原文", 12, True, MUTED)
tf = tbox(s, 1.15, 2.50, 4.62, 3.5)
p = par(tf, first=True, line_spacing=1.55)
run(p, "电商「秒杀」系统的订单处理队列优化", 17, True, INK)
p = par(tf, space_before=14, line_spacing=1.6)
run(p, "要求围绕秒杀场景下的高并发订单处理，"
       "分析队列与并发控制在其中的作用，"
       "完成系统设计、实现与性能验证。", 12.5, False, RGBColor(0x44, 0x50, 0x5E))
p = par(tf, space_before=14, line_spacing=1.6)
run(p, "人数上限 2 人　·　全校限 3 组", 11.5, True, WARM)

tf = tbox(s, 6.55, 1.86, 6.05, 0.34)
run(par(tf, first=True), "我们读出的三条设计红线", 12, True, MUTED)

lines = [
    ("绝不超卖", "库存是唯一不可再生的资源。任何优化都不能以少卖或多卖为代价，"
                 "这条线一旦破了，后面所有性能数字都失去意义。"),
    ("组件可替换", "题目要的是「优化」，就必须能横向对比。库存策略、队列、去重、限流"
                   "全部抽成接口，同一套压测代码换实现就能重跑。"),
    ("必须可观测", "没有数据就无法证明优化有效。所以指标采集、延迟直方图、"
                   "对账恒等式是核心功能，不是附加项。"),
]
y = 2.28
for i, (name, body) in enumerate(lines, 1):
    rect(s, 6.55, y + 0.04, 0.055, 1.05, fill=ACCENT)
    tf = tbox(s, 6.78, y, 5.7, 1.2)
    p = par(tf, first=True)
    run(p, f"红线 {i}　", 10.5, True, ACCENT)
    run(p, name, 15, True, INK)
    p = par(tf, space_before=5, line_spacing=1.5)
    run(p, body, 11.5, False, RGBColor(0x44, 0x50, 0x5E))
    y += 1.42

pageno(s, 3)

# ---------------------------------------------------------------- 04 架构

s = slide("整体架构：一条主链路，五个可替换点", "PART 02")

boxes = [
    ("限流", "RateLimiter", "令牌桶 / 滑动窗口"),
    ("去重", "Deduplicator", "哈希表 / 布隆过滤器"),
    ("扣库存", "Stock", "5 种实现"),
    ("任务队列", "TaskQueue", "4 种实现"),
    ("消费线程池", "OrderWorker", "可配 4~48 线程"),
    ("落库", "OrderStore", "H2 / 内存 / 空实现"),
]
bw, gap, bx, by, bh = 1.75, 0.235, 0.87, 2.12, 1.02
for i, (name, cls, note) in enumerate(boxes):
    x = bx + i * (bw + gap)
    hi = name == "任务队列"
    rect(s, x, by, bw, bh, fill=ACCENT if hi else LIGHT,
         line=None if hi else LINE)
    tf = tbox(s, x + 0.10, by + 0.13, bw - 0.2, 0.3)
    run(par(tf, first=True, align=PP_ALIGN.CENTER), name, 13.5, True,
        WHITE if hi else INK)
    tf = tbox(s, x + 0.08, by + 0.50, bw - 0.16, 0.26)
    run(par(tf, first=True, align=PP_ALIGN.CENTER), cls, 9.5, False,
        RGBColor(0xC7, 0xD8, 0xE8) if hi else MUTED)
    tf = tbox(s, x + 0.08, by + 0.74, bw - 0.16, 0.26)
    run(par(tf, first=True, align=PP_ALIGN.CENTER), note, 9, False,
        RGBColor(0xC7, 0xD8, 0xE8) if hi else MUTED)
    if i < len(boxes) - 1:
        rect(s, x + bw + 0.045, by + 0.44, 0.145, 0.16,
             fill=RGBColor(0x9A, 0xA6, 0xB4), shape=MSO_SHAPE.RIGHT_ARROW)

cards = [
    ("有界队列 = 天然背压", "队列满时 offer 返回 false，引擎立刻回补库存并返回"
                        "「系统繁忙」。过载被挡在系统边界，不往后传。"),
    ("落库失败 = 死信 + 回补", "消费线程写库抛异常时，订单进死信表，同时把库存还回去。"
                          "这是最容易漏掉的补偿路径。"),
    ("超时 = 关单 + 回补", "定时任务每 5 秒扫一次，30 秒未支付的订单关掉并把库存归还，"
                       "避免商品被占着不买。"),
]
cw, cgap = 3.72, 0.3
for i, (head, body) in enumerate(cards):
    x = bx + i * (cw + cgap)
    rect(s, x, 3.62, cw, 1.42, fill=WHITE, line=LINE)
    tf = tbox(s, x + 0.18, 3.78, cw - 0.36, 0.3)
    run(par(tf, first=True), head, 12, True, ACCENT)
    tf = tbox(s, x + 0.18, 4.12, cw - 0.36, 0.85)
    run(par(tf, first=True, line_spacing=1.45), body, 10.5, False,
        RGBColor(0x44, 0x50, 0x5E))

rect(s, bx, 5.36, 11.6, 0.82, fill=LIGHT)
tf = tbox(s, bx + 0.24, 5.50, 11.2, 0.55)
p = par(tf, first=True)
run(p, "可观测性　", 12.5, True, ACCENT)
run(p, "Metrics（LongAdder 计数）＋ LatencyHistogram（每倍频 3 桶，共 73 档）",
    11.5, False, INK)
p = par(tf, space_before=4)
run(p, "　　　　　　/api/metrics 每 2 秒轮询 → 原生 HTML/JS 面板（Chart.js 本地打包，断网可用）",
    11.5, False, RGBColor(0x44, 0x50, 0x5E))

tf = tbox(s, bx, 6.42, 11.6, 0.35)
run(par(tf, first=True),
    "对账恒等式：剩余库存 ＋ 已售 ＋ 已关闭 ＋ 死信 ＝ 初始库存", 11.5, True, WARM)

pageno(s, 4)

# ---------------------------------------------------------------- 05 核心链路

s = slide("核心链路：六个环节，三个补偿点", "PART 02")

rows = [
    ["步骤", "做什么", "失败时怎么处理"],
    ["① 限流", "令牌桶或滑动窗口判定，超出配额直接拒", "返回「请稍后再试」，不消耗任何资源"],
    ["② 去重", "同一 requestId 只放行一次", "返回「重复请求」，不进入扣减"],
    ["③ 扣库存", "条件扣减：先判断有没有货，再原子扣减", "返回「已售罄」"],
    ["④ 建单入队", "生成订单号，把 OrderTask 投进队列", "队列满 → 回补库存 → 返回「系统繁忙」"],
    ["⑤ 消费落库", "消费线程从队列取任务写入 H2", "写库异常 → 进死信表 → 回补库存"],
    ["⑥ 扫超时", "定时任务扫 30 秒未支付订单", "关单并把库存还回去"],
]
table(s, 0.87, 1.88, 11.62, rows, [1.45, 5.0, 5.2], row_h=0.50, fs=11.5)

rect(s, 0.87, 5.72, 11.62, 1.05, fill=LIGHT)
tf = tbox(s, 1.12, 5.88, 11.1, 0.8)
p = par(tf, first=True)
run(p, "最容易写错的是第 ④ 步的回补　", 12.5, True, WARM)
run(p, "——库存已经扣掉、订单也已经生成，此时投递失败如果不还库存，商品就凭空消失了。",
    11.5, False, INK)
p = par(tf, space_before=6)
run(p, "我们把这个分支单独拿出来写成显式补偿，并在 E6 里专门验证："
       "50 件库存、200 个请求，其中 50 单落库失败进死信，剩余库存精确回到 50。",
    11, False, RGBColor(0x44, 0x50, 0x5E))

pageno(s, 5)

# ---------------------------------------------------------------- 06 完成情况

s = slide("当前完成情况", "PART 03")

rows = [
    ["模块", "内容", "状态"],
    ["库存扣减", "synchronized / ReentrantLock / StampedLock / CAS / LongAdder（含故意超卖版）", "完成"],
    ["任务队列", "ArrayBlockingQueue / LinkedBlockingQueue / LinkedTransferQueue / 自写 MPSC 环形队列", "完成"],
    ["去重", "ConcurrentHashMap 精确去重 / 布隆过滤器（位图 + 双哈希）", "完成"],
    ["限流", "令牌桶（定点数存 AtomicLong）/ 滑动窗口（分桶数组）", "完成"],
    ["持久化", "H2 文件库（真实落库）/ 内存实现 / 空实现（实验用）", "完成"],
    ["Web 面板", "JDK 自带 HttpServer + 原生 HTML/JS + Chart.js，实时指标与趋势图", "完成"],
    ["实验框架", "7 组实验、99 个配置文件，一次跑完约 5.3 分钟，自动输出 CSV", "完成"],
    ["单元测试", "库存并发 6 个用例 + 队列 3 个用例，全部通过", "完成"],
]
table(s, 0.87, 1.86, 11.62, rows, [1.35, 8.1, 0.85], row_h=0.44, fs=11)

stats = [
    ("约 4,400", "行 Java 源码"),
    ("99", "组实验配置"),
    ("9 / 9", "单元测试通过"),
    ("13", "张图表"),
]
x = 0.87
for val, label in stats:
    rect(s, x, 6.06, 2.78, 0.82, fill=LIGHT)
    tf = tbox(s, x + 0.1, 6.14, 2.58, 0.38)
    run(par(tf, first=True, align=PP_ALIGN.CENTER), val, 17, True, ACCENT)
    tf = tbox(s, x + 0.1, 6.52, 2.58, 0.28)
    run(par(tf, first=True, align=PP_ALIGN.CENTER), label, 10.5, False, MUTED)
    x += 2.95

pageno(s, 6)

# ---------------------------------------------------------------- 07 实验设计

s = slide("实验设计：分两套口径，不混着测", "PART 04")

tf = tbox(s, 0.87, 1.82, 5.7, 3.3)
p = par(tf, first=True)
run(p, "为什么要分两套", 14, True, INK)
p = par(tf, space_before=8, line_spacing=1.5)
run(p, "库存只有 1000 件时，20 万个请求里有 19.9 万个在扣库存那一步"
       "就返回了，整个压测 50 毫秒跑完。这时候换什么队列都看不出差别，"
       "差异全被网络和调度噪声盖住。", 11.5, False, RGBColor(0x44, 0x50, 0x5E))

p = par(tf, space_before=12)
run(p, "微基准（E1 队列、E3 线程池）", 12, True, ACCENT)
p = par(tf, space_before=5, line_spacing=1.5)
run(p, "库存给到 400 万、请求 200 万、落库换成空实现。让每个请求都真的"
       "走一遍入队出队，差异才浮得出来。", 11, False, RGBColor(0x44, 0x50, 0x5E))

p = par(tf, space_before=12)
run(p, "端到端（E2 / E4 / E5 / E7）", 12, True, ACCENT)
p = par(tf, space_before=5, line_spacing=1.5)
run(p, "保留真实业务路径，E7 用真实落库。测的是整条链路，而不是某个结构。",
    11, False, RGBColor(0x44, 0x50, 0x5E))

h = pic(s, "fig0-实验矩阵全景.png", 6.85, 1.82, 5.65)
caption(s, 6.85, 1.82 + h + 0.10, 5.65,
        "7 组实验、99 个配置，覆盖队列 / 锁 / 线程池 / 限流 / 去重 / 正确性 / 极端流量")

rect(s, 0.87, 5.62, 11.62, 1.08, fill=LIGHT)
tf = tbox(s, 1.12, 5.78, 11.1, 0.85)
p = par(tf, first=True)
run(p, "两条纪律　", 12, True, WARM)
run(p, "① 每组 3 轮预热 + 5 轮实测，取中位数那一整轮（不是逐字段取中位数，"
       "那样加出来的计数会自相矛盾）。", 11, False, INK)
p = par(tf, space_before=5)
run(p, "　　　　　　② 每次运行都断言 超卖数 = 0 且 重复订单数 = 0，不成立的数据整轮作废。",
    11, False, INK)

pageno(s, 7)

# ---------------------------------------------------------------- 08 发现一

s = slide("发现一：我们的尺子把被测对象压慢了", "PART 04")

tf = tbox(s, 0.87, 1.78, 11.6, 0.62)
p = par(tf, first=True)
run(p, "同一份代码、同一台机器，跑两次得到相反的排名。", 14, True, INK)
run(p, "　追下去发现是面板的「队列深度」指标在拖后腿。", 12, False, MUTED)

rows = [
    ["队列", "4 消费者", "16 消费者", "32 消费者"],
    ["ArrayBlockingQueue", "5.9 万 → 5.5 万", "18.0 万 → 14.2 万", "46.1 万 → 31.2 万"],
    ["LinkedBlockingQueue", "47.8 万 → 56.3 万", "117.8 万 → 58.1 万", "128.3 万 → 153.9 万"],
    ["LinkedTransferQueue", "56.3 万 → 401.7 万", "156.9 万 → 422.7 万", "192.6 万 → 381.0 万"],
    ["自写 MPSC 环形队列", "45.5 万 → 117.8 万", "39.6 万 → 56.2 万", "21.6 万 → 49.5 万"],
]
table(s, 0.87, 2.52, 7.15, rows, [2.5, 1.55, 1.6, 1.6], row_h=0.44, fs=10)
caption(s, 0.87, 2.52 + 0.44 * 5 + 0.06, 7.15,
        "格式：开着采样 → 关掉采样（单位：成交单/秒）")

tf = tbox(s, 8.35, 2.52, 4.15, 3.6)
p = par(tf, first=True)
run(p, "根因", 12, True, ACCENT)
p = par(tf, space_before=6, line_spacing=1.45)
run(p, "引擎每入队一次就调一次 queue.size() 更新面板。", 11, False, INK)
p = par(tf, space_before=6, line_spacing=1.45)
run(p, "ArrayBlockingQueue.size() 是拿锁读一个 int；"
       "LinkedTransferQueue.size() 是加锁遍历整条链表。", 11, False, INK)
p = par(tf, space_before=6, line_spacing=1.45)
run(p, "LTQ 无界，这一轮积压了两百万个节点——"
       "于是每入队一次就遍历两百万个节点。", 11, False, INK)
p = par(tf, space_before=6, line_spacing=1.45)
run(p, "而且链表越跑越长，所以两次跑出来的数字差三倍。", 11, False, WARM)

rect(s, 0.87, 5.62, 11.62, 1.06, fill=LIGHT)
tf = tbox(s, 1.12, 5.76, 11.1, 0.84)
p = par(tf, first=True)
run(p, "这条比「哪个队列快」更值钱：", 12.5, True, WARM)
run(p, "在真实系统里，观测本身会改变被观测对象。面板上那个看起来很无辜的数字，"
       "让一个队列损失了 2~7 倍性能，还让两次实验得出相反结论。", 11.5, False, INK)
p = par(tf, space_before=6)
run(p, "所以我们把采样做成可开关的，并在报告里把这件事本身写成一个结论。",
    11, False, RGBColor(0x44, 0x50, 0x5E))

pageno(s, 8)

# ---------------------------------------------------------------- 09 发现二

s = slide("发现二：两个教科书结论在这里失效", "PART 04")

h1 = pic(s, "fig3-库存扣减策略对比.png", 0.87, 1.90, 5.85)
caption(s, 0.87, 1.90 + h1 + 0.06, 5.85,
        "五种库存扣减策略的成交吞吐（越大越好）")

h2 = pic(s, "fig4-超卖探针.png", 6.72, 1.90, 5.75)
caption(s, 6.72, 1.90 + h2 + 0.06, 5.75,
        "剥掉业务逻辑后，超卖到底能不能复现")

rect(s, 0.87, 5.44, 5.85, 1.20, fill=WHITE, line=LINE)
tf = tbox(s, 1.08, 5.56, 5.45, 0.98)
p = par(tf, first=True)
run(p, "LongAdder 不是最快的　", 12, True, WARM)
run(p, "它擅长计数，但库存扣减是「判断后再扣减」，两步之间必然有窗口。"
       "强行用只有两条路：额外加锁（于是更慢），或者超卖。", 10.5, False, INK)

rect(s, 6.72, 5.44, 5.77, 1.20, fill=WHITE, line=LINE)
tf = tbox(s, 6.93, 5.56, 5.37, 0.98)
p = par(tf, first=True)
run(p, "超卖只在 256 线程下复现　", 12, True, WARM)
run(p, "端到端重复 40 次只出现 2 次（5%），单次压测几乎必然「通过」。"
       "剥到只剩紧循环，1 次就复现。", 10.5, False, INK)

pageno(s, 9)

# ---------------------------------------------------------------- 10 发现三

s = slide("发现三：请求涨 100 倍，成交能力掉 26 倍", "PART 04")

h = pic(s, "fig8-极端流量.png", 1.87, 1.66, 9.6)
caption(s, 1.87, 1.66 + h + 0.04, 9.6,
        "库存固定 1000 件，请求量从 20 万放大到 2000 万")

rect(s, 0.87, 5.62, 11.62, 1.12, fill=LIGHT)
tf = tbox(s, 1.12, 5.74, 11.1, 0.92)
p = par(tf, first=True)
run(p, "三个数字的走势完全不同：", 12, True, WARM)
run(p, "总吞吐涨 3.75 倍（看着很美）　·　有效成交从 21,778 掉到 817（跌 26 倍）"
       "　·　售罄耗时只从 23.5ms 涨到 45.7ms。", 11.5, False, INK)
p = par(tf, space_before=6, line_spacing=1.4)
run(p, "多出来的 99 倍请求全是无效的——库存早就没了，它们只是在"
       "「读库存 → 发现为 0 → 返回」这条路径上排队，把 CPU 从真订单那里抢走。"
       "所以真正的优化方向不是换更快的队列，而是更早地把无效流量挡掉。",
    10.5, False, RGBColor(0x44, 0x50, 0x5E))

pageno(s, 10)

# ---------------------------------------------------------------- 11 下一步

s = slide("进度与下一步", "PART 05")

phases = [
    ("阶段一", "11 月上旬", "需求拆解 · 实验矩阵设计 · 架构定稿", "已完成"),
    ("阶段二", "11 月中旬", "引擎实现 · Web 面板 · 单元测试", "已完成"),
    ("阶段三", "11 月下旬", "全量实验 · 数据分析 · 10 张图表", "已完成"),
    ("阶段四", "12 月", "GB8567 报告 · 演示准备 · 答辩材料", "进行中"),
]
x = 0.87
for ph, date, body, status in phases:
    done = status == "已完成"
    rect(s, x, 1.92, 2.78, 1.72, fill=LIGHT if done else WHITE,
         line=None if done else ACCENT, lw=1.6)
    tf = tbox(s, x + 0.18, 2.06, 2.42, 0.28)
    p = par(tf, first=True)
    run(p, ph, 11.5, True, ACCENT)
    run(p, "　" + date, 9.5, False, MUTED)
    tf = tbox(s, x + 0.18, 2.40, 2.45, 0.85)
    run(par(tf, first=True, line_spacing=1.4), body, 10.5, False,
        RGBColor(0x44, 0x50, 0x5E))
    tf = tbox(s, x + 0.18, 3.30, 2.42, 0.26)
    run(par(tf, first=True), ("✓ " if done else "● ") + status, 10.5, True,
        RGBColor(0x2E, 0x7D, 0x5B) if done else WARM)
    x += 2.95

tf = tbox(s, 0.87, 3.92, 11.6, 0.34)
run(par(tf, first=True), "剩下的工作", 13, True, INK)

todo = [
    ("GB8567 报告", "按课程要求调整章节：2.1 补数据库设计、2.2 补技术路线与详细设计、"
                 "原 3.3 改为测试章节、3.4 并入出错原因分析", "本周内出初稿"),
    ("演示环境", "把面板与压测脚本打包成一条命令能起来的形式，准备现场演示 3 个场景", "下周"),
    ("答辩材料", "每人一份个人工作陈述，重点是「你解决了哪个关键技术问题」", "12 月上旬"),
]
y = 4.36
for name, body, when in todo:
    rect(s, 0.87, y + 0.02, 0.05, 0.62, fill=ACCENT)
    tf = tbox(s, 1.06, y, 9.6, 0.72)
    p = par(tf, first=True)
    run(p, name + "　", 12.5, True, INK)
    run(p, body, 10.5, False, RGBColor(0x44, 0x50, 0x5E))
    tf = tbox(s, 10.85, y + 0.02, 1.65, 0.3)
    run(par(tf, first=True, align=PP_ALIGN.RIGHT), when, 10.5, True, MUTED)
    y += 0.86

pageno(s, 11)

# ---------------------------------------------------------------- 12 结束

s = prs.slides.add_slide(BLANK)
rect(s, 0, 0, W, H, fill=RGBColor(0x14, 0x1C, 0x28))
rect(s, 0, 0, 0.28, H, fill=ACCENT)

tf = tbox(s, 1.15, 2.55, 10.5, 1.1)
run(par(tf, first=True), "请老师和同学指正", 36, True, WHITE)

rect(s, 1.17, 3.85, 1.5, 0.05, fill=RGBColor(0xC9, 0x7A, 0x3E))

tf = tbox(s, 1.15, 4.15, 10.4, 1.4)
p = par(tf, first=True, line_spacing=1.6)
run(p, "代码与实验数据：github.com/Chesed2115/seckill-order-queue", 12.5, False,
    RGBColor(0xB6, 0xC2, 0xD0))
p = par(tf, space_before=6, line_spacing=1.6)
run(p, "配套文档：实验矩阵设计 · 系统设计 · 实验分析", 12.5, False,
    RGBColor(0xB6, 0xC2, 0xD0))

os.makedirs(OUT_DIR, exist_ok=True)
prs.save(OUT)
print("saved:", OUT)
print("slides:", len(prs.slides._sldIdLst))
