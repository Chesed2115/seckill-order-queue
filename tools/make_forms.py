"""
生成课程要求的封面、分工表与两张成绩考核表。

按课程规定的装订顺序，各页必须单面/双面交替，所以拆成四个独立文件，
由 tools/merge_report.py 用 Word 按顺序合并：

    01-封面.docx            单面
    课程报告要求.docx        双面（课程原始文件，不重排）
    02-项目成员及分工.docx   单面
    03-小组评分表.docx       单面
    04-个人评分表.docx       单面，每人一份
    正文.docx               双面

姓名、学号等留成 [[甲]] / [[学号]] 这种占位符，最后统一替换。
"""

from pathlib import Path

from docx import Document
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt

ROOT = Path(__file__).resolve().parent.parent
OUTDIR = ROOT / "reports" / "_parts"

SONG = "宋体"
HEI = "黑体"
TNR = "Times New Roman"

TITLE = "电商「秒杀」系统的订单处理队列优化"

def _load_members():
    """从 tools/members.json 读成员信息，缺项一律回落到 [[占位符]]。

    这份 json 只用来填几张表，不进版本库（.gitignore 里已排除），
    免得把学号电话推到公开仓库上。
    """
    import json

    cfg_path = Path(__file__).resolve().parent / "members.json"
    blank = {
        "a_name": "[[甲]]", "b_name": "[[乙]]",
        "a_id": "[[学号1]]", "b_id": "[[学号2]]",
        "a_major": "[[专业]]", "b_major": "[[专业]]",
        "phone": "[[电话]]", "mail": "[[邮箱]]", "grade": "",
    }
    if not cfg_path.exists():
        return blank
    try:
        raw = json.loads(cfg_path.read_text(encoding="utf-8"))
    except (OSError, ValueError) as e:
        print(f"  ! 读取 members.json 失败，继续用占位符：{e}")
        return blank

    def pick(section, key, fallback):
        val = (raw.get(section) or {}).get(key) or ""
        return val.strip() or fallback

    a, b = raw.get("甲") or {}, raw.get("乙") or {}
    out = dict(blank)
    out["a_name"] = (a.get("姓名") or "").strip() or blank["a_name"]
    out["b_name"] = (b.get("姓名") or "").strip() or blank["b_name"]
    out["a_id"] = (a.get("学号") or "").strip() or blank["a_id"]
    out["b_id"] = (b.get("学号") or "").strip() or blank["b_id"]
    out["a_major"] = (a.get("专业") or "").strip() or blank["a_major"]
    out["b_major"] = (b.get("专业") or "").strip() or blank["b_major"]
    out["phone"] = (raw.get("电话") or "").strip() or blank["phone"]
    out["mail"] = (raw.get("邮箱") or "").strip() or blank["mail"]
    out["grade"] = (raw.get("年级") or "").strip()
    return out


_MB = _load_members()

NAME_A = _MB["a_name"]
NAME_B = _MB["b_name"]
ID_A = _MB["a_id"]
ID_B = _MB["b_id"]
MAJOR_A = _MB["a_major"]
MAJOR_B = _MB["b_major"]
GRADE = _MB["grade"] or "　　"      # 供「年级：＿＿」留白用
PHONE = _MB["phone"]
MAIL = _MB["mail"]

CONTENT_W = 14.55   # A4 21cm 减左右边距 3.17cm×2，再留一点余量


# ------------------------------------------------------------------ 基础工具
def cn(run, name, size=None, bold=None):
    run.font.name = name
    run._element.rPr.rFonts.set(qn("w:eastAsia"), name)
    if size is not None:
        run.font.size = Pt(size)
    if bold is not None:
        run.font.bold = bold


def new_doc():
    doc = Document()
    st = doc.styles["Normal"]
    st.font.name = SONG
    st.font.size = Pt(12)
    st.element.rPr.rFonts.set(qn("w:eastAsia"), SONG)
    for sec in doc.sections:
        sec.page_width = Cm(21)
        sec.page_height = Cm(29.7)
        sec.top_margin = Cm(2.54)
        sec.bottom_margin = Cm(2.54)
        sec.left_margin = Cm(3.17)
        sec.right_margin = Cm(3.17)
    return doc


def p(doc, text, size=12, font=SONG, align=None, bold=None,
      before=0, after=0, indent=0, spacing=1.5, left=None):
    par = doc.add_paragraph()
    pf = par.paragraph_format
    pf.space_before = Pt(before)
    pf.space_after = Pt(after)
    pf.line_spacing = spacing
    pf.first_line_indent = Pt(indent)
    if left is not None:
        pf.left_indent = Cm(left)
    if align is not None:
        par.alignment = align
    cn(par.add_run(text), font, size, bold)
    return par


def cell(c, text, size=10.5, font=SONG, bold=None, align=None):
    c.text = ""
    par = c.paragraphs[0]
    pf = par.paragraph_format
    pf.first_line_indent = Pt(0)
    pf.space_before = Pt(2)
    pf.space_after = Pt(2)
    pf.line_spacing = 1.15
    if align is not None:
        par.alignment = align
    cn(par.add_run(text), font, size, bold)


def shade(c, fill="E8EDF3"):
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:fill"), fill)
    c._tc.get_or_add_tcPr().append(shd)


def set_widths(t, widths_cm):
    """让列宽真正生效：同时改 tblGrid 与每个单元格的 tcW。

    注意不要手工往 tblPr 里 append tblLayout —— tblPr 子元素顺序固定，
    追加在 tblLook 之后属于非法位置，Word / LibreOffice 会整条忽略，
    列宽就白设了。table.autofit = False 已经会写位置正确的 tblLayout。
    """
    if sum(widths_cm) > CONTENT_W:
        k = CONTENT_W / sum(widths_cm)
        widths_cm = [w * k for w in widths_cm]
    for gc, w in zip(t._tbl.tblGrid.findall(qn("w:gridCol")), widths_cm):
        gc.set(qn("w:w"), str(int(w * 567)))       # 1cm = 567 twips
    for i, w in enumerate(widths_cm):
        for c in t.columns[i].cells:
            c.width = Cm(w)
    tbl_w = t._tbl.tblPr.find(qn("w:tblW"))
    if tbl_w is None:
        tbl_w = OxmlElement("w:tblW")
        t._tbl.tblPr.append(tbl_w)
    tbl_w.set(qn("w:type"), "dxa")
    tbl_w.set(qn("w:w"), str(int(sum(widths_cm) * 567)))


def grid(doc, widths, header=None, header_fs=10.5, hdr_merge_23=False):
    t = doc.add_table(rows=1, cols=len(widths))
    t.style = "Table Grid"
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    t.autofit = False
    set_widths(t, widths)
    if header:
        for i, txt in enumerate(header):
            c = t.rows[0].cells[i]
            cell(c, txt, size=header_fs, font=HEI, bold=True,
                 align=WD_ALIGN_PARAGRAPH.CENTER)
            shade(c)
        if hdr_merge_23:
            m = t.rows[0].cells[2].merge(t.rows[0].cells[5])
            cell(m, header[2], size=header_fs, font=HEI, bold=True,
                 align=WD_ALIGN_PARAGRAPH.CENTER)
            shade(m)
    return t


def add_row(t, values, fs=9, aligns=None):
    row = t.add_row()
    tr_pr = row._tr.get_or_add_trPr()
    el = OxmlElement("w:cantSplit")
    el.set(qn("w:val"), "true")
    tr_pr.append(el)
    for i, txt in enumerate(values):
        al = None
        if aligns and i in aligns:
            al = WD_ALIGN_PARAGRAPH.CENTER
        cell(row.cells[i], txt, size=fs, align=al)
    return row


def save(doc, name):
    OUTDIR.mkdir(parents=True, exist_ok=True)
    path = OUTDIR / name
    doc.save(path)
    print(f"  已生成 {path.name}")


# ------------------------------------------------------------------ 01 封面
def build_cover():
    doc = new_doc()
    p(doc, "云南大学软件学院期末课程报告", 22, HEI, WD_ALIGN_PARAGRAPH.CENTER,
      bold=True, before=40, after=6)
    p(doc, "Final Course Report", 12, TNR, WD_ALIGN_PARAGRAPH.CENTER, after=2)
    p(doc, "School of Software, Yunnan University", 12, TNR,
      WD_ALIGN_PARAGRAPH.CENTER, after=26)

    p(doc, "个人成绩", 14, HEI, WD_ALIGN_PARAGRAPH.CENTER, bold=True, after=6)
    t = grid(doc, [2.0, 4.4, 3.0, 4.4, 2.2],
             ["序号", "学号", "姓名", "专业", "成绩"])
    for i in ("1", "2", "3"):
        add_row(t, [i, "", "", "", ""], fs=10.5,
                aligns={0, 1, 2, 3, 4})

    p(doc, "", after=14)
    for label, value in [
        ("学　　期：", "2026-2027学年第一学期"),
        ("课程名称：", "编程能力提升"),
        ("任课教师：", "薛岗"),
        ("题　　目：", TITLE),
        ("组　　长：", NAME_A),
        ("联系电话：", PHONE),
        ("电子邮件：", MAIL),
    ]:
        par = doc.add_paragraph()
        par.paragraph_format.space_after = Pt(10)
        par.paragraph_format.line_spacing = 1.5
        par.paragraph_format.left_indent = Cm(2.2)
        cn(par.add_run(label), SONG, 14, True)
        cn(par.add_run(" " + value), SONG, 14, False)

    p(doc, "", after=24)
    p(doc, "报告完成时间： 2026 年 12 月     日", 14, SONG,
      WD_ALIGN_PARAGRAPH.CENTER)
    save(doc, "01-封面.docx")


# ------------------------------------------------------------- 02 成员及分工
def build_divide():
    doc = new_doc()
    p(doc, "项目成员及分工", 18, HEI, WD_ALIGN_PARAGRAPH.CENTER,
      bold=True, before=18, after=4)
    p(doc, "（工作量总和为100%）", 12, SONG, WD_ALIGN_PARAGRAPH.CENTER, after=14)

    # 学号列 2.8cm：12 位学号在 9pt 下约需 2.35cm，加上左右单元格边距 0.19×2，
    # 2.3cm 会把学号折成两行（实测 20231234567 / 8），所以这里给到 2.8。
    t = grid(doc, [1.2, 2.8, 2.4, 6.5, 1.7],
             ["序号", "学  号", "姓  名", "工作内容", "工作量（%）"])
    add_row(t, ["1", ID_A, NAME_A,
                "题目拆解与实验矩阵设计；核心引擎（限流、去重、库存扣减、"
                "任务队列、消费落库、超时回补）的实现与单元测试；E1～E5 "
                "实验代码与数据采集；报告第 2 章撰写。", "55"], fs=9)
    add_row(t, ["2", ID_B, NAME_B,
                "Web 监控面板（前端页面、接口层、图表）设计与实现；自写 MPSC "
                "环形队列的设计与验证；E6 正确性实验与 E7 极端流量实验；"
                "实验数据图表化与交叉核对；报告第 3、4 章撰写。", "45"], fs=9)
    add_row(t, ["3", "", "", "", ""], fs=9)

    p(doc, "说明：两人均参与方案讨论、实验复盘与答辩准备；"
           "工作量按实际投入工时折算，合计 100%。",
      10.5, SONG, before=18, indent=21)
    save(doc, "02-项目成员及分工.docx")


# ------------------------------------------------------------ 03 小组评分表
GROUP_ROWS = [
    ("构思与选题 （C, 25分）", None),
    ("选题意义", ("10", "意义重大", "意义较大", "意义一般,属于简单的开发", "无意义")),
    ("技术路线的可行程度",
     ("15", "合理可行具体且有创新", "合理可行,具体", "基本合理可行", "不够合理")),
    ("设计 （D, 20分）", None),
    ("设计内容", ("10", "内容非常丰富", "内容较丰富", "内容一般", "内容欠缺")),
    ("理论知识应用水平",
     ("10", "应用情况良好、准确，重点突出", "应用情况基本良好、准确",
      "应用水平一般", "应用水平欠缺")),
    ("实现 （I, 15分）", None),
    ("小组整体工作量",
     ("15", "高出平均要求工作量15%以上", "高出平均要求工作量",
      "达到平均要求工作量", "低于平均要求工作量")),
    ("运作 （O, 15分）", None),
    ("达到预期目标的程度", ("15", "完全达到", "较好达到", "基本达到", "未能达到")),
    ("文档总结情况（25分）", None),
    ("文字表达", ("5", "文字表达非常好", "文字表达较好", "文字表达一般",
                  "文字表达差意思不明了")),
    ("文档组织", ("5", "逻辑结构清晰", "逻辑组织较好", "逻辑组织一般", "逻辑不清")),
    ("文档制作", ("5", "制作非常专业化", "制作良好", "制作一般", "制作效果差")),
    ("报告质量", ("10", "整体效果很好", "整体效果良好", "整体效果一般",
                  "整体效果差")),
    ("综合得分（满分100分）", None),
]

WIDTHS_715 = [3.5, 1.3, 2.6, 2.6, 2.6, 2.3, 1.3]


def _score_sheet(doc, title, rows, head_note=None, tail_note=None):
    p(doc, "云南大学软件学院2026-2027学年第一学期", 12, SONG,
      WD_ALIGN_PARAGRAPH.CENTER, after=2)
    p(doc, title, 15, HEI, WD_ALIGN_PARAGRAPH.CENTER, bold=True,
      before=2, after=10)
    if head_note:
        p(doc, head_note, 10, SONG, after=8)

    t = doc.add_table(rows=2, cols=7)
    t.style = "Table Grid"
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    t.autofit = False
    set_widths(t, WIDTHS_715)

    # 第一行：指标内容 / 分值 / 指标内涵及评估标准（跨 4 列）/ 得分
    h = t.rows[0].cells
    cell(h[0], "指标内容", size=10.5, font=HEI, bold=True,
         align=WD_ALIGN_PARAGRAPH.CENTER)
    cell(h[1], "分值", size=10.5, font=HEI, bold=True,
         align=WD_ALIGN_PARAGRAPH.CENTER)
    cell(h[2], "指标内涵及评估标准", size=10.5, font=HEI, bold=True,
         align=WD_ALIGN_PARAGRAPH.CENTER)
    h[2].merge(h[5])
    cell(h[6], "得\n分", size=10.5, font=HEI, bold=True,
         align=WD_ALIGN_PARAGRAPH.CENTER)
    for c in h:
        shade(c)

    # 第二行：A / B / C / D
    g = t.rows[1].cells
    for idx, txt in ((0, ""), (1, "")):
        cell(g[idx], txt, size=10.5)
    for j, grade in enumerate(["A", "B", "C", "D"], start=2):
        cell(g[j], grade, size=10.5, font=HEI, bold=True,
             align=WD_ALIGN_PARAGRAPH.CENTER)
    cell(g[6], "", size=10.5)
    for c in g:
        shade(c)

    band_rows = []
    for name, vals in rows:
        if vals is None:
            row = t.add_row()
            m = row.cells[0].merge(row.cells[5])
            cell(m, name, size=9.5, font=HEI, bold=True,
                 align=WD_ALIGN_PARAGRAPH.CENTER)
            shade(m, "F4F5F7")
            band_rows.append(row)
        else:
            add_row(t, [name, *vals, ""], fs=9, aligns={0, 1, 6})

    p(doc, "评语：", 10.5, SONG, before=8, after=0, spacing=1.0)
    for _ in range(2):
        p(doc, "　" + "_" * 44, 10.5, SONG, after=4, spacing=1.0)
    par = doc.add_paragraph()
    par.paragraph_format.space_before = Pt(8)
    par.paragraph_format.line_spacing = 1.0
    par.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    cn(par.add_run("任课教师签名：            日期：      "), SONG, 10.5)
    if tail_note:
        p(doc, tail_note, 9.5, SONG, before=6, indent=0, spacing=1.0)
    return t


def build_group_score():
    doc = new_doc()
    _score_sheet(doc, "《编程能力提升》期末报告小组成绩考核表", GROUP_ROWS)
    save(doc, "03-小组评分表.docx")


# ------------------------------------------------------------ 04 个人评分表
PERSON_ROWS = [
    ("解决的关键技术问题",
     ("10", "准确，范围合适重点突出", "基本准确", "部分关键", "未抓住关键")),
    ("项目完成的技术水平（个人）",
     ("10", "难度很大达到较高水平", "难度较大超出一般水平",
      "难度一般达到普通水平", "难度小很容易实现")),
    ("成员工作量",
     ("5", "高出平均要求工作量15%以上", "高出平均要求工作量",
      "达到平均要求工作量", "低于平均要求工作量")),
    ("团队合作精神",
     ("5", "很强的团队合作精神", "合作情况良好", "合作情况一般",
      "合作不好，各自为政")),
    ("达到预期目标的程度", ("10", "完全达到", "较好达到", "基本达到", "未能达到")),
    ("小组考核成绩", ("60", "按小组考核成绩折算", None, None, None)),
    ("综合得分（满分100分）", None),
]


def build_person_score(name, id_no, major, filename):
    """个人成绩考核表。每人一份，所以姓名、学号、专业、文件名都得按人来生成。"""
    doc = new_doc()
    t = _score_sheet(
        doc,
        "《编程能力提升》期末报告个人成绩考核表",
        [(n, v) for n, v in PERSON_ROWS if n != "综合得分（满分100分）"],
        head_note=f"年级：{GRADE}   专业：{major}   学号：{id_no}   姓名：{name}",
        tail_note="注：本表每人一份，单面打印。",
    )

    # 「小组考核成绩」这一行的四列评估标准合并成一格
    for row in t.rows[2:]:
        if row.cells[0].text.strip() == "小组考核成绩":
            m = row.cells[2].merge(row.cells[3]).merge(row.cells[4]).merge(row.cells[5])
            cell(m, "按小组考核成绩折算", size=9,
                 align=WD_ALIGN_PARAGRAPH.CENTER)
            break

    # 「综合得分」单独补在最末（上面的循环跳过了它）
    row = t.add_row()
    tr_pr = row._tr.get_or_add_trPr()
    el = OxmlElement("w:cantSplit")
    el.set(qn("w:val"), "true")
    tr_pr.append(el)
    m = row.cells[0].merge(row.cells[1])
    cell(m, "综合得分（满分100分）", size=9,
         align=WD_ALIGN_PARAGRAPH.CENTER)
    m2 = row.cells[2].merge(row.cells[3]).merge(row.cells[4]).merge(row.cells[5])
    cell(m2, "", size=9)
    cell(row.cells[6], "", size=9)

    save(doc, filename)


def main():
    print("生成封面与表格：")
    print(f"  组长 {NAME_A} / 成员 {NAME_B}"
          + ("（仍有占位符，填 tools/members.json 后重跑）"
             if "[[" in NAME_A + NAME_B else ""))
    build_cover()
    build_divide()
    build_group_score()
    build_person_score(NAME_A, ID_A, MAJOR_A, "04-个人评分表-甲.docx")
    build_person_score(NAME_B, ID_B, MAJOR_B, "05-个人评分表-乙.docx")


if __name__ == "__main__":
    main()
