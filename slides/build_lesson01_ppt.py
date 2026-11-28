"""生成《SQL 零基础第 1 课：单表查询核心四件套》12 页精美教学 PPT。"""

from pathlib import Path
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.util import Inches, Pt

# ---------------- Palette & Typography ----------------
NAVY_DARK = RGBColor(0x0F, 0x17, 0x2A)      # #0F172A Hero / Dark slide bg
CODE_BG = RGBColor(0x1E, 0x29, 0x3B)        # #1E293B Terminal card bg
CODE_BORDER = RGBColor(0x33, 0x41, 0x55)    # #334155
BG_LIGHT = RGBColor(0xF8, 0xFA, 0xFC)       # #F8FAFC Clean light canvas
WHITE = RGBColor(0xFF, 0xFF, 0xFF)
BORDER_LIGHT = RGBColor(0xE2, 0xE8, 0xF0)   # #E2E8F0
ROW_ALT = RGBColor(0xF1, 0xF5, 0xF9)        # #F1F5F9

BLUE = RGBColor(0x02, 0x84, 0xC7)           # #0284C7 Primary accent
BLUE_SOFT = RGBColor(0xE0, 0xF2, 0xFE)      # #E0F2FE
BLUE_LIGHT = RGBColor(0x38, 0xBD, 0xF8)     # #38BDF8 For dark bg highlights
TEAL = RGBColor(0x0D, 0x94, 0x88)           # #0D9488 Secondary accent
TEAL_SOFT = RGBColor(0xCC, 0xFB, 0xF1)      # #CCFBF1
AMBER = RGBColor(0xD9, 0x77, 0x06)          # #D97706 Warm highlight
AMBER_SOFT = RGBColor(0xFE, 0xF3, 0xC7)     # #FEF3C7
RED = RGBColor(0xDC, 0x26, 0x26)            # #DC2626 Error / Pitfall
RED_SOFT = RGBColor(0xFE, 0xE2, 0xE2)       # #FEE2E2
GREEN = RGBColor(0x05, 0x96, 0x69)          # #059669 Good / Correct
GREEN_SOFT = RGBColor(0xD1, 0xFA, 0xE5)     # #D1FAE5
PURPLE = RGBColor(0x7C, 0x3A, 0xED)         # #7C3AED
PURPLE_SOFT = RGBColor(0xED, 0xE9, 0xFE)

TEXT_DARK = RGBColor(0x0F, 0x17, 0x2A)
TEXT_BODY = RGBColor(0x33, 0x41, 0x55)
TEXT_MUTED = RGBColor(0x64, 0x74, 0x8B)
TEXT_LIGHT = RGBColor(0xE2, 0xE8, 0xF0)

FONT_CN = "Microsoft YaHei"
FONT_CODE = "Consolas"

SLIDE_W = Inches(13.333)
SLIDE_H = Inches(7.5)
TOTAL_SLIDES = 12


# ---------------- Drawing Helpers ----------------
def set_slide_bg(slide, color: RGBColor) -> None:
    fill = slide.background.fill
    fill.solid()
    fill.fore_color.rgb = color


def add_rect(
    slide,
    left,
    top,
    width,
    height,
    fill_color: RGBColor,
    border_color: RGBColor | None = None,
    border_pt: float = 1.0,
    rounded: bool = False,
):
    shape_type = MSO_SHAPE.ROUNDED_RECTANGLE if rounded else MSO_SHAPE.RECTANGLE
    shape = slide.shapes.add_shape(shape_type, left, top, width, height)
    if rounded:
        try:
            shape.adjustments[0] = 0.06
        except Exception:
            pass
    shape.fill.solid()
    shape.fill.fore_color.rgb = fill_color
    if border_color is not None:
        shape.line.color.rgb = border_color
        shape.line.width = Pt(border_pt)
    else:
        shape.line.fill.background()
    shape.shadow.inherit = False
    return shape


def add_pill(
    slide,
    left,
    top,
    width,
    height,
    text: str,
    fill_color: RGBColor,
    text_color: RGBColor,
    font_size: float = 11.5,
    bold: bool = True,
):
    shape = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, left, top, width, height)
    try:
        shape.adjustments[0] = 0.5
    except Exception:
        pass
    shape.fill.solid()
    shape.fill.fore_color.rgb = fill_color
    shape.line.fill.background()
    shape.shadow.inherit = False
    tf = shape.text_frame
    tf.word_wrap = False
    tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    tf.margin_left = Inches(0.1)
    tf.margin_right = Inches(0.1)
    tf.margin_top = Inches(0.02)
    tf.margin_bottom = Inches(0.02)
    p = tf.paragraphs[0]
    p.alignment = PP_ALIGN.CENTER
    run = p.add_run()
    run.text = text
    run.font.name = FONT_CN
    run.font.size = Pt(font_size)
    run.font.bold = bold
    run.font.color.rgb = text_color
    return shape


def add_text(
    slide,
    left,
    top,
    width,
    height,
    text: str,
    font_size: float = 14,
    color: RGBColor = TEXT_DARK,
    bold: bool = False,
    font_name: str = FONT_CN,
    align: PP_ALIGN = PP_ALIGN.LEFT,
    line_spacing: float = 1.25,
    valign: MSO_ANCHOR = MSO_ANCHOR.TOP,
):
    tb = slide.shapes.add_textbox(left, top, width, height)
    tf = tb.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = valign
    tf.margin_left = Inches(0.02)
    tf.margin_right = Inches(0.02)
    tf.margin_top = Inches(0.02)
    tf.margin_bottom = Inches(0.02)
    lines = text.split("\n")
    for idx, line in enumerate(lines):
        p = tf.paragraphs[0] if idx == 0 else tf.add_paragraph()
        p.alignment = align
        p.line_spacing = line_spacing
        run = p.add_run()
        run.text = line
        run.font.name = font_name
        run.font.size = Pt(font_size)
        run.font.bold = bold
        run.font.color.rgb = color
    return tb


def add_header(slide, section_tag: str, title: str, subtitle: str, page_num: int) -> None:
    set_slide_bg(slide, BG_LIGHT)
    # Top thin brand accent bar
    add_rect(slide, Inches(0), Inches(0), SLIDE_W, Inches(0.08), BLUE)
    # Section pill (auto-sized width so longer titles never overflow)
    pill_w = Inches(max(2.35, min(3.4, 0.45 + len(section_tag) * 0.135)))
    add_pill(slide, Inches(0.65), Inches(0.32), pill_w, Inches(0.32), section_tag, BLUE_SOFT, BLUE, 10.5, True)
    # Main title
    add_text(slide, Inches(0.65), Inches(0.70), Inches(11.8), Inches(0.55), title, 25, TEXT_DARK, True)
    # Subtitle
    add_text(slide, Inches(0.65), Inches(1.22), Inches(11.8), Inches(0.38), subtitle, 13, TEXT_MUTED, False)
    # Divider line
    add_rect(slide, Inches(0.65), Inches(1.66), Inches(12.03), Inches(0.02), BORDER_LIGHT)
    # Footer
    add_rect(slide, Inches(0.65), Inches(7.02), Inches(12.03), Inches(0.015), BORDER_LIGHT)
    add_text(
        slide,
        Inches(0.65),
        Inches(7.08),
        Inches(8.0),
        Inches(0.3),
        "SQL + Python 实习进阶课程  |  第 1 课：单表查询核心四件套",
        10.5,
        TEXT_MUTED,
        False,
    )
    add_text(
        slide,
        Inches(11.3),
        Inches(7.08),
        Inches(1.38),
        Inches(0.3),
        f"{page_num:02d} / {TOTAL_SLIDES:02d}",
        10.5,
        BLUE,
        True,
        align=PP_ALIGN.RIGHT,
    )


def add_code_card(
    slide,
    left,
    top,
    width,
    height,
    title: str,
    code_lines: list[tuple[str, str]],
    font_size: float = 13.5,
):
    """Dark mac-style SQL editor card.
    code_lines: list of (keyword_or_prefix, rest) or plain lines with style token:
      ('kw', 'SELECT '), ('plain', 'order_id, amount'), ('comment', '-- 注释')
    Wait: simpler & cleaner — pass list of list of (text, RGBColor, bold) spans per line!
    """
    add_rect(slide, left, top, width, height, CODE_BG, CODE_BORDER, 1.0, rounded=True)
    # Top bar inside card
    add_rect(slide, left, top, width, Inches(0.42), NAVY_DARK, None, 0, rounded=False)
    # Three traffic dots
    dot_y = top + Inches(0.14)
    for i, c in enumerate([RGBColor(0xEF, 0x44, 0x44), RGBColor(0xF5, 0x9E, 0x0B), RGBColor(0x10, 0xB9, 0x81)]):
        dot = slide.shapes.add_shape(MSO_SHAPE.OVAL, left + Inches(0.18 + i * 0.20), dot_y, Inches(0.12), Inches(0.12))
        dot.fill.solid()
        dot.fill.fore_color.rgb = c
        dot.line.fill.background()
        dot.shadow.inherit = False
    add_text(slide, left + Inches(0.88), top + Inches(0.08), width - Inches(1.0), Inches(0.28), title, 10.5, TEXT_MUTED, False, FONT_CODE)

    # Code body
    tb = slide.shapes.add_textbox(left + Inches(0.22), top + Inches(0.52), width - Inches(0.42), height - Inches(0.62))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
    for idx, spans in enumerate(code_lines):
        p = tf.paragraphs[0] if idx == 0 else tf.add_paragraph()
        p.line_spacing = 1.32
        for text, color, is_bold in spans:
            r = p.add_run()
            r.text = text
            r.font.name = FONT_CODE if all(ord(ch) < 128 for ch in text) else FONT_CN
            r.font.size = Pt(font_size)
            r.font.bold = is_bold
            r.font.color.rgb = color


KW = BLUE_LIGHT
STR = RGBColor(0x86, 0xEF, 0xAC)    # Green string
NUM = RGBColor(0xFD, 0xBA, 0x74)    # Orange number
CMT = RGBColor(0x94, 0xA3, 0xB8)    # Slate comment
PLN = RGBColor(0xF1, 0xF5, 0xF9)    # Bright text


def add_styled_table(
    slide,
    left,
    top,
    width,
    height,
    headers: list[str],
    rows: list[list[str]],
    col_widths: list[float] | None = None,
    header_bg: RGBColor = NAVY_DARK,
    font_size: float = 12.0,
    highlight_rows: set[int] | None = None,
):
    n_rows = len(rows) + 1
    n_cols = len(headers)
    table_shape = slide.shapes.add_table(n_rows, n_cols, left, top, width, height)
    tbl = table_shape.table

    if col_widths:
        for i, w in enumerate(col_widths):
            tbl.columns[i].width = Inches(w)

    # Header
    for c_idx, h_text in enumerate(headers):
        cell = tbl.cell(0, c_idx)
        cell.fill.solid()
        cell.fill.fore_color.rgb = header_bg
        cell.vertical_anchor = MSO_ANCHOR.MIDDLE
        p = cell.text_frame.paragraphs[0]
        p.alignment = PP_ALIGN.CENTER
        r = p.add_run()
        r.text = h_text
        r.font.name = FONT_CN
        r.font.size = Pt(font_size)
        r.font.bold = True
        r.font.color.rgb = WHITE

    # Body
    for r_idx, row_data in enumerate(rows):
        is_hl = highlight_rows and (r_idx in highlight_rows)
        bg = BLUE_SOFT if is_hl else (WHITE if r_idx % 2 == 0 else ROW_ALT)
        for c_idx, val in enumerate(row_data):
            cell = tbl.cell(r_idx + 1, c_idx)
            cell.fill.solid()
            cell.fill.fore_color.rgb = bg
            cell.vertical_anchor = MSO_ANCHOR.MIDDLE
            p = cell.text_frame.paragraphs[0]
            p.alignment = PP_ALIGN.CENTER
            r = p.add_run()
            r.text = val
            r.font.name = FONT_CN
            r.font.size = Pt(font_size)
            r.font.bold = bool(is_hl)
            r.font.color.rgb = TEXT_DARK
    return table_shape


# ---------------- Slide Builders ----------------
def build_slide_01_cover(prs: Presentation) -> None:
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    set_slide_bg(slide, NAVY_DARK)

    # Decorative subtle geometric accent on right/top
    add_rect(slide, Inches(0), Inches(0), SLIDE_W, Inches(0.1), BLUE_LIGHT)
    add_rect(slide, Inches(8.6), Inches(0.1), Inches(4.733), Inches(7.4), RGBColor(0x13, 0x20, 0x38))

    # Left Hero Content
    add_pill(slide, Inches(0.75), Inches(1.15), Inches(3.6), Inches(0.42), "SQL + Python 实习进阶课程  ·  第 1 课", RGBColor(0x1E, 0x3A, 0x5F), BLUE_LIGHT, 12.5, True)

    add_text(slide, Inches(0.75), Inches(1.85), Inches(7.4), Inches(1.65), "SQL 零基础入门：\n单表查询核心四件套", 40, WHITE, True, line_spacing=1.18)

    add_text(
        slide,
        Inches(0.75),
        Inches(3.75),
        Inches(7.2),
        Inches(1.0),
        "从 Excel 表格直觉出发，30 分钟掌握 SELECT / FROM / WHERE / ORDER BY，\n写出人生第一条可用于真实业务分析的 SQL 语句。",
        14.2,
        TEXT_LIGHT,
        False,
        line_spacing=1.45,
    )

    # Three info badges at bottom left
    tags = [
        ("面向岗位", "数据分析 / 数据开发实习"),
        ("适用方言", "PostgreSQL / MySQL / SQLite"),
        ("配套实战", "本地 shop.db 可直接运行"),
    ]
    for i, (k, v) in enumerate(tags):
        x = Inches(0.75 + i * 2.52)
        add_rect(slide, x, Inches(5.25), Inches(2.35), Inches(1.05), CODE_BG, CODE_BORDER, 1.0, rounded=True)
        add_text(slide, x + Inches(0.16), Inches(5.38), Inches(2.05), Inches(0.3), k, 11, BLUE_LIGHT, True)
        add_text(slide, x + Inches(0.16), Inches(5.70), Inches(2.05), Inches(0.5), v, 12.5, WHITE, False)

    # Right Hero Preview Terminal
    add_code_card(
        slide,
        Inches(8.25),
        Inches(1.75),
        Inches(4.5),
        Inches(3.85),
        "lesson01_preview.sql",
        [
            [("-- 找出3月已支付高额订单 Top 3", CMT, False)],
            [("SELECT ", KW, True), ("order_id, user_id, amount", PLN, False)],
            [("FROM ", KW, True), ("orders", PLN, False)],
            [("WHERE ", KW, True), ("status = ", PLN, False), ("'paid'", STR, False)],
            [("  AND ", KW, True), ("order_date >= ", PLN, False), ("'2026-03-01'", STR, False)],
            [("  AND ", KW, True), ("amount >= ", PLN, False), ("300", NUM, False)],
            [("ORDER BY ", KW, True), ("amount ", PLN, False), ("DESC", KW, True)],
            [("LIMIT ", KW, True), ("3", NUM, False), (";", PLN, False)],
        ],
        font_size=13.0,
    )
    add_text(
        slide,
        Inches(8.15),
        Inches(5.85),
        Inches(4.7),
        Inches(0.45),
        "看懂上方这 8 行 SQL，就是第 1 课的全部目标！",
        12.5,
        BLUE_LIGHT,
        False,
        align=PP_ALIGN.CENTER,
    )


def build_slide_02_goals(prs: Presentation) -> None:
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_header(slide, "01  课前定位与目标", "零基础完全别慌：今天学完你能做到什么？", "先消除对数据库方言的顾虑，明确第 1 课的 3 个可验证小目标", 2)

    # Left: 3 Learning Goals Cards
    goals = [
        ("01", "建立 SQL 表格直觉", "把抽象的“关系型数据库”直接对应到你熟悉的 Excel 表格与列/行操作，不再死记术语。", BLUE, BLUE_SOFT),
        ("02", "独立写出单表查询", "熟练组合 SELECT / FROM / WHERE / ORDER BY / LIMIT，完成 80% 的日常数据提取需求。", TEAL, TEAL_SOFT),
        ("03", "看懂执行顺序并避坑", "理解数据库真正的执行步骤，彻底避开引号、NULL、运算符优先级等新手高频报错。", AMBER, AMBER_SOFT),
    ]
    for i, (num, title, desc, col, soft) in enumerate(goals):
        y = Inches(1.95 + i * 1.62)
        add_rect(slide, Inches(0.65), y, Inches(6.25), Inches(1.42), WHITE, BORDER_LIGHT, 1.0, rounded=True)
        add_rect(slide, Inches(0.65), y, Inches(0.12), Inches(1.42), col, None, 0, rounded=False)
        add_pill(slide, Inches(0.95), y + Inches(0.22), Inches(0.65), Inches(0.40), num, soft, col, 14, True)
        add_text(slide, Inches(1.75), y + Inches(0.20), Inches(4.9), Inches(0.38), title, 16.5, TEXT_DARK, True)
        add_text(slide, Inches(1.75), y + Inches(0.65), Inches(4.95), Inches(0.68), desc, 13, TEXT_BODY, False)

    # Right: Dialect reassurance card
    add_rect(slide, Inches(7.25), Inches(1.95), Inches(5.43), Inches(4.66), WHITE, BORDER_LIGHT, 1.0, rounded=True)
    add_pill(slide, Inches(7.55), Inches(2.20), Inches(2.5), Inches(0.34), "常见问题解答", PURPLE_SOFT, PURPLE, 11.5, True)
    add_text(slide, Inches(7.55), Inches(2.65), Inches(4.85), Inches(0.75), "之前只听过 PostgreSQL，\n换 MySQL / SQLite 会白学吗？", 18, TEXT_DARK, True)

    add_rect(slide, Inches(7.55), Inches(3.55), Inches(4.83), Inches(1.05), GREEN_SOFT, None, 0, rounded=True)
    add_text(slide, Inches(7.75), Inches(3.68), Inches(4.45), Inches(0.82), "绝对不会！核心标准 SQL 有 90%+ 完全一致。\n学会一套语法，四大数据引擎无缝切换。", 13.5, RGBColor(0x06, 0x5F, 0x46), True)

    dialects = [
        ("PostgreSQL", "功能最全的开源关系库（严谨规范）"),
        ("MySQL", "互联网后端与面试最常用数据库"),
        ("SQLite", "零配置单文件，Python 内置极适合练手"),
        ("Hive / Spark SQL", "大厂数仓海量数据查询，语法相通"),
    ]
    for idx, (name, info) in enumerate(dialects):
        yy = Inches(4.80 + idx * 0.43)
        add_text(slide, Inches(7.55), yy, Inches(1.95), Inches(0.34), f"•  {name}", 11.8, BLUE, True)
        add_text(slide, Inches(9.52), yy, Inches(3.05), Inches(0.34), info, 11.5, TEXT_BODY, False)


def build_slide_03_mental_model(prs: Presentation) -> None:
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_header(slide, "02  核心概念", "用 30 秒看懂数据库：它就是更强大的 Excel", "先认识本课贯穿全程的模拟电商表 orders（已内置在 practice/shop.db）", 3)

    # Top row: 4 mapping cards
    mappings = [
        ("Excel 工作簿", "数据库 (Database)", "如 shop.db，存整个业务数据"),
        ("Sheet 工作表", "数据表 (Table)", "如 users 表、orders 表"),
        ("表格列头", "字段 / 列 (Column)", "如 amount、order_date"),
        ("每一行数据", "记录 / 行 (Row)", "如 101 号订单这条明细"),
    ]
    for i, (ex, sql, note) in enumerate(mappings):
        x = Inches(0.65 + i * 3.06)
        add_rect(slide, x, Inches(1.88), Inches(2.86), Inches(1.45), WHITE, BORDER_LIGHT, 1.0, rounded=True)
        add_text(slide, x + Inches(0.18), Inches(2.00), Inches(2.5), Inches(0.3), ex, 12, TEXT_MUTED, False)
        add_text(slide, x + Inches(0.18), Inches(2.30), Inches(2.5), Inches(0.4), f"➜  {sql}", 14.5, BLUE, True)
        add_text(slide, x + Inches(0.18), Inches(2.78), Inches(2.5), Inches(0.45), note, 12, TEXT_BODY, False)

    # Bottom: Sample orders table
    add_text(slide, Inches(0.65), Inches(3.52), Inches(7.0), Inches(0.36), "本课演练表：orders（电商订单表，共 8 行）", 15, TEXT_DARK, True)
    add_pill(slide, Inches(9.45), Inches(3.52), Inches(3.23), Inches(0.32), "提示：104 号订单是 cancelled（已取消）", AMBER_SOFT, AMBER, 10.5, True)

    headers = ["order_id", "user_id", "category", "amount", "status", "order_date"]
    rows = [
        ["101", "U01", "数码", "800", "paid", "2026-02-15"],
        ["102", "U02", "服饰", "350", "paid", "2026-03-05"],
        ["103", "U01", "服饰", "220", "paid", "2026-03-10"],
        ["104", "U03", "食品", "120", "cancelled", "2026-03-12"],
        ["105", "U02", "数码", "1500", "paid", "2026-03-18"],
        ["106", "U01", "食品", "60", "paid", "2026-03-20"],
        ["107", "U04", "服饰", "480", "paid", "2026-03-25"],
        ["108", "U03", "数码", "990", "paid", "2026-04-02"],
    ]
    add_styled_table(
        slide,
        Inches(0.65),
        Inches(3.96),
        Inches(12.03),
        Inches(2.85),
        headers,
        rows,
        col_widths=[1.7, 1.6, 1.8, 1.7, 2.0, 3.23],
        font_size=12.0,
        highlight_rows={3},
    )


def build_slide_04_four_blocks(prs: Presentation) -> None:
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_header(slide, "03  语法骨架", "单表查询就像搭积木：记住这 4 块固定顺序", "书写顺序永远是 SELECT → FROM → WHERE → ORDER BY → LIMIT", 4)

    blocks = [
        ("积木 1", "SELECT", "必写", BLUE, BLUE_SOFT, "我想看哪几列？", "控制输出结果保留哪些字段。\n可用 * 全选，AS 起别名，DISTINCT 去重。", "SELECT order_id, amount"),
        ("积木 2", "FROM", "必写", TEAL, TEAL_SOFT, "数据在哪张表里？", "告诉数据库去哪张表拿数据。\n单表查询只需写 1 张表名。", "FROM orders"),
        ("积木 3", "WHERE", "可选", AMBER, AMBER_SOFT, "按什么条件筛行？", "像 Excel 的“筛选漏斗”，把不满足条件的记录先过滤掉。", "WHERE status = 'paid'"),
        ("积木 4", "ORDER BY\n+ LIMIT", "可选", PURPLE, PURPLE_SOFT, "怎么排序 & 取几条？", "ASC 升序 / DESC 降序；LIMIT 用来截断，只取 Top-N 条。", "ORDER BY amount DESC\nLIMIT 3"),
    ]

    for i, (step, kw, req, col, soft, q, desc, ex) in enumerate(blocks):
        x = Inches(0.65 + i * 3.06)
        add_rect(slide, x, Inches(1.92), Inches(2.86), Inches(4.78), WHITE, BORDER_LIGHT, 1.0, rounded=True)
        # Header band
        add_rect(slide, x, Inches(1.92), Inches(2.86), Inches(1.18), col, None, 0, rounded=False)
        add_text(slide, x + Inches(0.18), Inches(2.02), Inches(1.2), Inches(0.28), step, 11, WHITE, False)
        add_pill(slide, x + Inches(1.92), Inches(2.00), Inches(0.78), Inches(0.28), req, WHITE, col, 10, True)
        add_text(slide, x + Inches(0.18), Inches(2.36), Inches(2.5), Inches(0.68), kw, 20 if "\n" not in kw else 16.5, WHITE, True, FONT_CODE, line_spacing=1.1)

        add_text(slide, x + Inches(0.18), Inches(3.26), Inches(2.5), Inches(0.4), q, 15, TEXT_DARK, True)
        add_text(slide, x + Inches(0.18), Inches(3.72), Inches(2.5), Inches(1.55), desc, 12.8, TEXT_BODY, False, line_spacing=1.35)

        # Mini code pill at bottom
        add_rect(slide, x + Inches(0.15), Inches(5.65), Inches(2.56), Inches(0.84), CODE_BG, None, 0, rounded=True)
        add_text(slide, x + Inches(0.24), Inches(5.78), Inches(2.38), Inches(0.62), ex, 11.2, BLUE_LIGHT, True, FONT_CODE)


def build_slide_05_select_from(prs: Presentation) -> None:
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_header(slide, "04  积木 1 & 2", "SELECT 与 FROM：精准挑选需要的列", "学会选列、起别名（AS）、去重（DISTINCT），以及实习写 SQL 的第一条好习惯", 5)

    # Left: Key concepts
    items = [
        ("指定列名 vs SELECT *", "只查你真正需要的列，用英文逗号分隔。\n学习调试可用 *，但实习查几十列的大表严禁乱用 *（拖慢速度）。", BLUE),
        ("AS 给列起别名", "让报表结果更易读，例如 amount AS 订单金额、amount * 0.9 AS 折后价。\nAS 可以省略，但写上更清晰规范。", TEAL),
        ("DISTINCT 去除重复值", "放在 SELECT 后面，用来回答“表里有哪些不同的类目或城市？”。", PURPLE),
    ]
    for i, (t, d, c) in enumerate(items):
        y = Inches(1.92 + i * 1.62)
        add_rect(slide, Inches(0.65), y, Inches(5.75), Inches(1.42), WHITE, BORDER_LIGHT, 1.0, rounded=True)
        add_rect(slide, Inches(0.65), y, Inches(0.10), Inches(1.42), c, None, 0)
        add_text(slide, Inches(0.92), y + Inches(0.16), Inches(5.3), Inches(0.36), t, 15.5, TEXT_DARK, True)
        add_text(slide, Inches(0.92), y + Inches(0.56), Inches(5.3), Inches(0.76), d, 12.5, TEXT_BODY, False, line_spacing=1.32)

    # Right top: Code card
    add_code_card(
        slide,
        Inches(6.72),
        Inches(1.92),
        Inches(5.96),
        Inches(2.58),
        "select_examples.sql",
        [
            [("-- 示例 1：选指定列 + 起别名", CMT, False)],
            [("SELECT ", KW, True), ("order_id, user_id, amount ", PLN, False), ("AS ", KW, True), ("订单金额", PLN, False)],
            [("FROM ", KW, True), ("orders;", PLN, False)],
            [("", PLN, False)],
            [("-- 示例 2：查出所有不重复的商品类目", CMT, False)],
            [("SELECT DISTINCT ", KW, True), ("category ", PLN, False), ("FROM ", KW, True), ("orders;", PLN, False)],
        ],
        font_size=13.0,
    )

    # Right bottom: Result preview
    add_text(slide, Inches(6.72), Inches(4.70), Inches(5.96), Inches(0.34), "示例 2 的实际输出结果（自动去重后仅 3 行）：", 13.5, TEXT_DARK, True)
    add_styled_table(
        slide,
        Inches(6.72),
        Inches(5.10),
        Inches(3.2),
        Inches(1.58),
        ["category"],
        [["数码"], ["服饰"], ["食品"]],
        col_widths=[3.2],
        header_bg=TEAL,
        font_size=12.5,
    )
    add_rect(slide, Inches(10.15), Inches(5.10), Inches(2.53), Inches(1.58), BLUE_SOFT, None, 0, rounded=True)
    add_text(slide, Inches(10.32), Inches(5.24), Inches(2.2), Inches(0.32), "💡 语法小贴士", 13, BLUE, True)
    add_text(slide, Inches(10.32), Inches(5.60), Inches(2.2), Inches(0.98), "SQL 关键字不区分大小写，但行业习惯大写关键字、小写表名列名，代码一眼清晰！", 11.8, TEXT_DARK, False, line_spacing=1.3)


def build_slide_06_where(prs: Presentation) -> None:
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_header(slide, "05  积木 3：WHERE", "WHERE 条件筛选：精准留下你想要的行", "掌握 3 条零失误铁律 + 6 类高频运算符，覆盖所有行级过滤场景", 6)

    # Left: 3 Iron Rules
    add_text(slide, Inches(0.65), Inches(1.86), Inches(4.6), Inches(0.36), "先背熟这 3 条 WHERE 铁律", 15.5, TEXT_DARK, True)
    rules = [
        ("铁律 1：字符串与日期用单引号", "status = 'paid'\norder_date >= '2026-03-01'\n数字（如 300）不要加引号！", BLUE),
        ("铁律 2：等于是单个 =", "SQL 判等写单个 =（不是 Python 的 ==）。\n不等于推荐写 <> 或 !=。", TEAL),
        ("铁律 3：判空必须用 IS NULL", "绝对不能写 city = NULL！\n空值代表“未知”，必须用 IS NULL / IS NOT NULL。", RED),
    ]
    for i, (t, d, c) in enumerate(rules):
        y = Inches(2.32 + i * 1.48)
        add_rect(slide, Inches(0.65), y, Inches(4.55), Inches(1.32), WHITE, BORDER_LIGHT, 1.0, rounded=True)
        add_rect(slide, Inches(0.65), y, Inches(0.10), Inches(1.32), c, None, 0)
        add_text(slide, Inches(0.90), y + Inches(0.14), Inches(4.15), Inches(0.32), t, 14, c, True)
        add_text(slide, Inches(0.90), y + Inches(0.50), Inches(4.15), Inches(0.76), d, 12, TEXT_BODY, False, line_spacing=1.28)

    # Right: Operator Reference Table
    add_text(slide, Inches(5.50), Inches(1.86), Inches(7.15), Inches(0.36), "6 类最常用条件运算符速查表", 15.5, TEXT_DARK, True)
    headers = ["运算符", "作用", "实战示例"]
    rows = [
        ["=, <>, >, >=", "大小与相等比较", "amount >= 300"],
        ["AND / OR", "且 / 或（混用必加括号！）", "status='paid' AND amount>200"],
        ["BETWEEN a AND b", "闭区间 [a, b]（含两端）", "amount BETWEEN 100 AND 500"],
        ["IN (...)", "属于集合中的任意一个", "category IN ('数码', '服饰')"],
        ["LIKE", "模糊匹配（%任意串 _单字）", "user_name LIKE '小%'"],
        ["IS (NOT) NULL", "判断字段是否为空值", "city IS NOT NULL"],
    ]
    add_styled_table(
        slide,
        Inches(5.50),
        Inches(2.32),
        Inches(7.18),
        Inches(3.45),
        headers,
        rows,
        col_widths=[1.85, 2.35, 2.98],
        header_bg=NAVY_DARK,
        font_size=12.0,
    )

    # Bottom right tip box
    add_rect(slide, Inches(5.50), Inches(5.88), Inches(7.18), Inches(0.94), AMBER_SOFT, None, 0, rounded=True)
    add_text(
        slide,
        Inches(5.68),
        Inches(5.96),
        Inches(6.85),
        Inches(0.80),
        "⚠️ 高频优先级提醒：AND 优先级高于 OR！混用时务必用括号把 OR 括起来：\nWHERE status = 'paid' AND (category = '数码' OR category = '服饰')",
        11.6,
        RGBColor(0x92, 0x40, 0x0E),
        True,
        line_spacing=1.35,
    )


def build_slide_07_order_limit(prs: Presentation) -> None:
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_header(slide, "06  积木 4：ORDER BY + LIMIT", "排序与取 Top-N：把最重要的数据推到最前面", "结合前 3 块积木，完成一个完整的业务查询并核对真实输出", 7)

    # Top row: 3 concept pills/cards
    cards = [
        ("ASC vs DESC", "ASC 升序（从小到大，默认可省略）\nDESC 降序（从大到小，找 Top-N 必写）", BLUE),
        ("多字段排序", "ORDER BY category ASC, amount DESC\n先按类目排，同类目内部再按金额从高到低排", TEAL),
        ("LIMIT 截断", "LIMIT 3 表示只取排序后的前 3 行\n常与 ORDER BY 搭配求 Top-3 订单", PURPLE),
    ]
    for i, (t, d, c) in enumerate(cards):
        x = Inches(0.65 + i * 4.08)
        add_rect(slide, x, Inches(1.88), Inches(3.88), Inches(1.32), WHITE, BORDER_LIGHT, 1.0, rounded=True)
        add_rect(slide, x, Inches(1.88), Inches(3.88), Inches(0.08), c, None, 0)
        add_text(slide, x + Inches(0.18), Inches(2.06), Inches(3.52), Inches(0.32), t, 14.5, c, True)
        add_text(slide, x + Inches(0.18), Inches(2.42), Inches(3.52), Inches(0.72), d, 12.2, TEXT_BODY, False, line_spacing=1.3)

    # Bottom: Full Demo (SQL on left -> Arrow -> Output table on right)
    add_text(slide, Inches(0.65), Inches(3.40), Inches(12.0), Inches(0.36), "端到端实战：查出 3 月以来已支付且金额 >= 300 的 Top-3 订单", 15, TEXT_DARK, True)

    add_code_card(
        slide,
        Inches(0.65),
        Inches(3.84),
        Inches(5.65),
        Inches(2.90),
        "top3_march_orders.sql",
        [
            [("SELECT ", KW, True), ("order_id, user_id, category, amount", PLN, False)],
            [("FROM ", KW, True), ("orders", PLN, False)],
            [("WHERE ", KW, True), ("status = ", PLN, False), ("'paid'", STR, False)],
            [("  AND ", KW, True), ("order_date >= ", PLN, False), ("'2026-03-01'", STR, False)],
            [("  AND ", KW, True), ("amount >= ", PLN, False), ("300", NUM, False)],
            [("ORDER BY ", KW, True), ("amount ", PLN, False), ("DESC", KW, True)],
            [("LIMIT ", KW, True), ("3", NUM, False), (";", PLN, False)],
        ],
        font_size=13.0,
    )

    # Arrow
    arrow = slide.shapes.add_shape(MSO_SHAPE.RIGHT_ARROW, Inches(6.46), Inches(4.98), Inches(0.55), Inches(0.45))
    arrow.fill.solid()
    arrow.fill.fore_color.rgb = BLUE
    arrow.line.fill.background()
    arrow.shadow.inherit = False

    # Output table
    add_text(slide, Inches(7.18), Inches(3.84), Inches(5.5), Inches(0.34), "实际查询输出（已跳过 2 月的 101 号 & 取消的 104 号）：", 12.5, TEAL, True)
    add_styled_table(
        slide,
        Inches(7.18),
        Inches(4.26),
        Inches(5.50),
        Inches(2.05),
        ["order_id", "user_id", "category", "amount"],
        [
            ["105", "U02", "数码", "1500"],
            ["108", "U03", "数码", "990"],
            ["107", "U04", "服饰", "480"],
        ],
        col_widths=[1.3, 1.3, 1.45, 1.45],
        header_bg=TEAL,
        font_size=13.0,
    )
    add_text(slide, Inches(7.18), Inches(6.42), Inches(5.50), Inches(0.32), "✓ 结果已在本地 practice/shop.db 验证通过", 11.5, GREEN, True)


def build_slide_08_execution_order(prs: Presentation) -> None:
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_header(slide, "07  底层内功（面试高频）", "你写的顺序 ≠ 数据库真正执行的顺序！", "搞懂这张图，你就能秒解 90% 的 SQL 莫名报错", 8)

    # Lane 1: Writing order
    add_text(slide, Inches(0.65), Inches(1.90), Inches(4.0), Inches(0.35), "你写代码时的顺序（语法书写顺序）", 14.5, TEXT_MUTED, True)
    write_steps = ["SELECT", "FROM", "WHERE", "ORDER BY", "LIMIT"]
    for i, s in enumerate(write_steps):
        x = Inches(0.65 + i * 2.48)
        add_rect(slide, x, Inches(2.32), Inches(2.05), Inches(0.68), WHITE, BORDER_LIGHT, 1.2, rounded=True)
        add_text(slide, x, Inches(2.38), Inches(2.05), Inches(0.55), s, 15, TEXT_MUTED, True, FONT_CODE, PP_ALIGN.CENTER, valign=MSO_ANCHOR.MIDDLE)
        if i < len(write_steps) - 1:
            add_text(slide, x + Inches(2.08), Inches(2.42), Inches(0.36), Inches(0.45), "→", 18, TEXT_MUTED, True, align=PP_ALIGN.CENTER)

    # Lane 2: Execution order (Highlighted)
    add_text(slide, Inches(0.65), Inches(3.32), Inches(5.0), Inches(0.35), "数据库引擎真正执行的顺序（逻辑执行顺序）", 15, BLUE, True)
    exec_steps = [
        ("①", "FROM", "先找到整张表", TEAL),
        ("②", "WHERE", "逐行过滤掉不满足条件的", AMBER),
        ("③", "SELECT", "挑出列并计算别名", BLUE),
        ("④", "ORDER BY", "把结果排序", PURPLE),
        ("⑤", "LIMIT", "截取前 N 条返回", NAVY_DARK),
    ]
    for i, (num, kw, desc, col) in enumerate(exec_steps):
        x = Inches(0.65 + i * 2.48)
        add_rect(slide, x, Inches(3.75), Inches(2.12), Inches(1.22), col, None, 0, rounded=True)
        add_text(slide, x + Inches(0.12), Inches(3.84), Inches(1.88), Inches(0.34), f"{num}  {kw}", 15.5, WHITE, True, FONT_CODE, PP_ALIGN.CENTER)
        add_text(slide, x + Inches(0.10), Inches(4.26), Inches(1.92), Inches(0.62), desc, 11.8, WHITE, False, align=PP_ALIGN.CENTER)
        if i < len(exec_steps) - 1:
            add_text(slide, x + Inches(2.14), Inches(4.15), Inches(0.32), Inches(0.45), "➜", 17, col, True, align=PP_ALIGN.CENTER)

    # Bottom Aha Box
    add_rect(slide, Inches(0.65), Inches(5.28), Inches(12.03), Inches(1.48), WHITE, BLUE, 1.5, rounded=True)
    add_pill(slide, Inches(0.90), Inches(5.46), Inches(2.25), Inches(0.34), "面试官爱问：为什么报错？", RED_SOFT, RED, 11.5, True)
    add_text(
        slide,
        Inches(3.32),
        Inches(5.44),
        Inches(9.1),
        Inches(0.38),
        "SELECT amount * 0.9 AS discount_amt FROM orders WHERE discount_amt > 500;  ❌",
        13.5,
        RED,
        True,
        FONT_CODE,
    )
    add_text(
        slide,
        Inches(0.90),
        Inches(5.94),
        Inches(11.55),
        Inches(0.72),
        "原因一秒破案：引擎先跑 ② WHERE，再跑 ③ SELECT！跑到 WHERE 时，别名 discount_amt 还没诞生，当然报错！\n✅ 正确做法：WHERE 写原式 amount * 0.9 > 500；但 ORDER BY 在 SELECT 后执行，可直接写 ORDER BY discount_amt DESC！",
        12.0,
        TEXT_DARK,
        False,
        line_spacing=1.36,
    )


def build_slide_09_pitfalls(prs: Presentation) -> None:
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_header(slide, "08  避坑专场", "新手第 1 课最常踩的 5 个坑（红绿对照）", "提前把这 5 个低级报错拉进黑名单，写 SQL 一次跑通", 9)

    pitfalls = [
        ("1. 用了中文引号或双引号", "WHERE status = ‘paid’", "WHERE status = 'paid'", "SQL 字符串必须用英文单引号"),
        ("2. 把 Python 双等号带进 SQL", "WHERE user_id == 'U01'", "WHERE user_id = 'U01'", "SQL 判等只有一个 = 号"),
        ("3. 用 = NULL 判断空值", "WHERE city = NULL", "WHERE city IS NULL", "任何值与 NULL 比较结果都是未知"),
        ("4. AND 与 OR 混用不加括号", "WHERE status='paid' AND category='数码' OR category='服饰'", "WHERE status='paid' AND (category='数码' OR category='服饰')", "AND 优先级高于 OR，会漏筛 cancelled"),
        ("5. 日期不加单引号", "WHERE order_date > 2026-03-01", "WHERE order_date > '2026-03-01'", "不加引号会被当成减法 2026-3-1=2022！"),
    ]

    # Column labels
    add_text(slide, Inches(0.75), Inches(1.80), Inches(2.8), Inches(0.3), "常见坑点", 12.5, TEXT_MUTED, True)
    add_text(slide, Inches(3.65), Inches(1.80), Inches(3.5), Inches(0.3), "❌ 错误写法", 12.5, RED, True)
    add_text(slide, Inches(7.30), Inches(1.80), Inches(3.6), Inches(0.3), "✅ 正确写法", 12.5, GREEN, True)
    add_text(slide, Inches(11.00), Inches(1.80), Inches(1.7), Inches(0.3), "原因一句话", 12.5, TEXT_MUTED, True)

    for i, (name, bad, good, why) in enumerate(pitfalls):
        y = Inches(2.18 + i * 0.93)
        add_rect(slide, Inches(0.65), y, Inches(12.03), Inches(0.82), WHITE, BORDER_LIGHT, 1.0, rounded=True)
        add_text(slide, Inches(0.80), y + Inches(0.18), Inches(2.75), Inches(0.48), name, 12.5, TEXT_DARK, True, valign=MSO_ANCHOR.MIDDLE)

        add_rect(slide, Inches(3.60), y + Inches(0.12), Inches(3.52), Inches(0.58), RED_SOFT, None, 0, rounded=True)
        add_text(slide, Inches(3.70), y + Inches(0.14), Inches(3.32), Inches(0.54), bad, 10.5, RED, True, FONT_CODE, valign=MSO_ANCHOR.MIDDLE)

        add_rect(slide, Inches(7.24), y + Inches(0.12), Inches(3.64), Inches(0.58), GREEN_SOFT, None, 0, rounded=True)
        add_text(slide, Inches(7.34), y + Inches(0.14), Inches(3.44), Inches(0.54), good, 10.5, RGBColor(0x06, 0x5F, 0x46), True, FONT_CODE, valign=MSO_ANCHOR.MIDDLE)

        add_text(slide, Inches(10.98), y + Inches(0.10), Inches(1.62), Inches(0.62), why, 10.8, TEXT_BODY, False, valign=MSO_ANCHOR.MIDDLE)


def build_slide_10_case_walkthrough(prs: Presentation) -> None:
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_header(slide, "09  思维演练", "拿到中文业务需求，如何 4 步“翻译”成 SQL？", "不要从头憋代码，按「找表 → 拆条件 → 挑列 → 排序截断」四步流水线思考", 10)

    # Top requirement banner
    add_rect(slide, Inches(0.65), Inches(1.88), Inches(12.03), Inches(0.84), BLUE_SOFT, BLUE, 1.0, rounded=True)
    add_text(
        slide,
        Inches(0.88),
        Inches(2.00),
        Inches(11.6),
        Inches(0.62),
        "📋 业务需求：在 orders 表中，查出 2026 年 3 月份已支付、且属于「数码」或「服饰」类目的订单，只看订单号、类目、金额和日期，按金额从高到低取前 2 笔。",
        13.5,
        NAVY_DARK,
        True,
        line_spacing=1.32,
    )

    # Left: 4 steps breakdown
    steps = [
        ("Step 1 找表", "FROM orders", "数据全部在订单表里"),
        ("Step 2 拆条件", "status='paid' + 3月区间 + IN('数码','服饰')", "3 个过滤条件用 AND 连接"),
        ("Step 3 选列", "SELECT order_id, category, amount, order_date", "严格只取业务要的 4 列"),
        ("Step 4 排与截", "ORDER BY amount DESC LIMIT 2", "降序排完取前 2 条"),
    ]
    for i, (st, code, note) in enumerate(steps):
        y = Inches(2.96 + i * 0.96)
        add_rect(slide, Inches(0.65), y, Inches(5.85), Inches(0.84), WHITE, BORDER_LIGHT, 1.0, rounded=True)
        add_pill(slide, Inches(0.82), y + Inches(0.22), Inches(1.30), Inches(0.38), st, BLUE_SOFT, BLUE, 11.5, True)
        add_text(slide, Inches(2.26), y + Inches(0.10), Inches(4.12), Inches(0.34), code, 11.5, TEXT_DARK, True, FONT_CODE)
        add_text(slide, Inches(2.26), y + Inches(0.46), Inches(4.12), Inches(0.30), note, 11.5, TEXT_MUTED, False)

    # Right: Synthesized SQL + Result
    add_code_card(
        slide,
        Inches(6.78),
        Inches(2.96),
        Inches(5.90),
        Inches(2.58),
        "case_walkthrough.sql",
        [
            [("SELECT ", KW, True), ("order_id, category, amount, order_date", PLN, False)],
            [("FROM ", KW, True), ("orders", PLN, False)],
            [("WHERE ", KW, True), ("status = ", PLN, False), ("'paid'", STR, False)],
            [("  AND ", KW, True), ("order_date ", PLN, False), ("BETWEEN ", KW, True), ("'2026-03-01'", STR, False), (" AND ", KW, True), ("'2026-03-31'", STR, False)],
            [("  AND ", KW, True), ("category ", PLN, False), ("IN ", KW, True), ("(", PLN, False), ("'数码'", STR, False), (", ", PLN, False), ("'服饰'", STR, False), (")", PLN, False)],
            [("ORDER BY ", KW, True), ("amount ", PLN, False), ("DESC ", KW, True), ("LIMIT ", KW, True), ("2", NUM, False), (";", PLN, False)],
        ],
        font_size=12.0,
    )

    add_styled_table(
        slide,
        Inches(6.78),
        Inches(5.70),
        Inches(5.90),
        Inches(1.12),
        ["order_id", "category", "amount", "order_date"],
        [
            ["105", "数码", "1500", "2026-03-18"],
            ["107", "服饰", "480", "2026-03-25"],
        ],
        col_widths=[1.3, 1.3, 1.3, 2.0],
        header_bg=TEAL,
        font_size=12.0,
    )


def build_slide_11_exercises(prs: Presentation) -> None:
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_header(slide, "10  随堂闯关", "马上动手！3 道分级练习检验第 1 课掌握度", "请直接在终端用本地 shop.db 跑通这 3 题，或者把你的 SQL 发给我逐行点评", 11)

    exercises = [
        (
            "⭐ 关卡 1（热身）",
            BLUE,
            BLUE_SOFT,
            "筛选目标城市用户",
            "从 users 表中，查出所有所在城市是「上海」或「北京」的用户，只显示 user_name 和 register_date 两列，按注册日期从早到晚排序。",
            "提示：使用 IN (...) 与 ORDER BY ... ASC",
        ),
        (
            "⭐⭐ 关卡 2（进阶）",
            TEAL,
            TEAL_SOFT,
            "寻找大客户的最高一笔单",
            "从 orders 表查出用户 'U01' 的所有已支付（paid）订单，按金额从高到低排序，只取出金额最高的那 1 笔（显示全部列）。",
            "提示：WHERE 用 AND 组合条件 + LIMIT 1",
        ),
        (
            "⭐⭐⭐ 关卡 3（挑战）",
            PURPLE,
            PURPLE_SOFT,
            "计算 9 折后金额并筛选",
            "从 orders 表查出所有已支付订单的 order_id、原价 amount 及 9 折价（别名 discounted_price），只保留折后价 >= 400 的订单，按折后价降序排。",
            "提示：回忆第 8 页执行顺序！WHERE 写原式",
        ),
    ]

    for i, (badge, col, soft, title, body, hint) in enumerate(exercises):
        x = Inches(0.65 + i * 4.08)
        add_rect(slide, x, Inches(1.92), Inches(3.88), Inches(3.82), WHITE, BORDER_LIGHT, 1.0, rounded=True)
        add_rect(slide, x, Inches(1.92), Inches(3.88), Inches(0.10), col, None, 0)
        add_pill(slide, x + Inches(0.20), Inches(2.18), Inches(2.22), Inches(0.34), badge, soft, col, 11.2, True)
        add_text(slide, x + Inches(0.20), Inches(2.66), Inches(3.48), Inches(0.42), title, 16, TEXT_DARK, True)
        add_text(slide, x + Inches(0.20), Inches(3.16), Inches(3.48), Inches(1.75), body, 13, TEXT_BODY, False, line_spacing=1.38)
        add_rect(slide, x + Inches(0.20), Inches(5.00), Inches(3.48), Inches(0.56), ROW_ALT, None, 0, rounded=True)
        add_text(slide, x + Inches(0.30), Inches(5.08), Inches(3.28), Inches(0.42), hint, 11, col, True, valign=MSO_ANCHOR.MIDDLE)

    # Bottom sandbox command bar
    add_rect(slide, Inches(0.65), Inches(5.96), Inches(12.03), Inches(0.84), CODE_BG, CODE_BORDER, 1.0, rounded=True)
    add_text(slide, Inches(0.88), Inches(6.05), Inches(3.2), Inches(0.28), "💻 本地沙盒运行测试命令：", 11.5, BLUE_LIGHT, True)
    add_text(
        slide,
        Inches(0.88),
        Inches(6.35),
        Inches(11.6),
        Inches(0.36),
        'python practice/practice_sql.py "SELECT user_name, register_date FROM users WHERE city IN (\'上海\', \'北京\')"',
        12.0,
        STR,
        False,
        FONT_CODE,
    )


def build_slide_12_summary(prs: Presentation) -> None:
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    set_slide_bg(slide, NAVY_DARK)
    add_rect(slide, Inches(0), Inches(0), SLIDE_W, Inches(0.1), BLUE_LIGHT)

    add_pill(slide, Inches(0.70), Inches(0.58), Inches(2.4), Inches(0.36), "第 1 课  知识速查卡", RGBColor(0x1E, 0x3A, 0x5F), BLUE_LIGHT, 12, True)
    add_text(slide, Inches(0.70), Inches(1.06), Inches(11.5), Inches(0.55), "今天你已经迈过 SQL 零基础的第一关！", 28, WHITE, True)

    # Left: Cheat Sheet Card
    add_rect(slide, Inches(0.70), Inches(1.88), Inches(6.55), Inches(4.78), CODE_BG, CODE_BORDER, 1.0, rounded=True)
    add_text(slide, Inches(0.98), Inches(2.10), Inches(6.0), Inches(0.38), "📌 第 1 课核心口诀速查", 16.5, BLUE_LIGHT, True)

    cheats = [
        ("书写骨架", "SELECT 列  →  FROM 表  →  WHERE 条件  →  ORDER BY 排  →  LIMIT 截"),
        ("执行顺序", "FROM  →  WHERE  →  SELECT  →  ORDER BY  →  LIMIT（WHERE 不能用别名）"),
        ("三大铁律", "字符串/日期单引号 ' '  |  等于用单个 =  |  判空用 IS NULL"),
        ("高频词库", "DISTINCT 去重  |  AS 别名  |  IN / BETWEEN / LIKE  |  DESC 降序"),
    ]
    for idx, (k, v) in enumerate(cheats):
        yy = Inches(2.68 + idx * 0.94)
        add_pill(slide, Inches(0.98), yy, Inches(1.25), Inches(0.34), k, RGBColor(0x0E, 0x74, 0x90), WHITE, 11, True)
        add_text(slide, Inches(2.38), yy - Inches(0.02), Inches(4.68), Inches(0.72), v, 12.8, TEXT_LIGHT, False, line_spacing=1.32)

    # Right: Next Lesson Preview
    add_rect(slide, Inches(7.58), Inches(1.88), Inches(5.05), Inches(4.78), RGBColor(0x13, 0x20, 0x38), BLUE, 1.2, rounded=True)
    add_pill(slide, Inches(7.86), Inches(2.12), Inches(1.75), Inches(0.34), "下节预告 · 第 2 课", TEAL, WHITE, 11.5, True)
    add_text(slide, Inches(7.86), Inches(2.60), Inches(4.5), Inches(0.85), "聚合统计与分组：\nGROUP BY & HAVING", 22, WHITE, True, line_spacing=1.2)
    add_text(
        slide,
        Inches(7.86),
        Inches(3.52),
        Inches(4.5),
        Inches(2.05),
        "学会单行查询后，下一课立刻升级到业务分析最常用的“汇总报表”能力：\n• 算总销售额、下单人数 (COUNT DISTINCT)、客单价\n• 按用户 / 类目分组统计（GROUP BY）\n• 彻底搞懂面试必考：WHERE 与 HAVING 的区别",
        12.2,
        TEXT_LIGHT,
        False,
        line_spacing=1.42,
    )
    add_rect(slide, Inches(7.86), Inches(5.78), Inches(4.50), Inches(0.64), BLUE, None, 0, rounded=True)
    add_text(slide, Inches(7.86), Inches(5.86), Inches(4.50), Inches(0.46), "👉 对应阅读：01_sql_basics.md 第 2 课", 13.5, WHITE, True, align=PP_ALIGN.CENTER, valign=MSO_ANCHOR.MIDDLE)

    # Footer
    add_text(slide, Inches(0.70), Inches(6.98), Inches(8.0), Inches(0.3), "SQL + Python 算法实习通关教程  |  坚持手敲，2-3 个月拿下理想实习 Offer", 10.5, TEXT_MUTED, False)
    add_text(slide, Inches(11.2), Inches(6.98), Inches(1.43), Inches(0.3), f"12 / {TOTAL_SLIDES:02d}", 10.5, BLUE_LIGHT, True, align=PP_ALIGN.RIGHT)


def main() -> None:
    prs = Presentation()
    prs.slide_width = SLIDE_W
    prs.slide_height = SLIDE_H

    build_slide_01_cover(prs)
    build_slide_02_goals(prs)
    build_slide_03_mental_model(prs)
    build_slide_04_four_blocks(prs)
    build_slide_05_select_from(prs)
    build_slide_06_where(prs)
    build_slide_07_order_limit(prs)
    build_slide_08_execution_order(prs)
    build_slide_09_pitfalls(prs)
    build_slide_10_case_walkthrough(prs)
    build_slide_11_exercises(prs)
    build_slide_12_summary(prs)

    out_path = Path(__file__).resolve().parent / "Lesson01_SQL_Basics.pptx"
    prs.save(out_path)
    print(f"[OK] PPT 已生成：{out_path}（共 {len(prs.slides)} 页）")


if __name__ == "__main__":
    main()
