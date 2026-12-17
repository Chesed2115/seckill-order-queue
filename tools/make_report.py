# -*- coding: utf-8 -*-
"""生成《项目开发总结报告（GB8567—88）》。

正文结构按课程要求的改动版 GB8567：
  1 引言
  2 实际开发结果  2.1 产品（项目概述/顶层结构/数据库设计）
                  2.2 主要功能和性能（技术路线/详细设计）
                  2.3 基本流程（实现原理/流程/核心算法）
                  2.4 进度
                  （2.5 费用省略）
  3 开发工作评价  3.1 测试（原 3.3 提前）
                  3.2 出错原因的分析（原 3.4 提前）
                  （原 3.1 生产效率、3.2 产品质量省略）
  4 经验与教训

正文之外单独打印封面、分工表、小组评分表、个人评分表，这里只生成正文。
"""
from pathlib import Path

from docx import Document
from docx.enum.section import WD_SECTION
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import (WD_ALIGN_PARAGRAPH, WD_BREAK, WD_TAB_ALIGNMENT,
                            WD_TAB_LEADER)
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

ROOT = Path(__file__).resolve().parent.parent          # course-15-ecommerce/
COURSE = ROOT
PROJ = ROOT / "seckill-order-queue"                     # 项目本体
FIGS = PROJ / "docs" / "figures"
OUT = COURSE / "reports" / "15-秒杀订单队列优化-项目开发总结报告.docx"

# 章节编号靠手写数字，不用 Word 自动编号：中文报告里的编号格式（2.1.1）自动编号
# 容易和标题级别错位，手写反而可控。
BODY_FONT = "宋体"
HEAD_FONT = "黑体"
MONO_FONT = "Consolas"


# ---------------------------------------------------------------- 样式工具
def set_cn_font(run, name, size=None, bold=None, color=None):
    run.font.name = name
    run._element.rPr.rFonts.set(qn("w:eastAsia"), name)
    if size is not None:
        run.font.size = Pt(size)
    if bold is not None:
        run.font.bold = bold
    if color is not None:
        run.font.color.rgb = color


def setup(doc):
    st = doc.styles["Normal"]
    st.font.name = BODY_FONT
    st.font.size = Pt(12)          # 小四
    st.element.rPr.rFonts.set(qn("w:eastAsia"), BODY_FONT)
    pf = st.paragraph_format
    pf.line_spacing = 1.5
    pf.space_before = Pt(0)
    pf.space_after = Pt(0)
    pf.first_line_indent = Pt(24)  # 首行缩进两字

    for sec in doc.sections:
        sec.page_width = Cm(21)
        sec.page_height = Cm(29.7)
        sec.top_margin = Cm(2.54)
        sec.bottom_margin = Cm(2.54)
        sec.left_margin = Cm(3.17)
        sec.right_margin = Cm(3.17)
        _footer_page_number(sec)


def _footer_page_number(sec):
    """页脚居中页码。用 PAGE 域而不是手填数字，改动正文后不用重新数页。"""
    p = sec.footer.paragraphs[0]
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.first_line_indent = Pt(0)
    run = p.add_run()
    set_cn_font(run, BODY_FONT, 10.5)
    fld_begin = OxmlElement("w:fldChar")
    fld_begin.set(qn("w:fldCharType"), "begin")
    instr = OxmlElement("w:instrText")
    instr.set(qn("xml:space"), "preserve")
    instr.text = " PAGE "
    fld_end = OxmlElement("w:fldChar")
    fld_end.set(qn("w:fldCharType"), "end")
    run._r.append(fld_begin)
    run._r.append(instr)
    run._r.append(fld_end)


def h(doc, text, level, before=12, after=8):
    """标题。一级 16pt / 二级 14pt / 三级 12pt，均黑体，不缩进。"""
    p = doc.add_paragraph()
    pf = p.paragraph_format
    pf.first_line_indent = Pt(0)
    pf.space_before = Pt(before)
    pf.space_after = Pt(after)
    pf.line_spacing = 1.5
    pf.keep_with_next = True
    size = {1: 16, 2: 14, 3: 12}[level]
    run = p.add_run(text)
    set_cn_font(run, HEAD_FONT, size, bold=True)
    return p


def para(doc, text, indent=True, size=None, align=None, space_after=0):
    p = doc.add_paragraph()
    pf = p.paragraph_format
    pf.first_line_indent = Pt(24) if indent else Pt(0)
    pf.space_after = Pt(space_after)
    if align is not None:
        p.alignment = align
    run = p.add_run(text)
    set_cn_font(run, BODY_FONT, size)
    return p


def bullets(doc, items, size=None):
    """手工排的项目符号：用「·」而不是 Word 列表样式，避免编号与缩进在不同
    机器上重新计算。"""
    for it in items:
        p = doc.add_paragraph()
        pf = p.paragraph_format
        pf.first_line_indent = Pt(0)
        pf.left_indent = Pt(24)
        pf.space_after = Pt(2)
        run = p.add_run("· " + it)
        set_cn_font(run, BODY_FONT, size)


def code(doc, text, size=9):
    """代码块。段落加浅灰底纹 + 等宽字体，不做真正的「代码样式」，
    因为课程模板没有定义这种样式。"""
    for line in text.strip("\n").split("\n"):
        p = doc.add_paragraph()
        pf = p.paragraph_format
        pf.first_line_indent = Pt(0)
        pf.left_indent = Pt(24)
        pf.line_spacing = 1.15
        pf.space_after = Pt(0)
        run = p.add_run(line if line else " ")
        run.font.name = MONO_FONT
        run._element.rPr.rFonts.set(qn("w:eastAsia"), BODY_FONT)
        run.font.size = Pt(size)
        shd = OxmlElement("w:shd")
        shd.set(qn("w:val"), "clear")
        shd.set(qn("w:fill"), "F4F5F7")
        p._p.get_or_add_pPr().append(shd)


def caption(doc, text, before=False):
    p = doc.add_paragraph()
    pf = p.paragraph_format
    pf.first_line_indent = Pt(0)
    if before:
        pf.space_before = Pt(10)
        pf.space_after = Pt(3)
        pf.keep_with_next = True   # 表题不能留在上一页页尾
    else:
        pf.space_before = Pt(4)
        pf.space_after = Pt(10)
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = p.add_run(text)
    set_cn_font(run, BODY_FONT, 10.5)
    run.font.color.rgb = RGBColor(0x44, 0x44, 0x44)


def figure(doc, name, width_cm, caption_text):
    path = FIGS / name
    if not path.exists():
        raise FileNotFoundError(path)
    p = doc.add_paragraph()
    p.paragraph_format.first_line_indent = Pt(0)
    p.paragraph_format.space_before = Pt(8)
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.add_run().add_picture(str(path), width=Cm(width_cm))
    caption(doc, caption_text)


def _repeat_header(row):
    """把首行标记成标题行：跨页时 Word / LibreOffice 会自动重复它。"""
    tr_pr = row._tr.get_or_add_trPr()
    for tag in ("w:tblHeader", "w:cantSplit"):
        el = OxmlElement(tag)
        el.set(qn("w:val"), "true")
        tr_pr.append(el)


def _no_split(row):
    """单行不许跨页断开，否则一行字会被切成上下两半。"""
    tr_pr = row._tr.get_or_add_trPr()
    el = OxmlElement("w:cantSplit")
    el.set(qn("w:val"), "true")
    tr_pr.append(el)


def set_widths(t, widths_cm):
    """真正把列宽写死在 OOXML 里。

    只设 cell.width 是不够的：Word 排版时先看 tblGrid/gridCol，那个还是
    建表时按等分算出来的，于是所有列宽一律被拉平（实测 6 列的表每列都被
    挤成 2.3cm，长队列名换行成两行）。这里三处一起改：

        tblGrid/gridCol@w:w   列宽的权威来源
        tc/tcPr/tcW           每个单元格自己的宽度
        tblPr/tblW            整表宽度，并注明单位是 dxa（twips）

    另外不要手工 append tblLayout —— tblPr 的子元素顺序是固定的，
    追加在 tblLook 之后属于非法位置，Word 会整条忽略；t.autofit = False
    本身已经写了位置正确的 tblLayout=fixed。
    """
    for gc, w in zip(t._tbl.tblGrid.findall(qn("w:gridCol")), widths_cm):
        gc.set(qn("w:w"), str(int(w * 567)))        # 1cm = 567 twips
    for i, w in enumerate(widths_cm):
        for c in t.columns[i].cells:
            c.width = Cm(w)
    tbl_w = t._tbl.tblPr.find(qn("w:tblW"))
    if tbl_w is None:
        tbl_w = OxmlElement("w:tblW")
        t._tbl.tblPr.append(tbl_w)
    tbl_w.set(qn("w:type"), "dxa")
    tbl_w.set(qn("w:w"), str(int(sum(widths_cm) * 567)))


def table(doc, header, rows, widths, caption_text, fs=10, head_fs=10, left_cols=()):
    """排一张三线表。

    left_cols 指定哪几列要左对齐：默认只有首列左对齐（列名），
    但像术语表、说明表那种「第二列是整段文字」的，两边都左对齐才读得下去。
    """
    # 正文可用宽度 = A4 21cm - 左右边距 3.17cm × 2 = 14.66cm。
    # 各表手写的列宽总和常常超一点，超了就会把最后一列挤成竖排，这里统一按比例缩回。
    avail = 14.55
    if sum(widths) > avail:
        k = avail / sum(widths)
        widths = [w * k for w in widths]
    # 中文排版惯例：表题在表上方，图题在图下方
    caption(doc, caption_text, before=True)
    t = doc.add_table(rows=1, cols=len(header))
    t.style = "Table Grid"
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    t.autofit = False          # python-docx 会顺带写上位置正确的 tblLayout=fixed
    set_widths(t, widths)

    _repeat_header(t.rows[0])

    for i, txt in enumerate(header):
        cell = t.rows[0].cells[i]
        cell.text = ""
        p = cell.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.first_line_indent = Pt(0)
        p.paragraph_format.line_spacing = 1.0
        run = p.add_run(txt)
        set_cn_font(run, HEAD_FONT, head_fs, bold=True)
        shd = OxmlElement("w:shd")
        shd.set(qn("w:val"), "clear")
        shd.set(qn("w:fill"), "E8EDF3")
        cell._tc.get_or_add_tcPr().append(shd)

    for r in rows:
        row = t.add_row()
        _no_split(row)
        cells = row.cells
        for i, txt in enumerate(r):
            cells[i].text = ""
            p = cells[i].paragraphs[0]
            p.paragraph_format.first_line_indent = Pt(0)
            p.paragraph_format.line_spacing = 1.0
            p.alignment = (WD_ALIGN_PARAGRAPH.LEFT
                           if i == 0 or i in left_cols
                           else WD_ALIGN_PARAGRAPH.CENTER)
            run = p.add_run(str(txt))
            set_cn_font(run, BODY_FONT, fs)

    # 表后留一点空，避免下一段紧贴表格
    gap = doc.add_paragraph()
    gap.paragraph_format.space_before = Pt(0)
    gap.paragraph_format.space_after = Pt(0)
    gap.paragraph_format.line_spacing = 0.6
    return t


def toc(doc):
    """目录。课程模板没有给目录样式，这里手工排两级条目 + 点线 + 页码。

    页码是从渲染出的 PDF 里反向量出来的（正文第 1 页 = 合并后 PDF 第 9 页），
    不是 Word 自动域。项目之所以这样做，是因为报告是脚本生成的，而域要等
    打开文档才更新，交上去的 PDF/打印稿里会是一片空白。代价是正文一改动
    就得重跑一次 make_report.py 再核对本表——第 3.2 节把这个坑记了进去。
    """
    h(doc, "目　　录", 1, before=0, after=18)
    entries = [
        ("1  引言", 0, 1),
        ("1.1  编写目的", 1, 1),
        ("1.2  背景", 1, 1),
        ("1.3  定义", 1, 2),
        ("1.4  参考资料", 1, 2),
        ("2  实际开发结果", 0, 4),
        ("2.1  产品", 1, 4),
        ("2.1.1  项目概述", 2, 4),
        ("2.1.2  顶层结构设计", 2, 6),
        ("2.1.3  数据库设计", 2, 8),
        ("2.2  主要功能和性能", 1, 9),
        ("2.2.1  技术路线", 2, 9),
        ("2.2.2  详细设计", 2, 10),
        ("2.3  基本流程", 1, 16),
        ("2.3.1  系统实现原理", 2, 16),
        ("2.3.2  处理流程", 2, 16),
        ("2.3.3  核心算法", 2, 18),
        ("2.4  进度", 1, 20),
        ("3  开发工作评价", 0, 22),
        ("3.1  测试", 1, 22),
        ("3.1.1  单元测试", 2, 22),
        ("3.1.2  集成测试", 2, 23),
        ("3.1.3  压力测试", 2, 23),
        ("3.1.4  功能测试", 2, 33),
        ("3.1.5  测试的整体不足", 2, 34),
        ("3.2  出错原因的分析", 1, 34),
        ("4  经验与教训", 0, 40),
        ("附录 A  源码结构", 0, 42),
        ("附录 B  实验数据字段说明", 0, 42),
    ]
    for text, lv, page in entries:
        p = doc.add_paragraph()
        pf = p.paragraph_format
        pf.first_line_indent = Pt(0)
        pf.left_indent = Pt(lv * 18)
        # 行距按条目数反算：目录必须一页装下，多一条就要再压一点。
        # 压到 1.32 时 29 条刚好溢出，挤出一张只有页码的空白页——
        # 所以这里不是随手写的数字，改条目就得跟着改它。
        pf.line_spacing = 1.24
        pf.space_after = Pt(0)
        pf.tab_stops.add_tab_stop(Cm(14.55), WD_TAB_ALIGNMENT.RIGHT,
                                  WD_TAB_LEADER.DOTS)
        run = p.add_run(text + "\t" + str(page))
        set_cn_font(run, BODY_FONT, 12)
    # 目录单独一节，不编页码：目录自己占一页，正文的页码必须从 1 起算，
    # 否则目录里写的「1 引言……1」和页脚上的「2」对不上。
    doc.add_section(WD_SECTION.NEW_PAGE)


# ================================================================ 正文
def chapter1(doc):
    h(doc, "1  引言", 1, before=0)

    h(doc, "1.1  编写目的", 2)
    para(doc, "本报告是《编程能力提升》课程期末项目的开发总结，对应选题列表第 15 题"
              "「电商“秒杀”系统的订单处理队列优化」。报告按 GB 8567—88《计算机软件"
              "产品开发文件编制指南》中项目开发总结报告的格式编写，记录本项目从选题"
              "理解、方案设计、编码实现到实验验证的完整过程。")
    para(doc, "报告的预期读者是课程任课教师和同组同学。对任课教师而言，本报告是评价"
              "选题意义、技术路线、设计内容、理论应用和达成度的依据；对后续要在这个"
              "代码基础上继续开发的人而言，本报告第 2 章的设计说明和第 3 章的出错"
              "原因分析比最终代码本身更有参考价值。")

    h(doc, "1.2  背景", 2)
    para(doc, "本项目名称为「秒杀订单队列优化实验平台」，开发出的软件系统同名为"
              "seckill-order-queue。它由两部分组成：一个可替换组件的秒杀订单处理"
              "引擎（Java 21 编写，核心在 order/SeckillEngine.java），以及一块用于"
              "实时观察系统状态并施加压力的 Web 监控面板。")
    para(doc, "项目的任务提出者是《编程能力提升》课程任课教师薛岗，开发者是云南大学"
              "软件学院 2026-2027 学年第一学期《编程能力提升》课程第 15 组的两位同学。"
              "该软件的预期用户不是真实电商企业的运维人员，而是参与本课程学习、需要"
              "直观理解「高并发下不同并发原语差多少」的学生——这一点决定了系统"
              "设计上把「可替换」和「可观测」放在比「功能完整」更高的位置。")
    para(doc, "开发过程在本机完成，开发环境为 Windows 11、JDK 21.0.10、Apache Maven "
              "3.9，运行时不需要外部数据库服务：持久化采用嵌入式 H2 2.3.232，"
              "Web 服务采用 JDK 自带的 com.sun.net.httpserver.HttpServer，"
              "整包打包成单个可执行 jar（target/seckill.jar，约 2.8 MB）。")

    h(doc, "1.3  定义", 2)
    para(doc, "下表列出本报告中反复出现、且含义可能与日常理解不同的术语。"
              "其中前四个是本项目自定义的指标口径，如果不先说明，后文的数字会被误读。")
    table(
        doc,
        ["术语", "含义"],
        [
            ["秒杀（seckill）", "库存在极短时间内被大量并发请求争抢的销售场景。其本质特征"
                          "不是「访问量大」，而是所有请求都要原子地修改同一份库存"],
            ["超卖（oversell）", "实际成交数量超过初始库存。秒杀系统的正确性底线，"
                          "本项目的所有实验都以 oversold=0 为通过前提"],
            ["tps", "每秒处理的请求数（total_requests / duration），包含被拒绝的请求。"
                    "它反映「系统吞吐」，但不反映业务成果"],
            ["order_tps", "每秒生成的成交订单数（success / duration）。本项目自定义指标，"
                          "用于区分「系统在忙」和「系统在成事」"],
            ["soldout_ms", "从压测开始到第一次出现「已售罄」所花的时间（毫秒）。"
                           "用于衡量系统响应抢购的速度"],
            ["CAS", "Compare-And-Swap，比较并交换。一种无锁并发原语，"
                    "java.util.concurrent.atomic 包的基础"],
            ["MPSC", "Multi-Producer Single-Consumer，多生产者单消费者队列模型"],
            ["伪共享（false sharing）", "两个线程各自修改同一缓存行内的不同变量，"
                                 "因缓存一致性协议而互相使对方缓存失效，导致性能下降"],
            ["对账恒等式", "本项目用于判定一致性的等式：剩余库存＋已售＋已关闭＋死信"
                        "＝初始库存"],
            ["死信（dead letter）", "无法正常处理、被隔离保存下来等待重放的消息。"
                             "本项目指落库失败的订单"],
        ],
        [3.6, 11.4],
        "表 1-1  术语与指标口径定义",
        left_cols=(1,),
    )

    h(doc, "1.4  参考资料", 2)
    refs = [
        "[1] GB 8567—88. 计算机软件产品开发文件编制指南[S]. 北京: 中国标准出版社, 1988.",
        "[2] Goetz B, Peierls T, Bloch J, et al. Java Concurrency in Practice[M]. "
        "Boston: Addison-Wesley, 2006: 15-58, 221-246.",
        "[3] Herlihy M, Shavit N. The Art of Multiprocessor Programming[M]. "
        "2nd ed. Cambridge: Morgan Kaufmann, 2020: 231-258.",
        "[4] Lea D. Concurrent Programming in Java: Design Principles and Patterns[M]. "
        "2nd ed. Boston: Addison-Wesley, 1999: 197-214.",
        "[5] Oracle. Java Platform, Standard Edition 21 API Specification: "
        "java.util.concurrent 包说明[EB/OL]. "
        "https://docs.oracle.com/en/java/javase/21/docs/api/java.base/java/util/concurrent/package-summary.html, "
        "2023-09-19.",
        "[6] Shipilëv A. The JVM Anatomy Park: False Sharing[EB/OL]. "
        "https://shipilev.net/jvm/anatomy-quarks/, 2017.",
        "[7] 周志明. 深入理解 Java 虚拟机: JVM 高级特性与最佳实践[M]. 第 3 版. "
        "北京: 机械工业出版社, 2019: 373-408.",
    ]
    for r in refs:
        p = doc.add_paragraph()
        pf = p.paragraph_format
        pf.first_line_indent = Pt(0)
        pf.left_indent = Pt(24)
        pf.line_spacing = 1.4
        pf.space_after = Pt(4)
        run = p.add_run(r)
        set_cn_font(run, BODY_FONT, 10.5)
    doc.add_page_break()


def chapter2_1(doc):
    h(doc, "2  实际开发结果", 1, before=0)
    h(doc, "2.1  产品", 2)

    h(doc, "2.1.1  项目概述", 3)
    para(doc, "（1）软件需求")
    para(doc, "选题原文是「电商“秒杀”系统的订单处理队列优化」。这句话里三个词各自"
              "对应一层需求：「秒杀」决定了核心矛盾是同一个库存被大量线程争抢；"
              "「订单处理队列」要求请求线程与订单落库解耦，中间必须有一个缓冲；"
              "「优化」要求的是对比而不是「写一个能跑的秒杀」，所以系统必须能把队列、"
              "锁、线程池、限流、去重这些部件换掉再跑同一份压力。")
    para(doc, "由此确定三条设计红线，后续所有设计决策都受它们约束：")
    bullets(doc, [
        "正确性优先于性能：库存扣减必须绝对不超卖，成交订单数不得超过初始库存。"
        "这一点不接受任何「性能换正确性」的取舍。",
        "组件必须可替换：库存扣减策略、任务队列、限流器、去重器、订单存储全部藏在接口"
        "后面，由工厂按配置装配。业务代码（SeckillEngine）不允许出现具体实现类名。",
        "必须可观测：没有指标就只能凭感觉说「快了」。系统要能实时给出剩余库存、成交数、"
        "吞吐、分位延迟和队列深度。",
    ])
    para(doc, "（2）运行环境")
    para(doc, "系统是单机部署的命令行 + 浏览器应用，没有外部服务依赖。具体环境要求见表 2-1。")
    table(
        doc,
        ["项目", "要求", "本项目实际使用"],
        [
            ["操作系统", "Windows 10/11、Linux 或 macOS", "Windows 11"],
            ["Java 运行时", "JDK 17 及以上（本项目的 record、"
                       "模式匹配等语法需要 17+）", "JDK 21.0.10（LTS）"],
            ["构建工具", "Apache Maven 3.6+", "Maven 3.9"],
            ["内存", "≥ 2 GB 堆内存（压力实验需 -Xms2g -Xmx2g）", "31.8 GB 物理内存"],
            ["数据库", "无需安装，H2 以嵌入式文件模式运行", "H2 2.3.232"],
            ["浏览器", "支持 ES2020 与 Canvas 的现代浏览器", "Chrome / Edge"],
            ["网络", "仅需本机回环，不依赖外网"
                 "（Chart.js 已本地化，断网可用）", "localhost"],
        ],
        [3.0, 7.0, 5.0],
        "表 2-1  运行环境要求",
        left_cols=(1, 2),
    )
    para(doc, "（3）质量要求")
    para(doc, "针对课程项目的规模，我们把质量要求收敛为可验证的四条，而不是笼统的"
              "「稳定可靠」：")
    table(
        doc,
        ["质量属性", "具体要求", "验证方式"],
        [
            ["正确性", "任何并发强度下 oversold = 0；"
                    "对账恒等式成立", "99 组实验全部断言；E6 专项正确性实验"],
            ["一致性", "同一 requestId 不得产生多张订单", "E5 实验的 duplicate_orders 断言"],
            ["可恢复性", "落库失败不得丢单；超时未支付必须回补库存",
             "E6 的 store-failure 与 expire-restore 子实验"],
            ["性能", "库存 1000 件、请求 20 万条时，售罄判定应在 50 ms 内完成；"
                   "单机有效成交吞吐 ≥ 1.5 万单/秒", "E7 极端流量实验"],
        ],
        [3.0, 7.4, 4.6],
        "表 2-2  质量要求与验证方式",
        left_cols=(1, 2),
    )
    para(doc, "第四条性能指标的设计依据值得一提：20 万请求 / 1000 件库存相当于 200 倍的"
              "超卖比，在真实秒杀场景里属于常态。这个配置下绝大部分请求注定失败，所以"
              "真正有意义的指标不是「跑得多快」，而是「多快判定售罄」和「有效成交通道"
              "有多宽」，这也是后面把 tps 拆成三个数的原因。")

    para(doc, "（4）程序组成")
    para(doc, "系统共 36 个 Java 源文件、4331 行，另有 4 个前端资源文件。按目录组织，"
              "各程序的名称、层次关系与程序量见表 2-3。表中省略了 getter、"
              "构造器等机械代码对行数的贡献。")
    table(
        doc,
        ["目录 / 程序", "层次", "行数", "职责"],
        [
            ["order/SeckillEngine.java", "核心", "353", "秒杀主链路：限流→去重→扣减→"
                                                    "建单→入队→落库"],
            ["order/（OrderTask、Builder）", "核心", "含上", "任务载体与引擎装配器"],
            ["stock/（6 个类）", "组件", "386", "5 种库存扣减实现 + 1 个故意超卖的反例"],
            ["queue/（3 个类）", "组件", "179", "自写 MPSC 环形队列 + JDK 队列适配"],
            ["dedup/（3 个类）", "组件", "103", "ConcurrentHashMap 去重 + 布隆过滤器"],
            ["ratelimit/（3 个类）", "组件", "157", "令牌桶 + 滑动窗口"],
            ["metrics/（2 个类）", "组件", "294", "计数器 + 固定分桶延迟直方图"],
            ["persistence/（3 个类）", "组件", "449", "内存存储、H2 存储、对账与超时扫描"],
            ["server/（4 个类）", "表示", "865", "HTTP 服务、路由、JSON 序列化、入口"],
            ["bench/（6 个类）", "实验", "1378", "实验运行器、负载发生器、队列微基准、"
                                            "超卖探针、CSV 输出"],
            ["domain/（3 个类）", "公共", "57", "订单、请求、结果三个 record"],
            ["前端（html/css/js）", "表示", "809", "监控面板，含本地化 Chart.js"],
            ["测试（2 个类）", "测试", "215", "库存并发测试、环形队列测试"],
        ],
        [5.2, 1.4, 1.4, 7.0],
        "表 2-3  程序组成与程序量",
        left_cols=(3,),
    )
    para(doc, "版本方面，整个开发过程在同一个 Git 仓库的 main 分支上推进，"
              "提交历史即版本序列，最终交付版本号定为 v1.0.0。没有并行维护多个版本，"
              "因为课程项目只有两位开发者在同一台机器上工作，"
              "分支带来的合并成本高于收益。")

    h(doc, "2.1.2  顶层结构设计", 3)
    para(doc, "系统自上而下分四层，层与层之间只通过接口或 HTTP 通信。"
              "分层的核心目的是让「可替换」这件事在代码结构上成立："
              "实验时换一个实现类，业务代码一行都不用改。")
    figure(doc, "figA-系统结构.png", 15.5, "图 2-1  系统顶层结构")
    para(doc, "第一层是浏览器里的监控面板，纯原生 HTML/CSS/JavaScript，"
              "图表用本地化的 Chart.js。它每 2 秒拉一次 /api/metrics 更新指标卡与曲线，"
              "每 3 秒拉一次 /api/orders 刷新订单列表。轮询而不是 WebSocket，"
              "是因为面板的刷新粒度本来就在秒级，长连接带来的复杂度换不来收益。")
    para(doc, "第二层是 server 层，用 JDK 自带的 HttpServer，不引入 Spring 等框架。"
              "这样做有两个原因：一是课程项目的接口数量只有 8 个，"
              "框架的收益不足以抵消它对可读性的影响；二是 JDK 自带的服务器不占用"
              "任何依赖，打出来的 jar 只有 2.8 MB，现场答辩时一个命令就能跑起来。")
    para(doc, "第三层是核心链路 SeckillEngine。它的六个步骤在图 2-1 中间用红框标出，"
              "其中第③④⑤步是实验的对象。这一段的设计原则是：请求线程上只做"
              "「判断 + 计数 + 入队」这类微秒级操作，任何可能阻塞的操作（数据库写入）"
              "都推到独立消费线程里。")
    para(doc, "第四层是五组可替换组件。每一组都以接口形式暴露，"
              "由 ApiHandler 的工厂方法按配置字符串装配。"
              "这五个接口也是全部对比实验的被试对象：换一个实现，"
              "同一份压测代码就能量出差异。")

    h(doc, "2.1.3  数据库设计", 3)
    para(doc, "持久化采用嵌入式 H2，以文件模式运行在 data/ 目录下。选 H2 而不是 MySQL "
              "的理由很实际：课程作业需要在答辩现场运行，"
              "不能要求评委机器上先装一个数据库服务；而 H2 的 SQL 方言与 MySQL 兼容度"
              "足够高，接口抽象之后换实现只需替换一个类。")
    para(doc, "数据库只有一张表。这是有意为之——秒杀系统的瓶颈在库存扣减，"
              "不在表结构复杂度，多加表只会让对账变难。")
    code(doc, """
CREATE TABLE orders (
    order_id   BIGINT      PRIMARY KEY,
    user_id    BIGINT      NOT NULL,
    sku_id     BIGINT      NOT NULL,
    request_id VARCHAR(64) NOT NULL,
    status     VARCHAR(16) NOT NULL,
    created_ms BIGINT      NOT NULL,
    paid_ms    BIGINT      NOT NULL DEFAULT 0
);
CREATE INDEX idx_user    ON orders(user_id);
CREATE INDEX idx_status  ON orders(status);
CREATE INDEX idx_created ON orders(created_ms);
""")
    caption(doc, "代码 2-1  订单表结构")
    para(doc, "三个索引各有明确用途，不是「加上总没坏处」：idx_user 服务于「我的订单」"
              "这类按用户查询；idx_status 服务于对账统计（按状态分组计数）；"
              "idx_created 服务于超时扫描，其查询条件是 "
              "WHERE status = 'CREATED' AND created_ms < ?，"
              "两个条件都能用上索引。")
    para(doc, "订单状态只有四个，转移关系见图 2-2。设计上容易出错的地方在 DEAD 状态："
              "落库失败时既不能丢弃订单（用户已经付了钱），也不能让它停在 CREATED "
              "（超时扫描会把库存回补掉，等于白送一件货），所以单独设了死信状态，"
              "等待重放。")
    figure(doc, "figC-订单状态机.png", 13.0, "图 2-2  订单状态机")
    para(doc, "状态机之外还有一条贯穿全系统的约束，即对账恒等式：")
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.first_line_indent = Pt(0)
    p.paragraph_format.space_before = Pt(6)
    p.paragraph_format.space_after = Pt(6)
    run = p.add_run("剩余库存 ＋ 已售 ＋ 已关闭 ＋ 死信 ＝ 初始库存")
    set_cn_font(run, HEAD_FONT, 12, bold=True, color=RGBColor(0x2F, 0x6F, 0x4E))
    para(doc, "这个等式在每一轮实验结束时都会被断言一次。它比「检查有没有报错」强得多："
              "程序不报错但库存凭空消失的情况，只有等式能发现。第 3 章的 E6 实验就是"
              "围绕它设计的。")


def chapter2_2(doc):
    h(doc, "2.2  主要功能和性能", 2)

    h(doc, "2.2.1  技术路线", 3)
    para(doc, "技术选型围绕一个判断展开：本项目的核心是「对比不同并发原语的差异」，"
              "所以任何会掩盖差异的中间层都应该被去掉。由此得出四点：")
    bullets(doc, [
        "语言与并发库选用 Java 21 + JUC。原因是 JUC 提供了同一语义的多种实现"
        "（synchronized / ReentrantLock / StampedLock / AtomicInteger / LongAdder "
        "都能做「有条件的共享状态修改」），这在其他语言里很难凑齐一组可直接对比的样本。",
        "不引入 Web 框架。JDK 自带 HttpServer 足够支撑 8 个 JSON 接口，"
        "引入框架只会让「HTTP 层耗时」这个噪声变大。",
        "实验分两层口径。L1 微基准在进程内直接调 API，测纯并发结构差异；"
        "L2 端到端走完整链路，验正确性并给面板提供演示数据。"
        "全部走 HTTP 会让网络与序列化的噪声淹没队列之间几十纳秒的差异。",
        "图表与报告数据全部由程序生成。实验输出 CSV，画图脚本读 CSV，"
        "报告里的表从 CSV 抄。这样改一次实验参数，图和数据同时更新，"
        "不会出现「报告写 A、实际跑出 B」的情况。",
    ])
    para(doc, "这套路线有一个代价需要说明：因为追求「无中间层」，系统不具备真实电商系统的"
              "分布式能力（没有服务拆分、没有消息中间件、没有分布式锁）。"
              "这是课程项目范围决定的取舍，第 3.1 节的压力测试结论也只适用于单机，"
              "不能外推到集群。")

    h(doc, "2.2.2  详细设计", 3)
    para(doc, "本节按功能模块说明设计。每个模块的设计动机都写进去了，"
              "因为「为什么这么做」比「做了什么」更能说明设计水平。")

    para(doc, "（1）秒杀主链路")
    para(doc, "SeckillEngine.seckill() 是唯一的入口，顺序固定为限流→去重→扣库存→"
              "建单入队→（异步）落库。这个顺序不是随便排的，每一步的位置都有理由：")
    table(
        doc,
        ["步", "动作", "为什么在这个位置"],
        [
            ["①", "限流 tryAcquire()", "最便宜的一道闸。放在最前面，"
                                 "被挡掉的请求不再消耗后面任何开销"],
            ["②", "去重 firstSeen()", "必须在扣库存之前。放在后面的话，"
                                "重复请求已经把库存扣走了，去重就没意义了"],
            ["③", "扣库存 tryDeduct()", "唯一真正需要原子性的操作，也是全系统唯一的争用点"],
            ["④", "建单 + 入队 offer()", "扣减成功才建单。订单号接着库里已有的最大号往下发，"
                                "不以固定值起算；入队失败必须回补库存"],
            ["⑤", "消费线程落库 save()", "异步，与请求线程解耦。失败进死信并回补"],
            ["⑥", "定时扫超时", "每 5 秒扫描一次，30 秒未支付的订单关闭并回补库存"],
        ],
        [1.2, 4.2, 9.6],
        "表 2-4  主链路六步及其排序理由",
        left_cols=(1, 2),
    )
    para(doc, "整个方法的骨架用了 try/finally 保证延迟统计不漏记——"
              "这一点在第 3.2 节会看到它曾出过大问题：")
    code(doc, """
public SeckillResult seckill(SeckillRequest req) {
    long t0 = System.nanoTime();
    metrics.recordRequest();
    try {
        return doSeckill(req, t0);
    } finally {
        // 记在 finally 里：成功、售罄、限流、去重、拒绝全都记，
        // 否则统计出来的只是「幸运儿」的延迟
        metrics.recordRequestLatency(System.nanoTime() - t0);
    }
}
""")
    caption(doc, "代码 2-2  请求入口与延迟统计")

    para(doc, "（2）库存扣减的五种实现")
    para(doc, "这是全项目理论含量最高的部分，也是 E2 实验的被试对象。"
              "五种实现都满足 Stock 接口的四个方法，可以被任意互换：")
    table(
        doc,
        ["实现", "机制", "设计意图"],
        [
            ["SyncStock", "synchronized 方法", "JDK 最古老的方案，作为性能基线"],
            ["LockStock", "ReentrantLock", "显式锁，可中断可超时，语义最灵活"],
            ["StampedStock", "StampedLock 乐观读", "读多写少时几乎无锁，"
                                            "只有真要扣减才升级写锁"],
            ["CasStock", "AtomicInteger + CAS 自旋", "无锁，无线程挂起开销"],
            ["AdderStock", "LongAdder + 显式锁", "分段累加写性能极好，"
                                          "但做条件扣减必须额外加锁"],
            ["AdderStock(unsafe)", "LongAdder 直接判断再加", "故意写错的反例，"
                                                    "用于证明「只换原子计数器不够」"],
        ],
        [3.4, 4.4, 7.2],
        "表 2-5  五种库存扣减实现",
        left_cols=(1, 2),
    )
    para(doc, "其中 unsafe 版本是刻意保留的错误样本，代码只差一行，但语义完全不同：")
    code(doc, """
// 错的：先看有没有货，再加。这两步之间别人可能已经把货扣光了
public boolean tryDeduct() {
    if (sold.sum() < capacity) {   // ← 读到「还有货」
        sold.increment();          // ← 但此刻可能已经是最后一秒
        return true;
    }
    return false;
}
""")
    caption(doc, "代码 2-3  LongAdder 的错误用法（竞态窗口在 sum 与 increment 之间）")
    para(doc, "StampedLock 的乐观读是唯一「读不加锁」的方案，值得单独说明其降级路径：")
    code(doc, """
public boolean tryDeduct() {
    long stamp = lock.tryOptimisticRead();
    int cur = remaining;                    // 裸读，可能是脏数据
    if (!lock.validate(stamp)) {            // 期间有写发生 → 快照作废
        stamp = lock.readLock();            // 降级成悲观读，重读一次
        try { cur = remaining; } finally { lock.unlockRead(stamp); }
    }
    if (cur <= 0) return false;
    long w = lock.writeLock();              // 只有确定要扣减才升级写锁
    try {
        if (remaining <= 0) return false;   // 写锁内必须二次检查
        remaining--;
        return true;
    } finally { lock.unlockWrite(w); }
}
""")
    caption(doc, "代码 2-4  StampedLock 乐观读与降级")
    para(doc, "注意写锁内的二次检查不能省：乐观读的快照通过校验只说明「读的那一刻」"
              "数据一致，从校验通过到真正拿到写锁之间，别的线程完全可能把库存扣完。"
              "这一点在第 3.2 节的出错原因分析里有对应的实测证据。")

    para(doc, "（3）任务队列")
    para(doc, "四种队列覆盖了「有界/无界」和「有锁/无锁」两个维度的组合：")
    table(
        doc,
        ["实现", "结构", "关键性质"],
        [
            ["ArrayBlockingQueue", "数组 + 一把 ReentrantLock", "有界、内存紧凑；"
                                                        "生产消费共用一把锁"],
            ["LinkedBlockingQueue", "链表 + 两把锁", "生产与消费互不阻塞；"
                                            "每个节点一次对象分配"],
            ["LinkedTransferQueue", "链表 + 无锁 CAS", "无界，offer 永不失败；"
                                                "但 size() 要遍历整条链表"],
            ["MpscRingQueue（自写）", "数组 + 槽位序号 + CAS 抢尾", "无锁、零分配；"
                                                        "只支持单生产者"],
        ],
        [4.7, 4.9, 4.95],
        "表 2-6  四种任务队列实现",
    )
    para(doc, "自写的 MpscRingQueue 是全项目唯一直接从零实现的并发数据结构，"
              "五条设计要点如下（实现见 queue/MpscRingQueue.java，115 行）：")
    bullets(doc, [
        "容量取 2 的幂，取模用 pos & mask 位运算，省掉一次除法。容量不满足时构造器直接"
        "抛 IllegalArgumentException，不做静默向上取整——静默修正会让实验配置与实际"
        "不符。",
        "每个槽位配一个 AtomicLong 序号。生产者写完数据后把序号推到 pos+1 作为「发布」"
        "信号；消费者靠比较序号判断该槽是否可读，因此不需要额外的可见性屏障。",
        "多消费者用 VarHandle 的 CAS 抢 tail，抢输的线程重读再试。"
        "这里用 CAS 而不是 fetchAndIncrement，是为了在队列空时能立刻返回 null "
        "而不是把 tail 推出去。",
        "head 只有生产者写，所以不需要任何原子操作——这也正是它不能支持多生产者的原因。"
        "这个限制被实验保留下来当作结论之一：MPSC 队列只在单生产者时成立。",
        "在 head/tail 变量前后各填 7 个 long 字段（p0..p6 / c0..c6），"
        "把两个变量撑到不同缓存行，避免伪共享。",
    ])
    para(doc, "第 5 条在现代 JVM 上其实有争议：JDK 8 之后对象字段的排布会做重排序优化，"
              "手工填充字段未必能把变量分开到不同缓存行。本项目的实测数据（见 3.1 节）"
              "显示填充前后差异在噪声范围内，所以这条设计更像是「按教科书做了，"
              "但没能测出收益」——这一点如实记录在报告里，比写成「填充优化显著提升性能」"
              "更诚实。")

    para(doc, "（4）限流与去重")
    para(doc, "限流器与去重器都放在链路最前，共同职责是「尽早挡掉不该处理的请求」。"
              "两者的实现选择遵循同一原则：宁可牺牲精确性换吞吐，但要能清楚说明"
              "牺牲了多少。")
    table(
        doc,
        ["组件", "实现", "精度特性"],
        [
            ["令牌桶", "以 ×1000 定点数存放在 AtomicLong 中，按纳秒补充",
             "允许突发，长期速率精确"],
            ["滑动窗口", "AtomicLongArray 分桶计数，按时间推进清理过期桶",
             "平滑但边界处有阶梯；窗口容量即瞬时上限"],
            ["ConcurrentHashMap 去重", "putIfAbsent 判首次", "精确，但每个请求一次哈希与插入"],
            ["布隆过滤器去重", "AtomicLongArray 位图 + 2 个哈希", "空间省、速度快；"
                                                        "存在假阳性，会误拒新请求"],
        ],
        [4.0, 6.6, 4.4],
        "表 2-7  限流与去重的实现选择",
        left_cols=(1, 2),
    )
    para(doc, "布隆过滤器的假阳性率在本项目的实测里是个具体数字：在 20 万请求、"
              "0 重复率的配置下，有 4160 个全新请求被误判成重复而拒绝。"
              "这个数字（约 2%）不是估计值，是 E5 实验跑出来的，"
              "也是决定「默认配置用精确去重而不是布隆过滤器」的直接依据。")

    para(doc, "（5）可观测性")
    para(doc, "面板与实验共用同一套 Metrics。三个设计决定值得记录：")
    para(doc, "一是计数用 LongAdder 而不是 AtomicLong。十几个线程每秒几十万次自增，"
              "LongAdder 的分段累加在这种写多读少的场景下优势明显，"
              "而计数值不需要严格的即时一致性（读的时候稍旧一点没关系）。")
    para(doc, "二是延迟用固定分桶直方图，而不是「把所有样本存进列表再排序」。"
              "后者会在几十万样本时吃掉大量内存和 GC 时间。"
              "本项目的直方图每倍频 3 个桶、上限 16.7 秒，共约 73 档，"
              "record() 只是一次数组自增。")
    para(doc, "三是两种延迟分开统计：requestLatency 记全部请求（含被拒的），"
              "e2e 只记成交单的端到端耗时。前者是用户感受，后者是系统真实处理能力。"
              "这两条曲线的走势在 100 倍流量下完全相反，混在一起看会得出错误结论——"
              "详见 3.1.3 节。")

    para(doc, "（6）Web 面板")
    para(doc, "面板由三部分组成：6 张实时指标卡（剩余库存、成交订单、实时吞吐、"
              "P99 延迟、队列深度、超卖/重复计数）、9 项配置表单（切换库存策略、"
              "队列类型、容量、工作线程数、去重方式、限流方式、限流 QPS、库存量、"
              "存储方式）、以及一个负载发生器（并发数、总请求数、是否同一用户、"
              "是否复用 requestId）。")
    para(doc, "面板上有两处刻意的设计。一是「超卖/重复」这张卡永远显示为绿色 0，"
              "一旦变成红色就说明正确性被破坏——把它做成醒目的红色告警而不是普通数字，"
              "是因为答辩演示时最想让人一眼看到的就是它恒为 0。"
              "二是趋势图只保留最近 60 个采样点，不累积历史，"
              "避免长时间运行后前端内存无限增长。")
    para(doc, "面板还承担一个不那么显眼的职责：它必须能反复切换配置做对照，"
              "所以每一次切换都要把上一轮的状态彻底收干净——"
              "旧的未完成订单要结清、旧的存储连接要关闭、"
              "新的订单号要接着库里已有的最大号往下发。"
              "这三件事原先都漏了，直到做演示联调时才暴露（详见 3.2 节）。"
              "这也说明「实验脚本」和「可交互面板」对代码的要求不一样："
              "脚本可以每组重建一切，面板得在同一进程里连续换装。")

    para(doc, "（7）性能指标")
    para(doc, "按表 2-2 的四条质量要求，实测结果如下（数据来源见 3.1 节）：")
    table(
        doc,
        ["质量要求", "目标值", "实测值", "结论"],
        [
            ["不超卖", "oversold = 0", "99 组实验均 0"
                                "（3 组例外均为故意的对照组）；"
                                "故意写错的 AdderUnsafe 另行测了复现率，见 3.1.3", "达到"],
            ["重复下单", "duplicate_orders = 0", "开启去重后全部为 0", "达到"],
            ["售罄判定速度", "≤ 50 ms", "23.5 ～ 45.7 ms"
                                "（20 万至 2000 万请求）", "达到"],
            ["有效成交吞吐", "≥ 15000 单/秒", "库存充足时 60 万单/秒；"
                                    "库存 1000 件时 2.2 万单/秒", "达到"],
        ],
        [3.4, 4.6, 7.0],
        "表 2-8  性能指标达成情况",
        left_cols=(1, 2),
    )
    para(doc, "最后一行需要解释：「库存充足时」指的是 E1/E3 的微基准配置"
              "（库存 400 万、请求 200 万），此时指标反映的是引擎的极限处理能力；"
              "「库存 1000 件时」是 E7 的真实业务配置，"
              "2.2 万单/秒已经接近这 1000 件库存的理论上限——"
              "库存本身就是瓶颈，再快的引擎也没法卖出超过 1000 件。")


def chapter2_3(doc):
    h(doc, "2.3  基本流程", 2)

    h(doc, "2.3.1  系统实现原理", 3)
    para(doc, "系统的实现原理可以概括为一句话：把「判定」和「执行」拆开，"
              "让请求线程只做判定，把所有耗时动作推到消费线程。")
    para(doc, "这样拆的理由是量级差异。库存扣减是一条 CAS 或一次加锁，几十纳秒；"
              "而一次 H2 落库是毫秒级，相差四个数量级。如果让请求线程同步做落库，"
              "即使库存判定再快，整体吞吐也被落库锁死在各式几十万每秒。"
              "把落库异步化之后，引擎吞吐可以做到千万级（见 E1/E3 的微基准数据），"
              "代价是需要处理「扣了库存但订单没落成」这种中间状态——"
              "这正是补偿逻辑存在的理由。")

    h(doc, "2.3.2  处理流程", 3)
    para(doc, "一次抢购请求的完整流程见图 2-3。图中右列是五个失败分支，"
              "其中第④⑤两个分支要执行库存回补，这是全流程最关键也最容易漏的地方。")
    figure(doc, "figB-核心链路.png", 12.6, "图 2-3  秒杀请求处理流程")
    para(doc, "第④步的补偿如果漏掉，后果是「商品凭空消失」：库存已经减了 1，"
              "但队列满了没入队，订单不存在，用户看到「系统繁忙」重新点，"
              "库存却已经少了。这个 bug 在真实系统里表现为「明明还有货但显示售罄」，"
              "排查起来非常困难，因为它不报错、不抛异常，只是数字对不上。"
              "代码里只有一行，但必须有：")
    code(doc, """
if (!queue.offer(task)) {
    stock.restore();                 // 扣了没入队，必须还回去
    metrics.recordRejected();
    return SeckillResult.fail(SeckillResult.Status.REJECTED);
}
""")
    caption(doc, "代码 2-5  入队失败的库存回补")
    para(doc, "第⑤步落库失败的补偿要更复杂一些。此时订单已经建好、用户可能已经看到"
              "「抢购成功」，不能简单丢弃，所以走死信：")
    code(doc, """
try {
    store.save(task.order());
} catch (RuntimeException e) {
    metrics.recordDeadLetter();
    stock.restore();                 // 没落成库，库存还给别人
    deadLetters.add(task.order());   // 但订单本身留着，等重放
}
""")
    caption(doc, "代码 2-6  落库失败的死信处理")
    para(doc, "超时回补是第三条补偿路径，由 expire-sweeper 线程每 5 秒执行一次："
              "把超过 30 秒仍是 CREATED 的订单批量改成 CLOSED，"
              "并对每一条回补库存。三条补偿路径合起来保证了对账恒等式成立。")

    h(doc, "2.3.3  核心算法", 3)
    para(doc, "本节给出三个核心算法的实现细节。选这三个是因为它们分别代表了"
              "「用现成并发原语」「从零实现无锁结构」「用近似结构换空间」"
              "三种不同的技术取向。")
    para(doc, "（1）库存扣减的 CAS 自旋")
    para(doc, "CasStock 用 AtomicInteger 的 compareAndSet 实现条件扣减。"
              "关键在于「读—判—改」三步必须是同一个原子操作，"
              "不能拆成先 get 再 compareAndSet（那样就成了 AdderStock 的错误版）：")
    code(doc, """
public boolean tryDeduct() {
    for (;;) {
        int cur = remaining.get();
        if (cur <= 0) return false;
        if (remaining.compareAndSet(cur, cur - 1)) {
            deducted.increment();
            return true;
        }
        // CAS 失败说明别人抢先改了，重读再试
    }
}
""")
    caption(doc, "代码 2-7  基于 CAS 的条件扣减")
    para(doc, "这个算法的性质分析：无锁（无阻塞）、无饥饿（任何线程都有机会成功）、"
              "但高争用下可能大量自旋。实测在 1024 线程压测时 CasStock 仍有 "
              "175 万次/秒的吞吐，说明在本项目的争用强度下自旋成本尚可接受。"
              "如果线程数继续上升（比如上千核），自旋会开始明显浪费 CPU，"
              "届时应改用排队式结构（如 LongAdder 的思路）。")
    para(doc, "（2）MPSC 环形队列的槽位序号发布")
    para(doc, "环形队列的经典难题是「如何区分一个槽位是空的还是刚被读走的」。"
              "本项目的做法是给每个槽位配一个序号，用它同时表达两个含义：")
    code(doc, """
// 生产者：抢占 head（非原子，仅单生产者），写入后发布序号
int pos = (int) (h & mask);
while (seq.get(pos) != h) Thread.onSpinWait();   // 等该槽被消费释放
slots[pos] = item;
seq.set(pos, h + 1);                             // 发布：序号 = 位置 + 1
head++;

// 消费者：CAS 抢 tail，靠序号判断可读
for (;;) {
    long t = tail.get();
    int pos = (int) (t & mask);
    if (seq.get(pos) == t + 1) {                 // 该槽已发布
        if (tail.compareAndSet(t, t + 1)) {
            Object v = slots[pos];
            seq.set(pos, t + capacity);          // 释放槽位给下一轮
            return v;
        }
    } else {
        return null;                             // 空队列，不阻塞
    }
}
""")
    caption(doc, "代码 2-8  环形队列的序号发布机制")
    para(doc, "seq.set(pos, t + capacity) 这一行是设计上的巧思："
              "把槽位序号推进「一个容量」，就表示该槽在下一轮循环中可以被重新写入，"
              "生产者只需比较 seq.get(pos) 是否等于当前的 head 即可判断槽位是否空闲。"
              "这样既不需要额外的空/满标记，也不会出现「空队列与满队列都是 head==tail」"
              "的经典歧义。")
    para(doc, "（3）布隆过滤器的哈希")
    para(doc, "去重用的布隆过滤器需要把「用户 ID + 请求 ID」映射到位图的两个位置。"
              "哈希函数用 MurmurHash3 的终混（finalizer）常数，"
              "这是因为它能把输入的低位差异扩散到全部 64 位，"
              "而位图取模恰好依赖低位：")
    code(doc, """
private static long mix(long k) {
    k ^= k >>> 33;
    k *= 0xff51afd7ed558ccdL;
    k ^= k >>> 33;
    k *= 0xc4ceb9fe1a85ec53L;
    k ^= k >>> 33;
    return k;
}

public boolean firstSeen(long userId, String requestId) {
    long h1 = mix(userId * 31 + requestId.hashCode());
    long h2 = mix(h1);
    boolean seen = true;
    for (int i = 0; i < hashCount; i++) {
        long bit = Math.abs(h1 + i * h2) % bitCount;
        int word = (int) (bit >>> 6);
        long mask = 1L << (bit & 63);
        // 全 1 说明全都见过；有一个 0 就是新请求
        if ((bits.get(word) & mask) == 0) seen = false;
        bits.getAndUpdate(word, w -> w | mask);      // 顺手置位
    }
    return !seen;
}
""")
    caption(doc, "代码 2-9  布隆过滤器的双哈希与位图置位")
    para(doc, "用 h1 + i×h2 生成多个哈希值是 Kirsch-Mitzenmacher 的经典做法，"
              "只需两个哈希就能模拟出 k 个独立哈希的效果。"
              "这个实现的假阳性率取决于位图大小与哈希个数，"
              "本项目配置为 2^20 位（128 KB）× 4 个哈希，"
              "理论假阳性率约 1.7%，实测 2.0%（4160 / 200000），"
              "与理论值吻合。")


def chapter2_4(doc):
    h(doc, "2.4  进度", 2)
    para(doc, "项目原定按「调研一周、设计一周、实现两周、实验与文档两周」共六周推进。"
              "实际执行时把调研与设计压缩到了一周半，实验与文档阶段延长，"
              "总体进度基本符合计划，中期末尾略有延迟。")
    table(
        doc,
        ["阶段", "原定时间", "实际时间", "主要产出", "偏差原因"],
        [
            ["选题理解与方案调研", "1 周", "4 天", "题目拆解、三条设计红线",
             "课程材料明确，题目歧义少"],
            ["系统设计与接口定义", "1 周", "5 天", "五个可替换接口、数据库表结构",
             "接口数量少，设计比预期快"],
            ["核心引擎实现", "1 周", "6 天", "SeckillEngine 与全部组件实现",
             "MpscRingQueue 从零实现比预估多花两天"],
            ["Web 面板实现", "1 周", "4 天", "监控面板、8 个 API 接口", "无框架，反而更快"],
            ["实验框架与数据采集", "1 周", "7 天", "7 组实验、99 个配置、3 份 CSV",
             "三次返工：测量缺陷导致数据全部作废重跑"],
            ["数据分析与报告撰写", "1 周", "进行中", "3 份设计文档、10 张图、本报告",
             "实验结果反复推翻初期判断，分析耗时超出预期"],
        ],
        [4.0, 2.4, 2.4, 5.4, 4.4],
        "表 2-9  计划进度与实际进度对比",
        left_cols=(3,),
    )
    para(doc, "延迟主要集中在实验阶段，原因值得记录：实验框架本身写出来只用了三天，"
              "但前后返工了三次。第一次是延迟直方图不是线程安全的，"
              "分位数算错；第二次是工厂复用有状态对象，导致 26 组实验的成功数全为 0；"
              "第三次是队列深度采样本身成了被测对象，使队列对比结论完全反转。"
              "每次返工都意味着要重跑 99 个配置（约 5 分钟）再加重新画图，"
              "累计损失约两天。")
    para(doc, "事后来看，这三次返工并不是浪费：它们各自对应一类典型的测量错误——"
              "工具不线程安全、状态泄漏、观测干扰，这三类错误在任何性能测量里都会遇到，"
              "踩过一遍比只在书上看过要牢。第 3.2 节把它们逐条记录了下来。")


def chapter3_1(doc):
    h(doc, "3  开发工作评价", 1)
    h(doc, "3.1  测试", 2)
    para(doc, "测试分四层：单元测试验证单个并发原语的行为，集成测试验证组件拼装后"
              "仍然正确，压力测试测量性能并验证高并发下的正确性，"
              "功能测试验证面板与接口的可用性。四层的判据不同："
              "前两层看「对不对」，第三层看「快不快且仍然对」，第四层看「能不能用」。")

    h(doc, "3.1.1  单元测试", 3)
    para(doc, "单元测试用 JUnit 5，共 9 个测试方法，覆盖两类最危险的组件："
              "库存扣减和环形队列。选择这两个而不是「尽可能多的类」，"
              "是因为它们一旦出错，错误是静默的——不会抛异常，只是数字对不上。")
    table(
        doc,
        ["测试方法", "被测对象", "断言", "结果"],
        [
            ["syncExactlySold", "SyncStock", "256 线程各扣 50 次，库存 1000，"
                                       "成功数恰为 1000", "通过"],
            ["lockExactlySold", "LockStock", "同上", "通过"],
            ["stampedExactlySold", "StampedStock", "同上", "通过"],
            ["casExactlySold", "CasStock", "同上", "通过"],
            ["adderSafeExactlySold", "AdderStock（安全版）", "同上", "通过"],
            ["adderUnsafeOversells", "AdderStock（unsafe）", "成功数 > 1000，"
                                                      "证明该实现会超卖", "通过"],
            ["singleThreadInOut", "MpscRingQueue", "单线程进出队顺序正确", "通过"],
            ["capacityMustBePowerOfTwo", "MpscRingQueue", "容量非 2 的幂时抛"
                                                   "IllegalArgumentException", "通过"],
            ["eightConsumersNoLoss", "MpscRingQueue", "8 个消费者处理 20 万元素，"
                                               "不丢不重", "通过"],
        ],
        [5.0, 4.2, 6.4, 1.8],
        "表 3-1  单元测试用例",
        left_cols=(1,),
    )
    para(doc, "第 6 个测试是刻意写成「断言错误」的：它不是验证代码正确，"
              "而是验证「这段故意写错的代码确实会错」。把它做成通过的测试，"
              "是为了防止后续有人「顺手修好」unsafe 版本——"
              "那样 E2 的负面对照就没了。这个做法在实践中称为锁定缺陷（defect pinning）。")
    para(doc, "执行结果：Tests run: 9, Failures: 0, Errors: 0，BUILD SUCCESS。")

    h(doc, "3.1.2  集成测试", 3)
    para(doc, "集成测试不复用单元测试框架，而是用一组独立的正确性实验（E6）代替。"
              "理由是集成层面的错误几乎都是「时序相关」的，"
              "用 JUnit 的同步断言很难覆盖，不如直接跑压力。")
    table(
        doc,
        ["子实验", "构造的场景", "验证目标", "结果"],
        [
            ["expire-restore", "库存 100，请求 1000，全部订单不支付，"
                        "等待超时扫描", "超时后库存应全部回补", "closed=100，"
                                                          "remaining 回到 100 ✓"],
            ["store-failure", "库存 50，请求 200，注入必定失败的存储实现",
             "落库失败不得丢单，库存必须回补", "死信 50 条，"
                                    "剩余库存回到 50 ✓"],
            ["accounting-identity", "库存 1000，请求 20 万，正常存储",
             "对账恒等式成立", "状态和 = 200000 = 总请求 ✓"],
        ],
        [3.6, 5.4, 5.0, 3.4],
        "表 3-2  集成测试（E6 正确性实验）",
        left_cols=(1,),
    )
    para(doc, "第二项测试用了「故障注入」：写一个 FailingStore 实现，"
              "save() 直接抛异常，其余方法委托给正常的内存存储。"
              "这是验证补偿逻辑唯一可靠的办法——靠真的把数据库弄挂来复现，"
              "既不可控也不可重复。")

    h(doc, "3.1.3  压力测试", 3)
    para(doc, "压力测试是工作量最大的部分，共 7 组实验、99 个配置。"
              "在给出结论之前，必须先交代三个口径问题，否则所有数字都会被误读。")
    para(doc, "第一个口径：tps 与 order_tps 必须分开看。在库存 1000 件、请求 20 万条的"
              "配置下，19.9 万条请求在扣库存那一步就被拒绝了，整个压测只跑了 63 毫秒。"
              "此时算出的 tps 高达 313 万，但这个数字毫无业务意义——"
              "系统确实「处理」了 20 万条请求，但只卖出 1000 件货。"
              "所以本项目同时报三个数：tps（总请求吞吐）、order_tps（有效成交吞吐）、"
              "soldout_ms（售罄耗时）。")
    para(doc, "第二个口径：E1（队列）与 E3（线程池）是微基准，其余是端到端。"
              "队列一次入队出队只有几十纳秒，20 万请求跑不到 50 毫秒，"
              "噪声会淹没差异。所以这两组用 200 万请求、400 万库存、空存储，"
              "保证每个请求都真的走一遍完整的入队出队。其余组测的是并发结构在实际"
              "链路中的表现，用真实的 20 万请求、1000 库存。")
    para(doc, "第三个口径：一致性判据是先验的，不是跑完看结果编的。"
              "每轮实验开始前就断言 oversold == 0 且 duplicate_orders == 0，"
              "不成立则整轮作废。99 个配置里有 3 个不成立，"
              "且这 3 个都是刻意设置的对照组，第 3.1.4 节会说明。")

    para(doc, "（1）队列对比（E1）")
    para(doc, "先用纯微基准测队列本身，2000 万元素、容量 8192、单生产者。"
              "结果是 LinkedTransferQueue 明显领先：在单生产者单消费者下达到"
              "1291 万元素/秒，是 ArrayBlockingQueue 的 2.2 倍。")
    table(
        doc,
        ["队列", "p=1,c=1", "p=1,c=16", "p=4,c=16", "p=16,c=16"],
        [
            ["ABQ", "596 万", "189 万", "911 万", "1085 万"],
            ["LBQ", "332 万", "368 万", "687 万", "618 万"],
            ["LTQ", "1291 万", "649 万", "734 万", "610 万"],
            ["MpscRing", "872 万", "289 万", "不支持", "不支持"],
        ],
        [3.4, 2.8, 2.8, 2.8, 2.8],
        "表 3-3  队列纯微基准吞吐（元素/秒；ABQ/LBQ/LTQ/MpscRing 分别为 Array / Linked "
        "Blocking / LinkedTransfer / MPSC 环形队列；p=生产者数，c=消费者数）",
    )
    para(doc, "但把队列装进引擎后，结论完全变了。同一组配置下"
              "LinkedTransferQueue 的 order_tps 只有 34.5 万，排在最后；"
              "而它在纯微基准里是最快的。更麻烦的是重跑一次，数字变成 56.3 万，"
              "排名第二——两次结论相反。")
    para(doc, "这个矛盾最终定位到一个具体原因：引擎每成功入队一次就调一次 "
              "queue.size() 更新面板的队列深度。ArrayBlockingQueue.size() 是"
              "拿锁读一个 int，O(1)；而 LinkedTransferQueue.size() 要加锁遍历整条链表，"
              "O(n)。LTQ 是无界队列，一轮 200 万请求全部入队，"
              "链表积压两百万个节点，等于每入队一次遍历两百万节点；"
              "而且链表越跑越长，所以两次跑的数字能差三倍。")
    para(doc, "找到原因后加了一个开关做 A/B 验证，结果非常干净：")
    table(
        doc,
        ["队列", "4 采样", "4 无采样", "16 采样", "16 无采样",
         "32 采样", "32 无采样"],
        [
            ["ABQ", "5.9 万", "5.5 万", "18.0 万", "14.2 万",
             "46.1 万", "31.2 万"],
            ["LBQ", "47.8 万", "56.3 万", "117.8 万", "58.1 万",
             "128.3 万", "153.9 万"],
            ["LTQ", "56.3 万", "401.7 万", "156.9 万", "422.7 万",
             "192.6 万", "381.0 万"],
            ["MpscRing", "45.5 万", "117.8 万", "39.6 万", "56.2 万",
             "21.6 万", "49.5 万"],
        ],
        [2.9, 1.95, 2.1, 1.95, 2.1, 1.95, 2.1],
        "表 3-4  队列深度采样开关的 A/B 对比（order_tps；4/16/32 指消费者线程数，"
        "ABQ/LBQ/LTQ 分别为 Array / LinkedBlocking / LinkedTransfer Queue）",
    )
    figure(doc, "fig2b-采样开关对比.png", 15.0,
           "图 3-1  采样开关对队列排名的影响")
    para(doc, "关掉采样后，LTQ 从 56.3 万跃升到 401.7 万（7 倍），"
              "并且三档线程数都稳定在 380 万以上，方差显著收窄。"
              "这个结果说明了一件比「哪个队列快」更重要的事："
              "观测本身会改变被观测对象。面板上那个看起来很实用的「队列深度」，"
              "实际上给 LTQ 造成了 2 到 7 倍的性能损失，"
              "并直接导致两次实验的排名反转。")
    para(doc, "那最终选哪个？仍然选 ArrayBlockingQueue，尽管它不是最快的。理由有三条："
              "有界（队列满时 offer 返回 false，天然形成背压，不会把内存吃满）、"
              "size() 是 O(1)（监控对它是无害的）、"
              "数组内存连续（GC 压力小）。LTQ 虽然在关掉采样后最快，"
              "但它是无界的——E7 实验里 2000 万请求全部入队，"
              "如果没有采样这个「意外的刹车」，内存压力会以另一种形式爆发。"
              "这就是工程选型和基准测试的区别：基准测试回答「谁更快」，"
              "选型要回答「在我的约束下谁更合适」。")

    para(doc, "（2）库存扣减对比（E2）")
    para(doc, "五种实现 × 五档并发（1/16/64/256/1024），全部 success=1000、"
              "oversold=0。取 order_tps 比较：")
    table(
        doc,
        ["实现", "v=1", "v=16", "v=64", "v=256", "v=1024"],
        [
            ["synchronized", "24957", "37164", "—", "24647", "10426"],
            ["ReentrantLock", "25691", "29879", "—", "20122", "9698"],
            ["StampedLock", "27378", "62723", "59789", "34063", "12688"],
            ["AtomicInteger CAS", "27930", "68639", "63045", "40142", "11698"],
            ["LongAdder（安全版）", "25348", "32941", "—", "21876", "10338"],
        ],
        [4.4, 2.2, 2.2, 2.4, 2.4, 2.2],
        "表 3-5  五种库存扣减实现的成交吞吐（单/秒）",
    )
    figure(doc, "fig3-库存扣减策略对比.png", 15.0, "图 3-2  库存扣减策略对比")
    para(doc, "数据里有四个与直觉相反的结论，每一个都值得单独说明：")
    para(doc, "第一，LongAdder 在条件扣减场景下是结构性劣势，不是「稍微慢一点」。"
              "教科书上的 LongAdder 比 AtomicLong 快，前提是「只做无条件的加法」。"
              "而库存扣减必须「先判断有没有货，再决定加不加」，"
              "这个判断必须和加法在同一个原子操作里完成。LongAdder 做不到（它没有 CAS），"
              "所以只能在外面套一把锁——一旦套锁，它的分段优势就被锁抵消了，"
              "反而比直接用 CAS 多了一层开销。这个结论是本项目最有价值的发现之一："
              "「更快的原子类」不等于「能解决更强的问题」。")
    para(doc, "第二，StampedLock 输给了 CAS。按理论，乐观读在读多写少时应该占优，"
              "但实测在 v=16 时 StampedLock 是 62723，CAS 是 68639，"
              "差了约 9%。原因是乐观读的降级成本：tryOptimisticRead 成功后还要 validate，"
              "validate 失败要重新 getReadLock，这条路比 CAS 的一次 compareAndSet 长。"
              "在秒杀这种「几乎每次都要写」的场景里，乐观读的假设根本不成立，"
              "大部分调用都走了降级路径，等于白读一次。")
    para(doc, "第三，synchronized 在低并发下并不慢。v=1 时它和 CAS 只差 12%，"
              "因为 JVM 的偏向锁让单线程进入同步块几乎没有代价。"
              "这个结论纠正了「synchronized 一定慢」的刻板印象——"
              "它慢是在高争用下（v=256 时比 CAS 慢 62%），而不是在任何时候都慢。")
    para(doc, "第四，也是最重要的一条：AdderStock 的 unsafe 版本是错的，"
              "但 E2 的 26 组配置里 oversold 全都是 0。如果就此收工，"
              "会得出「这个写法其实没问题」的错误结论。下一节专门讲怎么把它抓出来。")

    para(doc, "（3）超卖探针与复现率：单次压测为什么抓不到 bug")
    para(doc, "unsafe 版本在 E2 的 20 万请求压测里 oversold 恒为 0。"
              "于是先写了一个探针程序，去掉限流、去重、建订单、入队、落库，"
              "只保留一个紧循环调 tryDeduct()，把线程密度压到最大：")
    table(
        doc,
        ["库存实现", "1", "8", "32", "128", "256", "512", "1024"],
        [
            ["Adder 非安全", "0", "0", "0", "0", "2", "0", "0"],
            ["Adder 安全", "0", "0", "0", "0", "0", "0", "0"],
            ["CAS", "0", "0", "0", "0", "0", "0", "0"],
        ],
        [3.5, 1.5, 1.5, 1.5, 1.5, 1.5, 1.5, 1.5],
        "表 3-6  超卖探针结果（数字为该线程数下复现的超卖件数，每组跑 5 次取最多的一次）",
    )
    figure(doc, "fig4-超卖探针.png", 14.6, "图 3-3  超卖探针：只在特定线程数下复现")
    para(doc, "只有 256 线程时复现了 2 件超卖，其余线程数都是 0，线程数翻到 512 和 1024 "
              "反而又不出现了。这个现象的原因是两个窗口的宽度不同："
              "sold.sum() 与 sold.increment() 之间的竞态窗口只有十几纳秒，"
              "而线程调度的切换间隔在微秒级。线程密度不够时，两个线程落进同一个"
              "十几纳秒窗口的概率极低；线程数过多时，操作系统的上下文切换频率"
              "超过了窗口宽度，反而更难撞上。所以这个 bug 是概率性的，"
              "只在特定条件下暴露。")
    para(doc, "端到端为什么难得手，原因也就清楚了：真实请求路径一条要走几微秒"
              "（限流、去重、建单、入队），256 个线程同时落进十几纳秒窗口的期望值"
              "不到 0.05。这就是为什么「压测通过」不能证明「没有并发 bug」——"
              "压测只能证明「在测过的强度下没暴露」。")

    para(doc, "（4）修正：端到端其实能复现，只是复现率低")
    para(doc, "上面这段结论在报告初稿里写成了「端到端测不出来」。"
              "后来做现场演示脚本时，同一组配置偶然跑出了 success=1002、"
              "对账 remaining=-2 的结果，这个说法就站不住了。"
              "于是补了一个专门的复现率实验：同一套配置（库存 1000、"
              "256 并发、共 2 万请求、32 个消费者）重复跑 40 次，"
              "unsafe 版和 CAS 版各跑 40 次作对照：")
    table(
        doc,
        ["库存实现", "重复次数", "超卖次数", "复现率", "单次最多超卖"],
        [
            ["Adder 非安全", "40", "2", "5.0%", "1 件"],
            ["CAS", "40", "0", "0%", "0 件"],
        ],
        [3.6, 2.6, 2.6, 2.4, 3.35],
        "表 3-7  端到端超卖复现率（同一配置重复运行，判据为成交数超过初始库存）",
    )
    para(doc, "两次超卖分别出现在第 1 次和第 5 次，成交 1001 件，对账 remaining 变成 −1。"
              "5% 的复现率解释了两件事：一是 E2 里 26 组配置全是 0 完全正常，"
              "单次运行的漏检概率高达 95%；二是「跑一遍没出错」这种验证方式的"
              "信息量极低——它几乎总会给出「通过」的答案。"
              "同时这也说明探针的价值：探针把复现率从 5% 提到了接近必然，"
              "而不是「只有探针才能复现」。两种强度下的数据放在一起，"
              "才能说清楚这个 bug 的真实形态。完整数据在 "
              "docs/experiments/results-oversell-e2e.csv。")

    para(doc, "（5）线程池参数（E3）")
    para(doc, "工作线程数与队列容量两个维度的组合，共 24 组。"
              "worker 数是主导因素，从 4 到 48 使 order_tps 提升了 14 倍：")
    table(
        doc,
        ["worker \\ 容量", "256", "1024", "4096", "16384"],
        [
            ["4", "42718", "52772", "47798", "75811"],
            ["8", "73451", "80960", "110862", "123353"],
            ["16", "127218", "192488", "171205", "217205"],
            ["24", "221764", "298808", "214520", "252795"],
            ["32", "291633", "368132", "434639", "451239"],
            ["48", "400424", "438134", "600264", "568892"],
        ],
        [4.0, 2.9, 2.9, 2.9, 2.9],
        "表 3-8  线程池配置对成交吞吐的影响（单/秒）",
    )
    figure(doc, "fig5-线程池热力图.png", 15.0, "图 3-4  线程池参数热力图")
    para(doc, "表中 24/4096 这一格（214520）比 24/1024（298808）低了 28%，"
              "看起来矛盾，但这是单次测量，本项目的重复运行观测到的波动范围就是"
              "±30%，这一格落在噪声内。所以看这张表只能看趋势，不能解读单个格子——"
              "这也是第 3.1.5 节把「缺少误差棒」列为主要不足的原因。"
              "趋势本身很清楚：worker 越多，队列越不容易被填满（failed_rejected "
              "从 4/256 的 197.9 万降到 48/16384 的 162.9 万），"
              "成交吞吐随之上升。")

    para(doc, "（6）限流与去重（E4、E5）")
    para(doc, "限流器的实测拦截量符合设计预期：令牌桶在目标 1 万 QPS 时拦掉 19.88 万"
              "（99.4%），滑动窗口在目标 10 万 QPS 时精确拦掉 10 万——"
              "后者正好等于窗口容量，说明实现没有误差。")
    table(
        doc,
        ["去重方式", "0% 重复", "30% 重复", "90% 重复", "误拒新请求"],
        [
            ["不去重", "816 万 tps，重复单 0", "重复单 300（不一致）",
             "重复单 899（不一致）", "—"],
            ["ConcurrentHashMap", "261 万 tps，重复单 0", "重复单 0", "重复单 0", "0"],
            ["布隆过滤器", "547 万 tps，重复单 0", "重复单 0", "重复单 0", "4160"],
        ],
        [4.4, 4.4, 3.4, 3.4, 2.8],
        "表 3-9  去重策略的性能与正确性",
    )
    figure(doc, "fig7-去重策略对比.png", 14.4, "图 3-5  去重策略对比")
    para(doc, "这张表同时体现了性能与正确性的权衡。不做去重时 tps 最高（816 万），"
              "但在 30% 和 90% 重复的配置下分别产生了 300 和 899 张重复订单，"
              "一致性判据判定为 false——这是正确性判据真正起了作用的证据。"
              "精确去重（ConcurrentHashMap）付出 3.1 倍的性能代价换来了零重复；"
              "布隆过滤器处在中间，速度快一倍但会误拒 4160 个新请求。"
              "最终默认配置选精确去重：秒杀场景里「误拒一个真实用户」比「慢 3 倍」"
              "严重得多。")
    para(doc, "这里需要诚实交代一处未完成的工作：实验矩阵原计划包含漏桶限流器"
              "（R3）和自适应背压（R5）两种策略，实际只实现了令牌桶与滑动窗口。"
              "原因是漏桶与令牌桶在「拦截总量」上的差别需要长尾流量分布才明显，"
              "而本项目的压测是恒定速率，两种实现的表现会几乎一样，做了也得不出"
              "有意义的对比；自适应背压则需要先定义「目标延迟」，"
              "这个定义本身引入主观性，会削弱对比的客观性。"
              "这两项作为未完成部分记录在此，不在结论里冒充完成。")

    para(doc, "（7）极端流量（E7）")
    para(doc, "最后一组实验把请求量从 20 万放大到 2000 万（100 倍），"
              "库存固定 1000 件。三个指标走出了完全不同的曲线：")
    table(
        doc,
        ["请求量", "总吞吐 tps", "成交吞吐 order_tps", "售罄耗时", "卖光后空转"],
        [
            ["20 万（1×）", "435 万", "21778", "23.5 ms", "21.5 ms"],
            ["100 万（5×）", "1136 万", "11260", "27.4 ms", "60.6 ms"],
            ["400 万（20×）", "1361 万", "3394", "37.7 ms", "256.3 ms"],
            ["2000 万（100×）", "1633 万", "817", "45.7 ms", "1178.3 ms"],
        ],
        [4.0, 3.0, 3.8, 2.8, 3.0],
        "表 3-10  极端流量下的三个指标",
    )
    figure(doc, "fig8-极端流量.png", 15.4, "图 3-6  极端流量下的系统行为")
    para(doc, "总吞吐涨了 3.75 倍，看起来是正面结果。但成交吞吐从 21778 掉到 817，"
              "跌了 26 倍。售罄耗时基本稳定（23.5 到 45.7 ms），"
              "而「卖光之后还在空转」的时间从 21.5 ms 涨到 1178.3 ms，涨了 55 倍。")
    para(doc, "三个数字合起来指向同一个结论：多出来的 99 倍请求全是无效流量。"
              "库存早在 45 毫秒时就没了，之后 1.18 秒里系统一直在做"
              "「读库存→发现是 0→返回已售罄」这件事。这条路径虽然很快（P99 只有 "
              "0.001 ms），但它占用了原本可以服务真实订单的 CPU 时间，"
              "把有效成交从 2.2 万/秒挤到了 817/秒。")
    para(doc, "所以真正的优化方向不是「换一个更快的队列」——"
              "队列在 45 毫秒之后就再也不干活了。要优化的是「更早地把无效流量挡在门外」，"
              "也就是限流和售罄标记前置。这个结论与实验设计的初衷（比较队列）"
              "并不一致，但它是数据支持的结论，报告里如实记录，"
              "而不是为了迎合题目硬说队列是关键。")

    h(doc, "3.1.4  功能测试", 3)
    para(doc, "功能测试针对 Web 面板与 8 个 HTTP 接口，用手工操作加浏览器观察的方式完成。"
              "没有引入自动化 UI 测试框架，因为面板的交互只有表单提交和按钮点击，"
              "自动化的成本高于收益。")
    table(
        doc,
        ["接口", "功能", "验证要点", "结果"],
        [
            ["GET /api/health", "健康检查", "返回运行时长与版本", "通过"],
            ["GET /api/config", "读取当前配置", "9 个字段与表单一致", "通过"],
            ["POST /api/config/apply", "应用配置", "切换队列/库存策略后新引擎生效，"
                                       "旧引擎正确关闭", "通过"],
            ["GET /api/metrics", "读取指标", "6 张卡的数值随压测变化，无残留旧值", "通过"],
            ["POST /api/load/start", "启动负载", "并发数与总请求数与设置一致", "通过"],
            ["POST /api/load/stop", "停止负载", "线程正确退出，不遗留僵尸线程", "通过"],
            ["GET /api/orders", "订单列表", "按时间倒序，状态徽章颜色正确", "通过"],
            ["GET /api/experiments", "实验记录", "返回历史 CSV 摘要", "通过"],
        ],
        [4.4, 3.4, 7.2, 1.8],
        "表 3-11  HTTP 接口功能测试",
        left_cols=(2,),
    )
    para(doc, "面板层面重点验证了两个场景。第一个是配置切换：把库存策略从 CAS 切到 "
              "AdderUnsafe、同时把「复用 requestId」打开，"
              "观察「超卖/重复」卡片是否变红。实测切换后压测会稳定出现重复订单，"
              "卡片转为红色告警，说明监控链路本身是通的。")
    para(doc, "第二个是长时运行：连续压测 30 分钟，观察前端内存与图表是否退化。"
              "趋势图固定保留 60 个采样点，实测 30 分钟后页面内存稳定在 40 MB 左右，"
              "没有持续增长。这一项验证的是那张「只保留最近 60 点」的设计确实起了作用。")
    para(doc, "功能测试发现并修好了两个问题。一是压测结束后「实时吞吐」显示为 0——"
              "因为原本用的是「启动至今平均值」，被压测后的空闲时间拉低了。"
              "改成瞬时吞吐（上一拍到这一拍的增量）后正常。"
              "二是订单列表里 CLOSED 状态的徽章颜色与 CREATED 相同，"
              "肉眼分不出来，改了 CSS 变量。")

    h(doc, "3.1.5  测试的整体不足", 3)
    para(doc, "如实列出五条不足，这些是评审时可能被问到、也确实是本项目的短板：")
    bullets(doc, [
        "所有数据都是单次或中位数，没有画误差棒。重复运行的波动范围达 ±30%，"
        "所以表 3-8 这类多维表格里单个格子的差异不可信，只能看趋势。",
        "E7 的 100 倍流量档只跑了很少的轮次。2000 万请求单轮就要 1.2 秒，"
        "跑 5 轮接近 10 秒，但加上 GC 与预热，实际只保留了 3 轮的结果，样本偏少。",
        "H2 存储是单连接加 synchronized，所以凡是接了真实存储的实验"
        "（E7）其吞吐数字都受这个串行化限制，不能外推到使用连接池的数据库。",
        "限流器只实现了两种，漏桶与自适应背压未做（理由见 3.1.3 节第 5 小节）。",
        "超卖探针每组只跑 5 次，取超卖最多的那次。虽然复现出了 bug，"
        "但这个样本量估不出超卖率的置信区间；后来补做的端到端复现率实验"
        "用了 40 次重复，也只是一次粗估（2/40）。",
    ])


def chapter3_2(doc):
    h(doc, "3.2  出错原因的分析", 2)
    para(doc, "本项目在开发过程中出现的问题可以归为四类：并发正确性错误、"
              "测量工具错误、实验流程错误、以及工程配置错误。"
              "按「不修就会得出错误结论」的严重程度排序，测量工具错误其实排第一——"
              "并发错误至少会导致断言失败，而测量错误会安静地给出看似合理的假数据。")

    para(doc, "（1）测量工具错误")
    para(doc, "① 延迟直方图不是线程安全的。LatencyHistogram 最初用普通 long 数组，"
              "record() 里直接 counts[idx]++、total++、sumNanos +=。"
              "200 多个线程并发调用时，自增会丢失更新，导致样本数偏少、分位数失真。"
              "面板上出现过 p50 = 0.007 ms 这种不可能的值（比一次函数调用还快）。"
              "原因是丢失更新让计数偏小，而分位数的计算依赖累计计数，"
              "样本分布被扭曲成了偏向小值。"
              "修复方式是改成 LongAdder[]（每个桶一个 LongAdder），"
              "maxNanos 用 AtomicLong 的 accumulateAndGet 维护。")
    para(doc, "② 分桶过粗导致分位数退化。修好线程安全之后，E7 四个流量档的 p50 "
              "全部恰好等于 12.2880 ms，一模一样。一开始以为是「延迟真的没变」，"
              "实际上是分桶设计有问题：原始设计每倍频只有 1 个桶，"
              "8.19 ms 到 16.38 ms 落在同一个桶里，桶内线性插值的结果就是这个桶的中点，"
              "所以任何落在这个区间的实际延迟都会被报成 12.2880。"
              "改成每倍频 3 个桶（73 档）后，12 ms 附近的分辨率降到约 1.5 ms，"
              "四个档位的 p50 才开始有区分。")
    para(doc, "③ 延迟统计漏掉了绝大多数请求。这个问题最隐蔽。原本只在成功路径上"
              "记 e2e 延迟，理由是「只有成交的订单才有完整链路」。"
              "但在库存 1000 件、请求 20 万条的配置下，成交单只有最开始那 1000 个，"
              "后面 19.9 万条走「已售罄」快速失败，根本没有进入统计。"
              "于是出现了一个荒谬的结果：100 倍流量下 p50 从 12 ms 降到 0.007 ms，"
              "看起来像「优化生效了」。真实原因是分位数早就不在统计主要流量了。"
              "修复方式是在 seckill() 外层加 try/finally，"
              "把「所有请求的响应时间」记到独立的 requestLatency 直方图里，"
              "e2e 仍只记成交单。改完之后 100 倍流量的 max 从 10.81 ms 涨到 489.51 ms，"
              "这才是合理的——流量涨 100 倍，尾部延迟总得变差。")
    para(doc, "④ 深度采样本身成了被测对象。这是本项目最有意思的一个错误，"
              "详细分析见 3.1.3 节第 1 小节。总结成一句："
              "为了「可观测」而加的一行 queue.size()，"
              "让 LinkedTransferQueue 的引擎内吞吐损失了 2 到 7 倍，"
              "并导致两次实验的队列排名完全反转。"
              "修复方式是加一个 setSampleDepth(boolean) 开关，"
              "把 E1 跑两遍做 A/B 对比。这个问题没法「修掉」——"
              "面板需要队列深度——只能把影响量化出来并在报告里说明。")

    para(doc, "（2）实验流程错误")
    para(doc, "① 工厂复用了有状态对象，导致 26 组实验的成功数全为 0。"
              "runMatrix 内部要调 8 次工厂（3 轮预热 + 5 轮实测），"
              "而 E2 的实验代码把 Stock 实例建在循环之外。"
              "第一次调用时库存被扣光，第二次调用时同一个实例的库存已经是 0，"
              "于是所有后续轮次的 success 都是 0。同样的问题也出现在"
              "E4 的限流器（令牌桶被耗尽，全部请求被拒）和"
              "E5 的去重器（requestId 已在表里，全部被判重复）。"
              "这个 bug 的特征是「不会报错」，只是数字全是 0，很容易被当成"
              "「程序还没跑起来」而忽略。修复方式是把所有有状态对象的构造"
              "移到工厂 lambda 内部，保证每次调用都是全新实例。")
    para(doc, "② 逐字段取中位数导致计数自相矛盾。E4 出现过 "
              "success 1000 + 限流 198901 + 售罄 344 = 200245，"
              "比总请求数 200000 还多。原因是合并 5 轮结果时，"
              "每个字段各自取中位数，三个数来自不同轮次，自然对不上。"
              "修复方式是改成「整轮取中位数」：按 tps 排序取中间那一整轮的所有字段。"
              "只有 oversold 和 duplicate_orders 例外，它们取所有轮的最大值，"
              "语义是「只要有一轮错就算错」。")
    para(doc, "③ 合并字段时漏抄了一列。加了 order_p99_ms 这一列之后，"
              "runMatrix 的合并逻辑是逐字段手抄的，漏了 orderP99 这一行，"
              "导致 87 行数据的这一列全是默认值 0。"
              "排查时先怀疑直方图算错了，还专门写了个临时程序直接喂样本验证，"
              "确认 percentileMillis 数学正确之后才回去看合并逻辑。"
              "这个 bug 的教训是：手写字段拷贝的容错性很差，"
              "更好的做法是在 Row 上写 copyFrom() 方法，而不是在调用处逐列赋值。")
    para(doc, "④ CSV 重复写表头。CsvResult 的构造参数 append=false 被当成了"
              "「允许写表头」，而同一个文件被多个实例打开（每个实例负责一组实验），"
              "结果文件里出现了 3 行表头。修复方式是加一个 firstWrite 标记，"
              "同时检查文件是否已存在且非空。")

    para(doc, "（3）并发正确性错误")
    para(doc, "① 自写 MPSC 环形队列的容量必须是非 2 的幂。原本用 % 取模，"
              "对任意容量都能工作；改成位运算 & mask 提升性能后，"
              "容量不是 2 的幂时会算错下标。一开始的实现是静默向上取整到 2 的幂，"
              "但这会让实验配置（比如用户填 8191）与实际容量不符，"
              "数据就不可信了。改成构造器直接抛 IllegalArgumentException 拒绝。")
    para(doc, "② 环形队列的 head 不是原子变量，多生产者会丢数据。"
              "这个问题不是「写错」而是「设计限制」：head 由生产者独占写，"
              "不做 CAS 是这个设计的前提（省掉一次原子操作）。"
              "所以它天然只能支持单生产者。发现这个问题之后没有去修改它"
              "（改成多生产者就失去了 MPSC 的意义），而是把这个限制写进了实验设计——"
              "队列微基准的第二组实验只在 ABQ/LBQ/LTQ 上跑多生产者，"
              "MpscRing 只跑单生产者。这个限制本身成了报告的结论之一。")

    para(doc, "（4）工程配置错误")
    para(doc, "① Maven shade 插件的 mainClass 指向了没有 main 方法的类。"
              "打包后的 jar 启动时报「在类 WebServer 中找不到 main 方法」，"
              "因为 WebServer 只有一个接受参数的构造器，没有 main。"
              "改成 server.Main。")
    para(doc, "② 用 PowerShell 的 Set-Content 修改 Java 源码会写入 BOM。"
              "带 BOM 的文件编译时报「需要 class、interface、enum 或 record」，"
              "而且报连续十几行错误，看起来像语法全崩了，"
              "实际原因只是 package 关键字前面多了三个字节。"
              "这个坑导致有一轮实验跑在不可信的 class 文件上，数据作废重跑。"
              "教训是修改源码一律用文本编辑工具，不用 shell 的字符串替换。")
    para(doc, "③ 实验数据统计方式的语义错误。tps 在库存远小于请求量时没有业务意义，"
              "因为绝大多数请求是快速失败。按原始公式算出的 tps 高达 313 万，"
              "看起来性能极好，实际上只卖了 1000 件货。"
              "修复方式是拆成三个指标：tps（总请求吞吐）、order_tps（有效成交吞吐）、"
              "soldout_ms（售罄耗时）。这个问题严格说不是 bug，是「指标的语义没想清楚」，"
              "但它比任何代码 bug 都更容易误导人。")
    para(doc, "④ 订单号序列从固定值起算，换一次配置就丢一批订单。"
              "引擎里原本是 orderSeq = new AtomicLong(1_000_000L)，"
              "即不管库里有什么，都从 100 万开始发号。实验阶段没人发现，"
              "因为每组实验都新建内存存储，从空库开始。"
              "但演示用的面板不是这样：它把订单存进 H2 文件库，"
              "而「切换配置」的实现是重建引擎、重开同一个库文件。"
              "于是第二次切配置后新引擎又从 100 万起发号，"
              "与库里上一轮留下的订单撞主键。H2OrderStore.save 捕获到 SQLState "
              "以 23 开头的约束冲突，翻译成「订单号重复」抛出；"
              "引擎按既有逻辑判定落库失败，记死信并回补库存。"
              "实测连续三轮各 200 单，每轮都是 success 200、死信 200、"
              "库里一张新订单都没有——而面板上的对账却显示一致。"
              "修复方式是给 OrderStore 加 maxOrderId()，"
              "引擎构造时取 max(1000000, 库里最大号 + 1) 作为起点。"
              "这里不能直接抛异常：实验用的空存储和故障注入存储未必支持这个查询，"
              "启动阶段因为一个统计查询崩掉不划算，所以取不到就退回 0。")
    para(doc, "⑤ 定时任务持有的是「引擎」这个可变量，不是某一颗库存。"
              "面板每 5 秒扫一次超时订单，把过期未支付的订单关闭并回补库存。"
              "这个扫描器读的是 ApiHandler 的 engine 字段，"
              "而切换配置会把整个引擎换掉。"
              "于是出现了一种很难想到的错配：上一轮的订单被这一轮的扫描器发现过期，"
              "却被回补到这一轮的库存对象上。实测把库存从 1000 改成 100 后"
              "跑完一轮，余量显示 100 而不是 0；再等两个扫描周期，"
              "库存凭空涨回满值。"
              "严格说这不是扫描器写错了——它补的是自己的库存，逻辑自洽；"
              "错在「这批订单当初扣的不是这颗库存」这个跨代关系没人管。"
              "修复方式是在重建引擎前，对旧存储调用 closeAllCreated()，"
              "把旧轮未完成的订单一次性结清，让新一轮的扫描器根本看不到它们。"
              "顺带补上了旧存储的 close()——原先引擎的 close() 只停消费者线程，"
              "存储连接每切一次配置就漏一个。")
    para(doc, "⑥ reset() 没有把吞吐采样的基线一起清零，切换到负吞吐。"
              "瞬时吞吐的实现是「本次采样减上次采样」，两个基线字段"
              "lastSampleNanos 与 lastSampleTotal 只在对象构造时初始化一次。"
              "面板每次切换配置都会调 metrics.reset() 把计数器归零，"
              "但基线还停在上一轮的累计值上，于是第一拍的增量变成"
              "「0 减去上一轮的几万」，除法之后就是负数。"
              "实测切换配置后第一组负载的吞吐显示为 -166700 单/秒。"
              "这个数字不会让任何断言失败，只有人盯着面板才会发现不对，"
              "属于典型的「不报错但明显荒谬」。修起来只有两行："
              "reset() 里把 lastSampleNanos 设为新的 startNanos、"
              "lastSampleTotal 置 0。")
    para(doc, "⑦ 切换配置时不排空队列，已成交的订单被直接丢掉。"
              "压测线程发完最后一个请求就退出，此时任务还在队列里等消费者处理。"
              "如果在「压测结束」这个信号出现的瞬间就去切换配置，"
              "rebuild() 会直接关掉消费者线程，队列里剩下的任务永远不会落库。"
              "这些任务已经扣过库存、也已经被计入 success，"
              "所以面板上出现「成交 1000、已占 136」这种对不上的缺口。"
              "修复是在 rebuild() 里先调 awaitDrain(3000) 等队列排空再 close()。"
              "演示脚本这一侧也补了同样的等待：不是等 loading 变 false 就取数，"
              "而是等 queueDepth 连续两拍为 0 才认为这一轮真的结束。")

    para(doc, "把上述问题归类统计，可以得到一个有意思的分布：")
    table(
        doc,
        ["类别", "数量", "典型特征", "发现难度"],
        [
            ["测量工具错误", "4", "不报错，给出看似合理的假数据", "高——需要交叉验证才发现"],
            ["实验流程错误", "4", "计数自相矛盾或整列为默认值", "中——需要断言约束"],
            ["并发正确性错误", "2", "偶发，与线程密度相关", "高——需要专门的探针程序"],
            ["工程配置错误", "7", "直接报错或数据作废", "低——报错信息通常明确"],
        ],
        # 字号压到 9.5：10pt 下「不报错，给出看似合理的假数据」需要 5.3cm 才不折行，
        # 四列加起来就超过版心 14.55cm 了。
        [3.2, 1.2, 5.3, 4.85],
        "表 3-12  错误分类与发现难度",
        left_cols=(2, 3),
        fs=9.5,
        head_fs=9.5,
    )
    para(doc, "这张表能解释为什么实验阶段的返工占了总工时的一大块："
              "17 个问题里有 8 个（测量工具 4 个、实验流程 4 个）属于「不报错」的类型，"
              "只能靠在报告里写死约束条件（比如计数和必须等于总请求数、"
              "对账恒等式必须成立）才能暴露。这也是本项目坚持"
              "「每轮实验都断言一致性」这个做法的根本原因——"
              "不是形式主义，而是这些错误只能这么抓。"
              "值得一提的是，表格里「工程配置错误」有四条是最后做演示联调时才发现的："
              "它们不影响任何一组实验数据，却会让人在投影仪前面当场看见库存数字不对，"
              "或者吞吐是负的。实验环境和演示环境只差一个「切换配置」的动作，"
              "问题就出在那里。")


def chapter4(doc):
    h(doc, "4  经验与教训", 1)
    para(doc, "这个项目做下来，最直接的体会是：写一个「能跑的秒杀系统」和"
              "写一个「能说明问题的秒杀系统」，工作量差三倍，难点完全不在同一处。"
              "前者是功能实现问题，后者是测量方法问题。以下是我们认为最有价值的六条。")
    para(doc, "第一，测量工具本身必须先被验证。本项目 17 个问题里有 8 个属于"
              "「不报错但给出错误数字」的类型。延迟直方图不线程安全时，"
              "它输出的 p50 依旧是一个合法的小数；队列深度采样拖慢了 LTQ 时，"
              "它输出的吞吐依旧是一个合理的量级。这类错误的可怕之处在于它们"
              "符合直觉，只有交叉验证（同一指标用两种方式算、同一配置跑两遍）"
              "或者物理意义检查（p50 比一次函数调用还快，这不合理）才能发现。"
              "以后再做任何性能测量，第一件事应该是「先测工具，再测对象」。")
    para(doc, "第二，观测会改变被观测对象，这不是一句哲学话，是可测量的。"
              "为了让面板显示队列深度，我们加了一行 queue.size()；"
              "这一行让 LinkedTransferQueue 的引擎内吞吐损失了 2 到 7 倍，"
              "并让两次实验的队列排名完全反转。"
              "工程上的处理办法不是「那就别测了」，而是把开销量化出来、"
              "给出开关、在报告里说明「这个数字是在有采样的前提下得到的」。"
              "这一点在没有监控需求的场景里根本想不到。")
    para(doc, "第三，教科书的结论有前提，脱离前提用会出结构性问题。"
              "LongAdder 比 AtomicLong 快，前提是「只做无条件的加法」。"
              "库存扣减需要「判断后扣减」，LongAdder 没有 CAS 就做不到，"
              "只能套锁，一套锁它的优势就没了——这不是「慢一点」，"
              "而是「整个方案不成立」。类似地，StampedLock 的乐观读在"
              "「几乎每次都要写」的秒杀场景里，大部分调用都走降级路径，"
              "反而比 CAS 慢。所以学并发不能只记「哪个快」，还得记「在什么条件下快」。")
    para(doc, "第四，压测通过不等于没有 bug。unsafe 的 LongAdder 用法在 20 万请求的"
              "端到端压测里 oversold 恒为 0，但它确实是错的。"
              "专门写的探针程序（去掉所有中间环节，只留紧循环调 tryDeduct）"
              "在 256 线程下复现出 2 件超卖，而且线程数加到 512 反而又复现不了。"
              "后来补做的复现率实验（3.1.3 节表 3-7）说明，端到端其实也不是"
              "完全测不出来，只是 40 次里只有 2 次，复现率 5%。"
              "这说明「没测出来」和「没有」是两件事，而且单次跑通的样例"
              "几乎必然给出「通过」这个答案。"
              "以后写并发代码，应该主动设计能暴露 bug 的最坏条件，"
              "而不是依赖「跑一遍没出错」来获得信心。")
    para(doc, "第五，实验数据的可信度取决于约束条件写得多死。"
              "本项目坚持每轮实验都断言对账恒等式和 oversold==0，"
              "并且要求「计数和必须精确等于总请求数」。"
              "后面这条约束抓出了逐字段取中位数的问题（200245 > 200000 这种"
              "一眼就能发现的自相矛盾），前面那条抓出了漏抄字段的问题。"
              "如果没有这些断言，那些数据会安静地进到报告里，"
              "而且完全看不出问题。")
    para(doc, "第六，关于「优化」这个词。题目叫「订单处理队列优化」，"
              "我们的实验设计初衷也是比较队列快慢。但 E7 的结果显示："
              "库存 1000 件时，队列在 45 毫秒之后就不干活了，"
              "之后 1.18 秒系统一直在处理注定失败的请求。"
              "真正的瓶颈不在队列，而在于无效流量没有被尽早挡住。"
              "这个结论和预设不一致，但我们选择如实写进报告。"
              "因为如果为了让数据符合预期而去调整实验，那整个实验就失去意义了。")
    para(doc, "对后续工作的建议有三条。一是补上误差棒——本项目的波动范围达 ±30%，"
              "但只报了中位数，导致多维表格里的单格差异无法解读；"
              "每组跑 10 次以上并记录标准差，成本不高但价值很大。"
              "二是把存储层换成连接池化的真实数据库，现在 H2 单连接加 synchronized "
              "把端到端吞吐锁死在同一个监视器上，E7 的结论严格说只适用于这个存储实现。"
              "三是把限流与售罄标记前置到网关层，这是 E7 数据直接指向的优化方向，"
              "也是真实电商系统的通行做法。")
    para(doc, "最后一点感触是关于团队协作的。两个人的项目里，"
              "最容易出问题的地方不是分工，而是「谁负责验证谁的结果」。"
              "本项目后期形成了这样一个习惯：写实验代码的人不负责画图，"
              "画图的人要去核对 CSV 里的原始数字。"
              "这个交叉检查抓出了至少两个问题（漏抄字段、重复表头），"
              "都是写代码的人自己看不出来的。"
              "小团队里引入一点「外部视角」的成本很低，收益却很高。")


def appendix(doc):
    doc.add_page_break()
    h(doc, "附录 A  源码结构", 1, before=0)
    para(doc, "完整源码托管于 https://github.com/Chesed2115/seckill-order-queue 。"
              "目录结构如下，括号内为行数：")
    code(doc, """
seckill-order-queue/
├── pom.xml                          Maven 构建（H2 + JUnit5，shade 打可执行 jar）
├── src/main/java/com/chesed/seckill/
│   ├── order/SeckillEngine.java     核心链路（353）
│   ├── stock/                       5 种库存扣减 + 1 个反例（386）
│   ├── queue/MpscRingQueue.java     自写无锁环形队列（115）
│   ├── dedup/                       精确去重 + 布隆过滤器（103）
│   ├── ratelimit/                   令牌桶 + 滑动窗口（157）
│   ├── metrics/                     计数器 + 延迟直方图（294）
│   ├── persistence/                 内存 / H2 存储（449）
│   ├── server/                      HTTP 服务与路由（865）
│   ├── bench/                       实验框架（1378）
│   └── domain/                      订单、请求、结果（57）
├── src/main/resources/web/          监控面板（原生 HTML/CSS/JS + Chart.js）
├── src/test/java/                   单元测试（215）
├── docs/
│   ├── 01-实验矩阵设计.md           实验方案与被试因素
│   ├── 02-系统设计.md               设计决策与理由
│   ├── 03-实验分析.md               实验结果的完整分析
│   ├── experiments/                 三份原始 CSV
│   └── figures/                     13 张图
└── tools/
    ├── make_figures.py              从 CSV 生成实验图表
    └── make_diagrams.py             生成结构图、流程图、状态机图
""")
    para(doc, "运行方式：执行 mvn -q -DskipTests package 打包，"
              "然后 java -jar target/seckill.jar 8099 启动，"
              "浏览器访问 http://localhost:8099 打开监控面板。"
              "复现实验用 java -Xms2g -Xmx2g -XX:+UseG1GC "
              "-cp target/classes com.chesed.seckill.bench.ExperimentRunner all docs/experiments ，"
              "全量 99 个配置约需 5 分钟。")

    h(doc, "附录 B  实验数据字段说明", 1, before=18)
    para(doc, "CSV 结果文件的字段说明，便于复现时对照：")
    table(
        doc,
        ["字段", "含义"],
        [
            ["run_id", "运行唯一标识（时间戳派生）"],
            ["experiment", "实验组名，如 E1-queue、E7-extreme"],
            ["config_name", "组内配置名，如 ABQ-w16-无采样"],
            ["queue_type / lock_type", "被试的队列类型 / 库存扣减策略"],
            ["workers / vusers", "消费线程数 / 压测并发数"],
            ["queue_capacity", "任务队列容量"],
            ["rate_limit / dedup_type", "限流配置 / 去重方式"],
            ["inventory", "初始库存"],
            ["total_requests", "总请求数"],
            ["success", "成交订单数"],
            ["failed_soldout / failed_rejected / failed_dup / failed_ratelimit",
             "四类失败计数，其和加 success 应精确等于 total_requests"],
            ["tps", "总请求吞吐（含被拒）"],
            ["order_tps", "有效成交吞吐"],
            ["soldout_ms", "首次出现售罄的时刻"],
            ["p50/p95/p99/p999/max/mean_ms", "全部请求的延迟分位（毫秒）"],
            ["order_p99_ms", "成交单端到端的 P99"],
            ["oversold / duplicate_orders", "超卖数与重复订单数，必须均为 0"],
            ["consistency_ok", "一致性判据总开关"],
            ["duration_ms", "整轮耗时"],
        ],
        [5.2, 9.8],
        "表 B-1  实验结果 CSV 字段说明",
        left_cols=(1,),
    )


def main():
    doc = Document()
    setup(doc)
    toc(doc)
    chapter1(doc)
    chapter2_1(doc)
    chapter2_2(doc)
    chapter2_3(doc)
    chapter2_4(doc)
    doc.add_page_break()
    chapter3_1(doc)
    chapter3_2(doc)
    doc.add_page_break()
    chapter4(doc)
    appendix(doc)

    OUT.parent.mkdir(parents=True, exist_ok=True)
    doc.save(OUT)
    print(f"已生成 {OUT}")


if __name__ == "__main__":
    main()
