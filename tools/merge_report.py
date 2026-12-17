"""
按课程装订顺序合并出最终报告。

    统一封面（单面） → 课程报告要求（双面） → 项目成员及分工（单面）
    → 期末报告小组成绩考核表（单面） → 个人成绩考核表（每人一份，单面）
    → 正文（双面）

前置部分不编页码，正文单独一节、页码从 1 重新开始。

为什么不用 Word COM：沙箱里 Word 起来后拿不到窗口句柄，InsertFile 会卡死
（实测进程存活但 120 秒无任何输出）。docxcompose 在 OOXML 层面直接搬
body 元素，样式、图片、编号都会一并带过来，不需要 Word。
"""

from pathlib import Path

from docx import Document
from docx.enum.section import WD_SECTION
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt

ROOT = Path(__file__).resolve().parent.parent
PARTS = ROOT / "reports" / "_parts"
OUT = ROOT / "reports" / "15-秒杀订单队列优化-项目报告（含封面）.docx"

BODY = ROOT / "reports" / "15-秒杀订单队列优化-项目开发总结报告.docx"
REQ = ROOT / "_source" / "编程能力提升.期末项目实践要求.2026.v1.docx"

SONG = "宋体"


def new_master():
    """主文档提供纸张、页边距与正文样式。

    Normal 样式必须和正文报告一致：docxcompose 合并时以主文档的 Normal 为准，
    主文档不带行距的话，正文的 1.5 倍行距会整体丢失（实测 44 页缩到 39 页）。
    """
    doc = Document()
    st = doc.styles["Normal"]
    st.font.name = SONG
    st.font.size = Pt(12)
    st.element.rPr.rFonts.set(qn("w:eastAsia"), SONG)
    pf = st.paragraph_format
    pf.line_spacing = 1.5
    pf.space_before = Pt(0)
    pf.space_after = Pt(0)
    pf.first_line_indent = Pt(24)
    for sec in doc.sections:
        sec.page_width = Cm(21)
        sec.page_height = Cm(29.7)
        sec.top_margin = Cm(2.54)
        sec.bottom_margin = Cm(2.54)
        sec.left_margin = Cm(3.17)
        sec.right_margin = Cm(3.17)
    return doc


def freeze_format(doc):
    """把段落格式从样式固化成直接格式。

    课程要求那份文件原本靠自己的 Normal 样式（10.5pt、单倍行距、无缩进），
    合并后会继承主文档的样式而走形。这里逐段把「当前实际生效」的值写成
    直接格式，视觉上就和原文件一模一样了。
    """
    from docx.text.paragraph import Paragraph

    for el in doc.element.body:
        if el.tag != qn("w:p"):
            continue
        par = Paragraph(el, doc)
        base_pf = par.style.paragraph_format
        base_run = par.style.font

        pf = par.paragraph_format
        if pf.line_spacing is None:
            pf.line_spacing = base_pf.line_spacing or 1.0
        if pf.first_line_indent is None:
            pf.first_line_indent = base_pf.first_line_indent or Pt(0)
        if pf.space_before is None:
            pf.space_before = base_pf.space_before or Pt(0)
        if pf.space_after is None:
            pf.space_after = base_pf.space_after or Pt(0)
        if pf.left_indent is None and base_pf.left_indent is not None:
            pf.left_indent = base_pf.left_indent

        for run in par.runs:
            if run.font.size is None and base_run.size is not None:
                run.font.size = base_run.size
            if run.font.name is None and base_run.name is not None:
                cn_name = base_run.name
                run.font.name = cn_name
                run._element.rPr.rFonts.set(qn("w:eastAsia"), cn_name)


def clear_footer(section):
    section.footer.is_linked_to_previous = False
    for p in section.footer.paragraphs:
        for r in list(p.runs):
            r._element.getparent().remove(r._element)


def page_number_footer(section, start=1):
    """页脚居中放一个 PAGE 域，并让本节页码从 start 开始。"""
    section.footer.is_linked_to_previous = False
    par = section.footer.paragraphs[0]
    par.alignment = 1                       # 居中
    for r in list(par.runs):
        r._element.getparent().remove(r._element)

    run = par.add_run()
    run.font.name = SONG
    run.font.size = Pt(10.5)
    run._element.rPr.rFonts.set(qn("w:eastAsia"), SONG)

    fld_begin = OxmlElement("w:fldChar")
    fld_begin.set(qn("w:fldCharType"), "begin")
    instr = OxmlElement("w:instrText")
    instr.set(qn("xml:space"), "preserve")
    instr.text = " PAGE "
    fld_sep = OxmlElement("w:fldChar")
    fld_sep.set(qn("w:fldCharType"), "separate")
    fld_end = OxmlElement("w:fldChar")
    fld_end.set(qn("w:fldCharType"), "end")
    for el in (fld_begin, instr, fld_sep, fld_end):
        run._element.append(el)

    # 页码从 1 重新开始
    sect_pr = section._sectPr
    old = sect_pr.find(qn("w:pgNumType"))
    if old is not None:
        sect_pr.remove(old)
    pg = OxmlElement("w:pgNumType")
    pg.set(qn("w:start"), str(start))
    sect_pr.append(pg)


def mark_page_break(doc):
    """给文档的第一段加上「段前分页」，让它从新页开始。

    docxcompose 只搬 body 元素，不会自动插入分页符，所以每份文件都会
    接着上一份的末尾排下去。这里直接改源文档的第一段，搬过去后照样生效。
    """
    from docx.text.paragraph import Paragraph

    for el in doc.element.body:
        if el.tag == qn("w:p"):
            Paragraph(el, doc).paragraph_format.page_break_before = True
            return
    # 文档以表格或分节符开头时，退化成插一个空段落
    par = doc.add_paragraph()
    par.paragraph_format.page_break_before = True


def main():
    from docxcompose.composer import Composer

    front = [
        PARTS / "01-封面.docx",
        REQ,
        PARTS / "02-项目成员及分工.docx",
        PARTS / "03-小组评分表.docx",
        PARTS / "04-个人评分表-甲.docx",
        PARTS / "05-个人评分表-乙.docx",   # 每位成员一份
    ]
    for f in front + [BODY]:
        if not f.exists():
            raise SystemExit(f"缺少文件：{f}")

    master = new_master()
    composer = Composer(master)

    for i, f in enumerate(front):
        doc = Document(str(f))
        # 只有课程要求那份文件依赖它自己的 Normal 样式，其余文件每段都写了
        # 直接格式；对它们做固化反而会把表格撑高（评分表从 1 页变 2 页）。
        if f == REQ:
            freeze_format(doc)
        if i:
            mark_page_break(doc)
        composer.append(doc)
        print(f"  已并入 {f.name}")

    # 前置部分结束，正文另起一节（add_section 自带分页）
    composer.doc.add_section(WD_SECTION.NEW_PAGE)
    composer.append(Document(str(BODY)))
    print(f"  已并入 {BODY.name}")

    secs = composer.doc.sections
    print(f"节数：{len(secs)}")
    # 前置部分和目录都不编页码，只有正文节从 1 开始
    for s in secs[:-1]:
        clear_footer(s)
    page_number_footer(secs[-1], start=1)

    OUT.parent.mkdir(parents=True, exist_ok=True)
    composer.save(str(OUT))
    print(f"已生成 {OUT}")


if __name__ == "__main__":
    main()
