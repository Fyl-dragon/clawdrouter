from docx import Document
from docx.enum.section import WD_SECTION
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_CELL_VERTICAL_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Inches, Pt, RGBColor


OUT = "outputs/Upstream_API_HTTP_413_status_code_incident_report.docx"

BLUE = RGBColor(46, 116, 181)
DARK_BLUE = RGBColor(31, 77, 120)
INK = RGBColor(34, 34, 34)
MUTED = RGBColor(90, 90, 90)
LIGHT_GRAY = "F2F4F7"
CALLOUT = "F4F6F9"


def set_run_font(run, size=None, color=None, bold=None, name="Calibri"):
    run.font.name = name
    run._element.rPr.rFonts.set(qn("w:ascii"), name)
    run._element.rPr.rFonts.set(qn("w:hAnsi"), name)
    run._element.rPr.rFonts.set(qn("w:eastAsia"), "Microsoft YaHei")
    if size is not None:
        run.font.size = Pt(size)
    if color is not None:
        run.font.color.rgb = color
    if bold is not None:
        run.bold = bold


def set_cell_shading(cell, fill):
    tc_pr = cell._tc.get_or_add_tcPr()
    shd = tc_pr.find(qn("w:shd"))
    if shd is None:
        shd = OxmlElement("w:shd")
        tc_pr.append(shd)
    shd.set(qn("w:fill"), fill)


def set_cell_margins(cell, top=60, start=120, bottom=60, end=120):
    tc_pr = cell._tc.get_or_add_tcPr()
    tc_mar = tc_pr.first_child_found_in("w:tcMar")
    if tc_mar is None:
        tc_mar = OxmlElement("w:tcMar")
        tc_pr.append(tc_mar)
    for m, v in [("top", top), ("start", start), ("bottom", bottom), ("end", end)]:
        node = tc_mar.find(qn(f"w:{m}"))
        if node is None:
            node = OxmlElement(f"w:{m}")
            tc_mar.append(node)
        node.set(qn("w:w"), str(v))
        node.set(qn("w:type"), "dxa")


def set_table_geometry(table, widths):
    table.alignment = WD_TABLE_ALIGNMENT.LEFT
    table.autofit = False
    tbl_pr = table._tbl.tblPr
    tbl_w = tbl_pr.find(qn("w:tblW"))
    if tbl_w is None:
        tbl_w = OxmlElement("w:tblW")
        tbl_pr.append(tbl_w)
    tbl_w.set(qn("w:w"), str(sum(widths)))
    tbl_w.set(qn("w:type"), "dxa")
    tbl_ind = tbl_pr.find(qn("w:tblInd"))
    if tbl_ind is None:
        tbl_ind = OxmlElement("w:tblInd")
        tbl_pr.append(tbl_ind)
    tbl_ind.set(qn("w:w"), "120")
    tbl_ind.set(qn("w:type"), "dxa")
    layout = tbl_pr.find(qn("w:tblLayout"))
    if layout is None:
        layout = OxmlElement("w:tblLayout")
        tbl_pr.append(layout)
    layout.set(qn("w:type"), "fixed")

    grid = table._tbl.tblGrid
    for child in list(grid):
        grid.remove(child)
    for width in widths:
        col = OxmlElement("w:gridCol")
        col.set(qn("w:w"), str(width))
        grid.append(col)

    for row in table.rows:
        for idx, cell in enumerate(row.cells):
            cell.width = Pt(widths[idx] / 20)
            tc_pr = cell._tc.get_or_add_tcPr()
            tc_w = tc_pr.find(qn("w:tcW"))
            if tc_w is None:
                tc_w = OxmlElement("w:tcW")
                tc_pr.append(tc_w)
            tc_w.set(qn("w:w"), str(widths[idx]))
            tc_w.set(qn("w:type"), "dxa")
            set_cell_margins(cell)
            cell.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER


def paragraph_border_bottom(paragraph, color="2E74B5", size="8", space="6"):
    p_pr = paragraph._p.get_or_add_pPr()
    p_bdr = p_pr.find(qn("w:pBdr"))
    if p_bdr is None:
        p_bdr = OxmlElement("w:pBdr")
        p_pr.append(p_bdr)
    bottom = p_bdr.find(qn("w:bottom"))
    if bottom is None:
        bottom = OxmlElement("w:bottom")
        p_bdr.append(bottom)
    bottom.set(qn("w:val"), "single")
    bottom.set(qn("w:sz"), size)
    bottom.set(qn("w:space"), space)
    bottom.set(qn("w:color"), color)


def add_heading(doc, text, level=1):
    p = doc.add_paragraph()
    p.style = f"Heading {level}"
    p.paragraph_format.keep_with_next = True
    p.add_run(text)
    return p


def add_body(doc, text, after=4):
    p = doc.add_paragraph()
    p.style = "Normal"
    p.paragraph_format.space_after = Pt(after)
    p.add_run(text)
    return p


def add_bullet(doc, text):
    p = doc.add_paragraph(style="List Bullet")
    p.paragraph_format.space_after = Pt(4)
    p.add_run(text)
    return p


def add_number(doc, text):
    p = doc.add_paragraph(style="List Number")
    p.paragraph_format.space_after = Pt(4)
    p.add_run(text)
    return p


def add_callout(doc, title, body):
    table = doc.add_table(rows=1, cols=1)
    set_table_geometry(table, [9360])
    cell = table.cell(0, 0)
    set_cell_shading(cell, CALLOUT)
    p = cell.paragraphs[0]
    p.paragraph_format.space_after = Pt(4)
    r = p.add_run(title)
    set_run_font(r, size=11, color=DARK_BLUE, bold=True)
    p2 = cell.add_paragraph()
    p2.paragraph_format.space_after = Pt(0)
    p2.paragraph_format.line_spacing = 1.05
    r2 = p2.add_run(body)
    set_run_font(r2, size=11, color=INK)
    doc.add_paragraph().paragraph_format.space_after = Pt(2)


def add_status_table(doc):
    rows = [
        ("事故类型", "上游错误状态码透传异常"),
        ("触发场景", "非流式响应请求；上游原厂 API 返回 HTTP 413；请求处理时间较长并触发 HTTP 心跳检测"),
        ("客户表现", "客户侧收到 HTTP 200，而非上游实际返回的 HTTP 413"),
        ("当前状态", "问题已定位，修复工作正在进行中"),
    ]
    table = doc.add_table(rows=1 + len(rows), cols=2)
    table.style = "Table Grid"
    set_table_geometry(table, [2100, 7260])
    for idx, text in enumerate(["字段", "说明"]):
        cell = table.cell(0, idx)
        set_cell_shading(cell, LIGHT_GRAY)
        r = cell.paragraphs[0].add_run(text)
        set_run_font(r, size=10.5, color=INK, bold=True)
    for r_idx, (label, value) in enumerate(rows, start=1):
        c0, c1 = table.cell(r_idx, 0), table.cell(r_idx, 1)
        rr = c0.paragraphs[0].add_run(label)
        set_run_font(rr, size=10.5, color=INK, bold=True)
        rr = c1.paragraphs[0].add_run(value)
        set_run_font(rr, size=10.5, color=INK)
    doc.add_paragraph().paragraph_format.space_after = Pt(2)


def build():
    doc = Document()
    section = doc.sections[0]
    section.page_width = Inches(8.5)
    section.page_height = Inches(11)
    section.top_margin = Inches(1)
    section.bottom_margin = Inches(1)
    section.left_margin = Inches(1)
    section.right_margin = Inches(1)
    section.header_distance = Inches(0.492)
    section.footer_distance = Inches(0.492)

    styles = doc.styles
    normal = styles["Normal"]
    normal.font.name = "Calibri"
    normal._element.rPr.rFonts.set(qn("w:eastAsia"), "Microsoft YaHei")
    normal.font.size = Pt(11)
    normal.font.color.rgb = INK
    normal.paragraph_format.space_after = Pt(4)
    normal.paragraph_format.line_spacing = 1.05

    for name, size, color, before, after in [
        ("Heading 1", 16, BLUE, 10, 5),
        ("Heading 2", 13, BLUE, 8, 4),
        ("Heading 3", 12, DARK_BLUE, 6, 3),
    ]:
        style = styles[name]
        style.font.name = "Calibri"
        style._element.rPr.rFonts.set(qn("w:eastAsia"), "Microsoft YaHei")
        style.font.size = Pt(size)
        style.font.color.rgb = color
        style.font.bold = True
        style.paragraph_format.space_before = Pt(before)
        style.paragraph_format.space_after = Pt(after)
        style.paragraph_format.keep_with_next = True

    for style_name in ["List Bullet", "List Number"]:
        style = styles[style_name]
        style.font.name = "Calibri"
        style._element.rPr.rFonts.set(qn("w:eastAsia"), "Microsoft YaHei")
        style.font.size = Pt(11)
        style.paragraph_format.left_indent = Inches(0.5)
        style.paragraph_format.first_line_indent = Inches(-0.25)
        style.paragraph_format.space_after = Pt(4)
        style.paragraph_format.line_spacing = 1.1

    header_p = section.header.paragraphs[0]
    header_p.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    header_p.paragraph_format.space_after = Pt(0)
    hr = header_p.add_run("事故报告 | HTTP 413 状态码透传异常")
    set_run_font(hr, size=9, color=MUTED)

    footer_p = section.footer.paragraphs[0]
    footer_p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    fr = footer_p.add_run("内部技术事故报告")
    set_run_font(fr, size=9, color=MUTED)

    title = doc.add_paragraph()
    title.paragraph_format.space_before = Pt(8)
    title.paragraph_format.space_after = Pt(4)
    tr = title.add_run("事故报告")
    set_run_font(tr, size=24, color=RGBColor(0, 0, 0), bold=True)

    subtitle = doc.add_paragraph()
    subtitle.paragraph_format.space_after = Pt(10)
    sr = subtitle.add_run("Upstream API 返回 HTTP 413 时客户侧收到 HTTP 200 的问题说明")
    set_run_font(sr, size=14, color=MUTED)

    metadata = [
        ("报告日期：", "2026年6月29日"),
        ("事故状态：", "已定位，修复中"),
        ("影响场景：", "非流式响应请求"),
        ("问题摘要：", "上游原厂 API 实际返回 HTTP 413，但由于系统在等待期间提前发送 HTTP 心跳检测，客户侧最终收到 HTTP 200。"),
    ]
    for label, value in metadata:
        p = doc.add_paragraph()
        p.paragraph_format.space_after = Pt(2)
        lr = p.add_run(label)
        set_run_font(lr, size=11, color=INK, bold=True)
        vr = p.add_run(value)
        set_run_font(vr, size=11, color=INK)

    rule = doc.add_paragraph()
    rule.paragraph_format.space_before = Pt(6)
    rule.paragraph_format.space_after = Pt(8)
    paragraph_border_bottom(rule)

    add_heading(doc, "一、事故概述", 1)
    add_body(
        doc,
        "本次事故涉及非流式响应场景下的 HTTP 状态码透传异常。客户发起非流式请求后，系统将请求转发至上游原厂 API。上游原厂 API 实际返回 HTTP 413，但客户侧最终收到的 HTTP 状态码为 200，导致客户无法通过状态码准确判断该请求已因上游限制失败。",
    )
    add_callout(
        doc,
        "核心结论",
        "原厂返回的真实状态码应为 HTTP 413；客户收到 HTTP 200 的原因是系统在非流式长耗时请求中提前发送了 HTTP 心跳检测，而该心跳响应使用了 200 状态码。",
    )

    add_heading(doc, "二、影响范围", 1)
    add_status_table(doc)
    add_body(doc, "该问题主要影响客户对请求结果的判断，不代表上游请求实际成功。对于依赖 HTTP 状态码进行错误处理、告警或重试控制的客户，可能出现误判。")

    add_heading(doc, "三、事故原因", 1)
    add_body(
        doc,
        "在非流式响应场景中，请求需要等待上游原厂 API 完整处理完成后才能向客户返回最终响应。部分请求的上游处理时间较长，为避免客户侧连接在长时间无响应时超时，系统会在等待上游最终结果期间向客户连接发送 HTTP 心跳检测。",
    )
    add_body(
        doc,
        "当前心跳检测机制使用的 HTTP 状态码为 200。由于 HTTP 响应状态码一旦发送给客户端后即被确定，后续即使系统收到上游原厂 API 返回的 HTTP 413，也无法再修改已经发送给客户的状态码。因此客户最终看到的是心跳阶段已经确认的 HTTP 200，而不是上游实际返回的 HTTP 413。",
    )

    add_heading(doc, "四、实际操作链路", 1)
    chain = [
        "客户发起非流式 API 请求。",
        "系统接收请求后，将请求转发至上游原厂 API。",
        "由于该请求为非流式响应，系统需要等待上游完整响应后才能返回最终结果。",
        "上游处理时间较长，系统为了避免客户侧连接超时，向客户连接发送 HTTP 心跳检测。",
        "当前 HTTP 心跳检测使用 200 状态码，客户连接因此收到并确认了 HTTP 200。",
        "随后上游原厂 API 返回真实错误状态码 HTTP 413。",
        "系统收到上游 HTTP 413 后，由于客户侧 HTTP 状态码已在心跳阶段发送，无法再改写为 413。",
        "最终客户侧看到的状态码为 HTTP 200，与上游原厂 API 的真实状态码 HTTP 413 不一致。",
    ]
    for item in chain:
        add_number(doc, item)

    add_heading(doc, "五、根本原因", 1)
    add_body(
        doc,
        "根本原因是非流式长耗时请求中的 HTTP 心跳机制提前发送了 200 状态码，导致后续上游真实错误状态码无法被正确透传。该问题属于状态码发送时机与上游最终响应状态之间的处理逻辑缺陷。",
    )

    add_heading(doc, "六、修复措施", 1)
    fixes = [
        "调整非流式响应场景下的心跳机制，避免在最终状态未确定前提前确认成功状态码。",
        "确保上游原厂 API 返回错误状态时，系统能够正确向客户透传真实状态码。",
        "补充 HTTP 413 及其他上游错误状态码在非流式响应场景下的测试覆盖。",
        "增加长耗时非流式请求与心跳机制组合场景的回归验证，重点检查状态码一致性。",
    ]
    for item in fixes:
        add_bullet(doc, item)

    add_heading(doc, "七、当前进展与后续预防", 1)
    add_body(doc, "目前问题已完成定位，修复工作正在进行中。修复完成后，将对非流式响应、上游错误状态码、长耗时请求、心跳检测等组合场景进行回归验证。")
    add_body(doc, "后续将把状态码透传一致性纳入相关链路的自动化验证范围，避免类似因中间状态响应提前确认而影响最终错误状态透传的问题再次发生。")

    doc.save(OUT)


if __name__ == "__main__":
    build()
