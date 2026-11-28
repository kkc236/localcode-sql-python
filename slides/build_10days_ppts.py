"""生成完整 10 天《SQL + Python 算法实习进阶营》Day 2 ~ Day 10 教学 PPT（每课 8 页，极简清晰无溢出排版）。"""

from __future__ import annotations

from pathlib import Path
import shutil
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.util import Inches, Pt

SLIDES_DIR = Path(__file__).resolve().parent

# ---------------- Refined Calm Editorial Palette ----------------
INK = RGBColor(0x18, 0x18, 0x1B)          # Deep charcoal
INK_SUB = RGBColor(0x52, 0x52, 0x5B)      # Warm stone gray
INK_MUTE = RGBColor(0x71, 0x71, 0x7A)
BG_PAPER = RGBColor(0xF9, 0xF9, 0xF7)     # Calm alabaster paper
WHITE = RGBColor(0xFF, 0xFF, 0xFF)
LINE = RGBColor(0xE4, 0xE4, 0xE7)
ROW_ALT = RGBColor(0xF4, 0xF4, 0xF5)

NAVY = RGBColor(0x11, 0x18, 0x27)
CODE_BG = RGBColor(0x18, 0x18, 0x20)
CODE_TOP = RGBColor(0x10, 0x10, 0x16)

ACCENT = RGBColor(0x0F, 0x17, 0x2A)       # Minimal ink accent
BLUE = RGBColor(0x03, 0x69, 0xA1)
BLUE_SOFT = RGBColor(0xE0, 0xF2, 0xFE)
TEAL = RGBColor(0x0F, 0x76, 0x6E)
TEAL_SOFT = RGBColor(0xCC, 0xFB, 0xF1)
AMBER = RGBColor(0xB4, 0x53, 0x09)
AMBER_SOFT = RGBColor(0xFE, 0xF3, 0xC7)
ROSE = RGBColor(0xBE, 0x12, 0x3C)
ROSE_SOFT = RGBColor(0xFF, 0xE4, 0xE6)
GREEN = RGBColor(0x15, 0x80, 0x3D)
GREEN_SOFT = RGBColor(0xDC, 0xFC, 0xE7)

TOK_KW = RGBColor(0x7D, 0xD3, 0xFC)
TOK_STR = RGBColor(0x86, 0xEF, 0xAC)
TOK_CMT = RGBColor(0x94, 0xA3, 0xB8)
TOK_PLN = RGBColor(0xF4, 0xF4, 0xF5)

FONT_CN = "Microsoft YaHei"
FONT_CODE = "Consolas"
W = Inches(13.333)
H = Inches(7.5)


def bg(slide, color: RGBColor):
    f = slide.background.fill
    f.solid()
    f.fore_color.rgb = color


def rect(slide, l, t, w, h, fill, border=None, bpt=1.0, rounded=False):
    st = MSO_SHAPE.ROUNDED_RECTANGLE if rounded else MSO_SHAPE.RECTANGLE
    sh = slide.shapes.add_shape(st, l, t, w, h)
    if rounded:
        try:
            sh.adjustments[0] = 0.05
        except Exception:
            pass
    sh.fill.solid()
    sh.fill.fore_color.rgb = fill
    if border:
        sh.line.color.rgb = border
        sh.line.width = Pt(bpt)
    else:
        sh.line.fill.background()
    sh.shadow.inherit = False
    return sh


def pill(slide, l, t, w, h, text, fill, fg, size=10.5):
    sh = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, l, t, w, h)
    try:
        sh.adjustments[0] = 0.5
    except Exception:
        pass
    sh.fill.solid()
    sh.fill.fore_color.rgb = fill
    sh.line.fill.background()
    sh.shadow.inherit = False
    tf = sh.text_frame
    tf.word_wrap = False
    tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    tf.margin_left = tf.margin_right = Inches(0.08)
    tf.margin_top = tf.margin_bottom = 0
    p = tf.paragraphs[0]
    p.alignment = PP_ALIGN.CENTER
    r = p.add_run()
    r.text = text
    r.font.name = FONT_CN
    r.font.size = Pt(size)
    r.font.bold = True
    r.font.color.rgb = fg
    return sh


def txt(slide, l, t, w, h, text, size=13.5, color=INK, bold=False, font=FONT_CN, align=PP_ALIGN.LEFT, ls=1.32, valign=MSO_ANCHOR.TOP):
    tb = slide.shapes.add_textbox(l, t, w, h)
    tf = tb.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = valign
    tf.margin_left = tf.margin_right = Inches(0.02)
    tf.margin_top = tf.margin_bottom = Inches(0.02)
    for i, line in enumerate(text.split("\n")):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = align
        p.line_spacing = ls
        r = p.add_run()
        r.text = line
        r.font.name = font
        r.font.size = Pt(size)
        r.font.bold = bold
        r.font.color.rgb = color
    return tb


def header(slide, day_tag: str, course_title: str, title: str, subtitle: str, page: int, total: int):
    bg(slide, BG_PAPER)
    rect(slide, Inches(0), Inches(0), W, Inches(0.06), INK)
    pw = Inches(max(2.1, min(3.6, 0.5 + len(day_tag) * 0.13)))
    pill(slide, Inches(0.68), Inches(0.32), pw, Inches(0.30), day_tag, BLUE_SOFT, BLUE, 10.5)
    txt(slide, Inches(0.68), Inches(0.70), Inches(11.9), Inches(0.52), title, 24, INK, True)
    txt(slide, Inches(0.68), Inches(1.22), Inches(11.9), Inches(0.36), subtitle, 12.5, INK_MUTE, False)
    rect(slide, Inches(0.68), Inches(1.64), Inches(11.97), Inches(0.015), LINE)
    rect(slide, Inches(0.68), Inches(7.00), Inches(11.97), Inches(0.015), LINE)
    txt(slide, Inches(0.68), Inches(7.06), Inches(9.5), Inches(0.28), f"10 天 SQL + Python 实习进阶营  |  {course_title}", 10, INK_MUTE)
    txt(slide, Inches(11.4), Inches(7.06), Inches(1.25), Inches(0.28), f"{page:02d} / {total:02d}", 10, INK, True, align=PP_ALIGN.RIGHT)


def code_box(slide, l, t, w, h, filename: str, code: str, size=12.2):
    rect(slide, l, t, w, h, CODE_BG, RGBColor(0x2E, 0x2E, 0x3A), 1.0, rounded=True)
    rect(slide, l, t, w, Inches(0.38), CODE_TOP)
    txt(slide, l + Inches(0.18), t + Inches(0.07), w - Inches(0.36), Inches(0.24), filename, 10, TOK_CMT, False, FONT_CODE)
    tb = slide.shapes.add_textbox(l + Inches(0.20), t + Inches(0.46), w - Inches(0.38), h - Inches(0.54))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
    for idx, line in enumerate(code.strip("\n").split("\n")):
        p = tf.paragraphs[0] if idx == 0 else tf.add_paragraph()
        p.line_spacing = 1.32
        stripped = line.lstrip()
        is_cmt = stripped.startswith("--") or stripped.startswith("#")
        r = p.add_run()
        r.text = line
        r.font.name = FONT_CODE if all(ord(c) < 128 for c in line) else FONT_CN
        r.font.size = Pt(size)
        r.font.color.rgb = TOK_CMT if is_cmt else TOK_PLN


def table(slide, l, t, w, h, headers, rows, widths=None, head_bg=INK, size=11.5):
    sh = slide.shapes.add_table(len(rows) + 1, len(headers), l, t, w, h)
    tbl = sh.table
    if widths:
        for i, cw in enumerate(widths):
            tbl.columns[i].width = Inches(cw)
    for ci, htxt in enumerate(headers):
        c = tbl.cell(0, ci)
        c.fill.solid()
        c.fill.fore_color.rgb = head_bg
        c.vertical_anchor = MSO_ANCHOR.MIDDLE
        p = c.text_frame.paragraphs[0]
        p.alignment = PP_ALIGN.CENTER
        r = p.add_run()
        r.text = htxt
        r.font.name = FONT_CN
        r.font.size = Pt(size)
        r.font.bold = True
        r.font.color.rgb = WHITE
    for ri, row in enumerate(rows):
        fill_c = WHITE if ri % 2 == 0 else ROW_ALT
        for ci, val in enumerate(row):
            c = tbl.cell(ri + 1, ci)
            c.fill.solid()
            c.fill.fore_color.rgb = fill_c
            c.vertical_anchor = MSO_ANCHOR.MIDDLE
            p = c.text_frame.paragraphs[0]
            p.alignment = PP_ALIGN.CENTER
            r = p.add_run()
            r.text = str(val)
            r.font.name = FONT_CN
            r.font.size = Pt(size)
            r.font.color.rgb = INK
    return sh


# ---------------- Reusable Clean Slide Templates ----------------
def slide_cover(prs, day_num: int, title: str, subtitle: str, goals: list[str], preview_name: str, preview_code: str):
    s = prs.slides.add_slide(prs.slide_layouts[6])
    bg(s, NAVY)
    rect(s, Inches(0), Inches(0), W, Inches(0.08), TOK_KW)
    pill(s, Inches(0.75), Inches(0.95), Inches(2.9), Inches(0.36), f"10 天实习进阶营  ·  DAY {day_num:02d}", RGBColor(0x1E, 0x29, 0x3B), TOK_KW, 11.5)
    txt(s, Inches(0.75), Inches(1.52), Inches(6.9), Inches(1.55), title, 34, WHITE, True, ls=1.2)
    txt(s, Inches(0.75), Inches(3.25), Inches(6.8), Inches(0.85), subtitle, 14, RGBColor(0xCB, 0xD5, 0xE1), False, ls=1.45)

    for idx, g in enumerate(goals[:3]):
        y = Inches(4.40 + idx * 0.78)
        rect(s, Inches(0.75), y, Inches(6.65), Inches(0.62), RGBColor(0x1E, 0x29, 0x3B), RGBColor(0x33, 0x41, 0x55), 1.0, rounded=True)
        txt(s, Inches(0.95), y + Inches(0.14), Inches(6.25), Inches(0.36), f"0{idx + 1}   {g}", 12.5, WHITE, False)

    code_box(s, Inches(7.85), Inches(1.45), Inches(4.8), Inches(4.75), preview_name, preview_code, size=11.8)
    txt(s, Inches(7.85), Inches(6.42), Inches(4.8), Inches(0.36), "学完本课后，直接在 App 内切到「实战练习」趁热打铁", 11.5, TOK_KW, False, align=PP_ALIGN.CENTER)


def slide_cards(prs, day_tag, course, title, subtitle, page, total, cards: list[tuple[str, str, str, RGBColor]]):
    s = prs.slides.add_slide(prs.slide_layouts[6])
    header(s, day_tag, course, title, subtitle, page, total)
    n = len(cards)
    gap = 0.25
    cw = (11.97 - gap * (n - 1)) / n
    for i, (badge, h, body, col) in enumerate(cards):
        x = Inches(0.68 + i * (cw + gap))
        rect(s, x, Inches(1.92), Inches(cw), Inches(4.72), WHITE, LINE, 1.0, rounded=True)
        rect(s, x, Inches(1.92), Inches(cw), Inches(0.08), col)
        pill(s, x + Inches(0.20), Inches(2.22), Inches(min(cw - 0.4, 2.0)), Inches(0.32), badge, ROW_ALT, col, 10.5)
        txt(s, x + Inches(0.20), Inches(2.70), Inches(cw - 0.40), Inches(0.55), h, 16.5, INK, True, ls=1.2)
        txt(s, x + Inches(0.20), Inches(3.38), Inches(cw - 0.40), Inches(3.05), body, 12.8, INK_SUB, False, ls=1.42)


def slide_split_code(prs, day_tag, course, title, subtitle, page, total, bullets: list[tuple[str, str]], filename: str, code: str, takeaway: str):
    s = prs.slides.add_slide(prs.slide_layouts[6])
    header(s, day_tag, course, title, subtitle, page, total)
    for i, (bh, bd) in enumerate(bullets[:3]):
        y = Inches(1.92 + i * 1.56)
        rect(s, Inches(0.68), y, Inches(5.35), Inches(1.38), WHITE, LINE, 1.0, rounded=True)
        rect(s, Inches(0.68), y, Inches(0.08), Inches(1.38), BLUE if i % 2 == 0 else TEAL)
        txt(s, Inches(0.92), y + Inches(0.14), Inches(4.92), Inches(0.36), bh, 14.5, INK, True)
        txt(s, Inches(0.92), y + Inches(0.54), Inches(4.92), Inches(0.74), bd, 12.2, INK_SUB, False, ls=1.35)

    code_box(s, Inches(6.32), Inches(1.92), Inches(6.33), Inches(3.75), filename, code, size=12.0)
    rect(s, Inches(6.32), Inches(5.86), Inches(6.33), Inches(0.84), BLUE_SOFT, None, 0, rounded=True)
    txt(s, Inches(6.52), Inches(5.96), Inches(5.95), Inches(0.66), takeaway, 12.0, BLUE, True, ls=1.32, valign=MSO_ANCHOR.MIDDLE)


def slide_table_and_code(prs, day_tag, course, title, subtitle, page, total, tbl_title, headers, rows, widths, filename, code):
    s = prs.slides.add_slide(prs.slide_layouts[6])
    header(s, day_tag, course, title, subtitle, page, total)
    txt(s, Inches(0.68), Inches(1.86), Inches(11.9), Inches(0.34), tbl_title, 14, INK, True)
    tbl_h = min(2.05, 0.52 + len(rows) * 0.44)
    table(s, Inches(0.68), Inches(2.24), Inches(11.97), Inches(tbl_h), headers, rows, widths=widths, size=11.5)
    code_top = 2.24 + tbl_h + 0.22
    code_h = 6.78 - code_top
    n_lines = len(code.strip("\n").split("\n"))
    c_size = 11.2 if n_lines >= 8 else 12.0
    code_box(s, Inches(0.68), Inches(code_top), Inches(11.97), Inches(code_h), filename, code, size=c_size)


def slide_compare(prs, day_tag, course, title, subtitle, page, total, rows: list[tuple[str, str, str, str]]):
    s = prs.slides.add_slide(prs.slide_layouts[6])
    header(s, day_tag, course, title, subtitle, page, total)
    txt(s, Inches(0.75), Inches(1.82), Inches(2.6), Inches(0.3), "高频场景 / 易错点", 12, INK_MUTE, True)
    txt(s, Inches(3.50), Inches(1.82), Inches(3.8), Inches(0.3), "错误写法 / 慢思路", 12, ROSE, True)
    txt(s, Inches(7.50), Inches(1.82), Inches(3.8), Inches(0.3), "正确写法 / 最优思路", 12, GREEN, True)
    txt(s, Inches(11.45), Inches(1.82), Inches(1.2), Inches(0.3), "核心原因", 12, INK_MUTE, True)

    row_h = min(1.08, 4.4 / max(1, len(rows)))
    for i, (k, bad, good, why) in enumerate(rows):
        y = Inches(2.18 + i * (row_h + 0.12))
        rect(s, Inches(0.68), y, Inches(11.97), Inches(row_h), WHITE, LINE, 1.0, rounded=True)
        txt(s, Inches(0.84), y + Inches(0.10), Inches(2.55), Inches(row_h - 0.2), k, 12.2, INK, True, valign=MSO_ANCHOR.MIDDLE)
        rect(s, Inches(3.45), y + Inches(0.12), Inches(3.85), Inches(row_h - 0.24), ROSE_SOFT, None, 0, rounded=True)
        txt(s, Inches(3.56), y + Inches(0.14), Inches(3.63), Inches(row_h - 0.28), bad, 10.8, ROSE, True, FONT_CODE, valign=MSO_ANCHOR.MIDDLE)
        rect(s, Inches(7.44), y + Inches(0.12), Inches(3.85), Inches(row_h - 0.24), GREEN_SOFT, None, 0, rounded=True)
        txt(s, Inches(7.55), y + Inches(0.14), Inches(3.63), Inches(row_h - 0.28), good, 10.8, GREEN, True, FONT_CODE, valign=MSO_ANCHOR.MIDDLE)
        txt(s, Inches(11.40), y + Inches(0.10), Inches(1.18), Inches(row_h - 0.2), why, 10.5, INK_SUB, False, valign=MSO_ANCHOR.MIDDLE)


def slide_closing(prs, day_num: int, title: str, recap: list[tuple[str, str]], practice_list: list[str], next_preview: str):
    s = prs.slides.add_slide(prs.slide_layouts[6])
    bg(s, NAVY)
    rect(s, Inches(0), Inches(0), W, Inches(0.08), TOK_KW)
    pill(s, Inches(0.70), Inches(0.55), Inches(2.4), Inches(0.34), f"DAY {day_num:02d}  复盘与实战", RGBColor(0x1E, 0x29, 0x3B), TOK_KW, 11)
    txt(s, Inches(0.70), Inches(1.02), Inches(11.8), Inches(0.52), title, 26, WHITE, True)

    rect(s, Inches(0.70), Inches(1.82), Inches(6.25), Inches(4.85), CODE_BG, RGBColor(0x33, 0x41, 0x55), 1.0, rounded=True)
    txt(s, Inches(0.96), Inches(2.04), Inches(5.7), Inches(0.36), "本课核心记忆点", 15.5, TOK_KW, True)
    for i, (k, v) in enumerate(recap[:4]):
        y = Inches(2.60 + i * 0.96)
        pill(s, Inches(0.96), y, Inches(1.38), Inches(0.32), k, BLUE, WHITE, 10.5)
        txt(s, Inches(2.48), y - Inches(0.02), Inches(4.25), Inches(0.78), v, 12.2, TOK_PLN, False, ls=1.32)

    rect(s, Inches(7.25), Inches(1.82), Inches(5.38), Inches(4.85), RGBColor(0x15, 0x1F, 0x32), TOK_KW, 1.0, rounded=True)
    txt(s, Inches(7.52), Inches(2.04), Inches(4.85), Inches(0.36), f"马上在 LocalCode 完成 Day {day_num} 配套练习", 15, TOK_STR, True)
    for i, item in enumerate(practice_list[:4]):
        y = Inches(2.60 + i * 0.68)
        rect(s, Inches(7.52), y, Inches(4.84), Inches(0.54), CODE_BG, RGBColor(0x33, 0x41, 0x55), 1.0, rounded=True)
        txt(s, Inches(7.70), y + Inches(0.11), Inches(4.50), Inches(0.34), item, 12.0, WHITE, False)

    rect(s, Inches(7.52), Inches(5.65), Inches(4.84), Inches(0.76), RGBColor(0x1E, 0x3A, 0x5F), None, 0, rounded=True)
    txt(s, Inches(7.70), Inches(5.76), Inches(4.50), Inches(0.56), f"下节预告：{next_preview}", 12.0, TOK_KW, True, valign=MSO_ANCHOR.MIDDLE)


# ---------------- Build Each Day (Day 2 ~ Day 10) ----------------
def build_day02() -> Path:
    prs = Presentation()
    prs.slide_width, prs.slide_height = W, H
    c = "Day 2 · SQL 聚合统计与分组"
    T = 7
    slide_cover(prs, 2, "SQL 聚合统计与分组：\nGROUP BY & HAVING", "学会把明细流水折叠成老板和面试官最爱看的「汇总报表」", [
        "掌握五大聚合函数与 COUNT(DISTINCT) 精准去重统计",
        "建立 GROUP BY“按组折叠”直觉与 SELECT 黄金法则",
        "彻底分清面试高频考点：WHERE 与 HAVING 的本质差异",
    ], "day02_preview.sql", """-- 找出已支付总消费 > 1000 的高价值用户
SELECT
    user_id,
    COUNT(*)    AS order_cnt,
    SUM(amount) AS total_amount
FROM orders
WHERE status = 'paid'
GROUP BY user_id
HAVING SUM(amount) > 1000
ORDER BY total_amount DESC;""")

    slide_table_and_code(prs, "DAY 02 · 聚合五件套", c, "整表汇总：5 个必须刻进肌肉记忆的聚合函数", "聚合函数自动忽略 NULL（只有 COUNT(*) 计算全部行）", 2, T,
        "五大聚合函数速查", ["函数", "含义", "常见业务指标", "NULL 处理"], [
            ["COUNT(*)", "统计总行数", "总订单量、总曝光次数", "包含 NULL 行"],
            ["COUNT(DISTINCT col)", "去重后非空个数", "下单人数 (UV)、活跃用户数", "跳过 NULL"],
            ["SUM(col) / AVG(col)", "求和 / 均值", "总成交额 (GMV)、客单价", "忽略 NULL"],
            ["MAX(col) / MIN(col)", "最大值 / 最小值", "最高单笔金额、首次下单日", "忽略 NULL"],
        ], [2.4, 2.5, 4.3, 2.77], "agg_summary.sql", """SELECT COUNT(*) AS 订单数, COUNT(DISTINCT user_id) AS 下单人数,
       SUM(amount) AS 总成交额, ROUND(AVG(amount), 2) AS 平均客单价
FROM orders WHERE status = 'paid';""")

    slide_split_code(prs, "DAY 02 · GROUP BY", c, "GROUP BY：把一整张表按维度“折叠”成多叠", "先分组、再聚合，每组最终只浓缩为 1 行输出", 3, T, [
        ("直觉比喻：分扑克牌", "GROUP BY category 就是把订单按「数码 / 服饰 / 食品」分成 3 叠，再分别数每叠几张、金额合计多少。"),
        ("黄金铁律（防报错！）", "用了 GROUP BY 后，SELECT 里只能放两类列：① GROUP BY 里的分组列；② 被 SUM/COUNT 等聚合函数包起来的列。"),
        ("多维度分组", "支持同时按多列分组，如 GROUP BY user_id, category，统计每个用户在每个类目的消费。"),
    ], "group_by_category.sql", """SELECT
    category,
    COUNT(*)    AS order_cnt,
    SUM(amount) AS total_sales,
    MAX(amount) AS max_amount
FROM orders
WHERE status = 'paid'
GROUP BY category
ORDER BY total_sales DESC;""", "口诀：SELECT 里没被聚合函数包住的非分组列，在 PostgreSQL 和严格模式 MySQL 里都会直接报错！")

    slide_cards(prs, "DAY 02 · 面试高频", c, "WHERE vs HAVING：面试官最爱考的概念分水岭", "记住执行先后：FROM → WHERE → GROUP BY → HAVING → SELECT → ORDER BY", 4, T, [
        ("作用时机", "WHERE 在分组前过滤", "逐行扫描原始表，把不需要的脏数据（如 status = 'cancelled'）先剔除，减轻后续分组压力。\n\n特点：不能写 SUM() / COUNT()。", BLUE),
        ("作用时机", "HAVING 在分组后过滤", "GROUP BY 把每组算完汇总后，专门用来筛选满足聚合条件的组（如总消费 > 1000 或订单数 >= 2）。\n\n特点：可以写聚合函数！", TEAL),
        ("最佳实践", "能放 WHERE 绝不放 HAVING", "行级条件（状态、日期范围）放 WHERE 提前过滤掉 90% 无关行，性能远高于分组后再用 HAVING 筛！", AMBER),
    ])

    slide_compare(prs, "DAY 02 · 避坑指南", c, "分组统计新手最常踩的 4 个坑", "提前避开这 4 处，日常汇总报表一次写对", 5, T, [
        ("1. WHERE 里写聚合函数", "WHERE SUM(amount) > 1000", "GROUP BY user_id HAVING SUM(amount) > 1000", "WHERE 跑在分组前"),
        ("2. 算下单人数漏 DISTINCT", "SELECT COUNT(user_id) FROM orders", "SELECT COUNT(DISTINCT user_id) FROM orders", "同一人下3单会被数成3人"),
        ("3. 忘记过滤取消单", "SELECT SUM(amount) FROM orders", "SELECT SUM(amount) FROM orders WHERE status='paid'", "取消单不能计入 GMV"),
        ("4. Python 计数慢写法", "for x in a: a.count(x)  # O(n^2)", "from collections import Counter; Counter(a)  # O(n)", "与 SQL GROUP BY 对应"),
    ])

    slide_split_code(prs, "DAY 02 · 双线联动", c, "Python 里的 GROUP BY：字典计数与复杂度直觉", "SQL 的 GROUP BY COUNT(*) 在 Python 里就是 O(n) 哈希计数", 6, T, [
        ("为什么要算时间复杂度？", "数据量 10 万条时，双层循环 O(n^2) 要算 100 亿次直接超时；哈希表 O(n) 只需扫一遍，几毫秒完成！"),
        ("list 查找 vs dict/set 查找", "在 Python 中 x in list 是 O(n) 慢查找；x in dict / set 是 O(1) 瞬时查找！"),
        ("今日 Python 过渡题", "找出数组中出现次数超过一半的「多数元素」，用字典计数 O(n) 轻松拿下。"),
    ], "majority_element.py", """from collections import Counter

def majority_element(nums: list[int]) -> int:
    # 类似 SQL: SELECT val, COUNT(*) FROM t GROUP BY val
    counts = Counter(nums)
    half = len(nums) // 2
    for val, cnt in counts.items():
        if cnt > half:
            return val
    return -1""", "思维打通：SQL 的 GROUP BY 本质上就是数据库底层在帮你做「哈希分组 / 排序分组」！")

    slide_closing(prs, 2, "Day 2 完成：掌握汇总报表与 O(n) 计数思维", [
        ("聚合函数", "COUNT(*) 数行 | COUNT(DISTINCT) 数去重 UV | SUM / AVG / MAX / MIN"),
        ("执行顺序", "FROM → WHERE → GROUP BY → HAVING → SELECT → ORDER BY → LIMIT"),
        ("分组铁律", "SELECT 中只能放分组列或聚合函数；行过滤用 WHERE，组过滤用 HAVING"),
        ("双线联动", "SQL GROUP BY ↔ Python Counter / dict 哈希计数，时间复杂度 O(n)"),
    ], [
        "1. [SQL] 按商品类目统计销售业绩",
        "2. [SQL] 找出高价值大客户（HAVING > 1000）",
        "3. [SQL] 找出高复购用户（已支付 >= 2 单）及平均客单价",
        "4. [Python] 找出数组中出现次数过半的多数元素",
    ], "Day 3 · SQL 多表连接 (INNER / LEFT JOIN) + Python 哈希表降维")

    out = SLIDES_DIR / "Day02_SQL分组聚合与复杂度.pptx"
    prs.save(out)
    return out


def build_day03() -> Path:
    prs = Presentation()
    prs.slide_width, prs.slide_height = W, H
    c = "Day 3 · SQL 多表连接与 Python 哈希表"
    T = 7
    slide_cover(prs, 3, "SQL 多表连接 (JOIN)\n+ Python 哈希表降维", "把分散在不同表里的信息拼起来，同时掌握算法提速第一神技", [
        "彻底区分 INNER JOIN（交集）与 LEFT JOIN（保留左表全部）",
        "吃透面试第一大坑：LEFT JOIN 过滤右表放 ON 还是 WHERE",
        "掌握 Python 字典/哈希表把 O(n^2) 压成 O(n) 的通用范式",
    ], "day03_preview.sql", """-- 统计全部注册用户（含未下单的小华）消费
SELECT
    u.user_id,
    u.user_name,
    COUNT(o.order_id)          AS paid_cnt,
    COALESCE(SUM(o.amount), 0) AS total_amount
FROM users AS u
LEFT JOIN orders AS o
    ON u.user_id = o.user_id
   AND o.status = 'paid'
GROUP BY u.user_id, u.user_name;""")

    slide_cards(prs, "DAY 03 · JOIN 直觉", c, "把 JOIN 想象成强化版 Excel VLOOKUP", "通过共同的关联键（如 user_id）把两张表横向拼接在一起", 2, T, [
        ("INNER JOIN", "内连接（只留交集）", "两边都能匹配上的行才保留。\n\n例子：users INNER JOIN orders 时，从未下单的 U05（小华）不会出现在结果里。", BLUE),
        ("LEFT JOIN", "左连接（保留左表全部）", "以左表为主！右表配得上就拼过来，配不上右侧全部补 NULL。\n\n适用：「统计所有注册用户（含未下单）」或反查未转化用户。", TEAL),
        ("表别名规范", "给表起短别名 u / o", "写 FROM users AS u LEFT JOIN orders AS o，并在字段前加前缀 u.user_id，彻底避免两表同名列报错！", AMBER),
    ])

    slide_compare(prs, "DAY 03 · 面试第一坑", c, "LEFT JOIN 必考陷阱：条件放 ON 还是 WHERE？", "这是 DA/DE 实习面试出现频率最高的 SQL 概念坑", 3, T, [
        ("右表过滤位置", "LEFT JOIN orders o ON u.id=o.id\nWHERE o.status = 'paid'", "LEFT JOIN orders o ON u.id=o.id\n  AND o.status = 'paid'", "WHERE会杀掉右表为NULL的左表行"),
        ("未下单用户计数", "COUNT(*)  -> 小华错算成 1", "COUNT(o.order_id)  -> 小华正确为 0", "COUNT(列)不数NULL"),
        ("空金额转 0", "SUM(o.amount)  -> 显示 NULL", "COALESCE(SUM(o.amount), 0) -> 0", "报表中NULL应转0"),
        ("反查未下单用户", "WHERE user_id NOT IN (...)", "LEFT JOIN ... WHERE o.order_id IS NULL", "NOT IN遇NULL变空集"),
    ])

    slide_split_code(prs, "DAY 03 · 反查技巧", c, "经典反查套路：找出“从未买过某类商品”的用户", "利用 LEFT JOIN 匹配失败补 NULL 的特性，100% 避开 NOT IN 陷阱", 4, T, [
        ("第 1 步：限定右表范围", "在 ON 中把所有限定条件写齐：用户相同 AND 类目='数码' AND status='paid'。"),
        ("第 2 步：左连接保留全量", "每个用户都会保留；买过数码的能连上订单，没买过的右侧订单列全为 NULL。"),
        ("第 3 步：精准筛出 NULL", "外层写 WHERE o.order_id IS NULL，留下的就是从未买过数码的纯净名单！"),
    ], "anti_join.sql", """SELECT u.user_id, u.user_name
FROM users AS u
LEFT JOIN orders AS o
    ON u.user_id = o.user_id
   AND o.category = '数码'
   AND o.status = 'paid'
WHERE o.order_id IS NULL
ORDER BY u.user_id ASC;""", "反查口诀：先在 ON 里精准匹配目标行为，再在 WHERE 里抓右表主键 IS NULL！")

    slide_split_code(prs, "DAY 03 · 哈希降维", c, "Python 算法第一武器：用空间换时间（哈希表）", "一边向前遍历，一边把见过的元素记在小本本 dict 里，告别双层循环", 5, T, [
        ("识别信号", "题目出现「找配对两数」「分组归类」「判重」「统计频次」，第一反应就是 dict / set！"),
        ("两数之和核心思想", "走到 x 时，直接 O(1) 查字典里有没有出现过 need = target - x；没有就把自己记进字典。"),
        ("分组归类模板", "字母异位词分组：把排序后的字符串 ''.join(sorted(w)) 当成字典的 Key，同组词自动聚在一起！"),
    ], "hash_patterns.py", """def two_sum(nums: list[int], target: int) -> list[int]:
    seen = {}  # {数值: 下标}
    for i, x in enumerate(nums):
        need = target - x
        if need in seen:
            return [seen[need], i]
        seen[x] = i
    return []""", "记住：SQL 里两表关联引擎底层也常用 Hash Join（把小表建成哈希表，大表扫一遍 O(1) 探测匹配）！")

    slide_table_and_code(prs, "DAY 03 · 分组归类实战", c, "哈希分组套路：字母异位词分组（Group Anagrams）", "为每个元素设计一个「规范签名 Key」，同类元素自然落进同一个桶", 6, T,
        "签名 Key 映射示例", ["原始单词", "排序后签名 Key", "归入分组"], [
            ["eat / tea / ate", "aet", '["eat", "tea", "ate"]'],
            ["tan / nat", "ant", '["tan", "nat"]'],
            ["bat", "abt", '["bat"]'],
        ], [3.5, 3.5, 4.97], "group_anagrams.py", """from collections import defaultdict
def group_anagrams(strs: list[str]) -> list[list[str]]:
    buckets = defaultdict(list)
    for word in strs:
        key = "".join(sorted(word))
        buckets[key].append(word)
    return list(buckets.values())""")

    slide_closing(prs, 3, "Day 3 完成：打通多表关联与哈希 O(n) 降维", [
        ("JOIN 核心", "INNER JOIN 取交集；LEFT JOIN 保左表全量，未匹配右侧填 NULL"),
        ("三大避坑", "右表过滤放 ON | 计数用 COUNT(o.id) | 反查用 LEFT JOIN + IS NULL"),
        ("哈希降维", "dict / set 查找 O(1)，边走边查把 O(n^2) 双重循环压成 O(n)"),
        ("哈希分组", "defaultdict(list) + 规范化 Key，轻松搞定同类聚合"),
    ], [
        "1. [SQL] 统计全部注册用户消费（含未下单小华）",
        "2. [SQL] 反查从未买过「数码」商品的用户",
        "3. [Python] 两数之和（要求 O(n)）",
        "4. [Python] 字母异位词分组",
    ], "Day 4 · SQL 条件聚合 (CASE WHEN) 与 CTE + Python 前缀和")

    out = SLIDES_DIR / "Day03_SQL多表连接与哈希表.pptx"
    prs.save(out)
    return out


def build_day04() -> Path:
    prs = Presentation()
    prs.slide_width, prs.slide_height = W, H
    c = "Day 4 · SQL 条件聚合、CTE 与 Python 前缀和"
    T = 7
    slide_cover(prs, 4, "CASE WHEN 条件聚合、CTE\n+ Python 前缀和思维", "学会写出清晰优雅的多步骤 SQL，并用前缀和秒杀连续区间求和题", [
        "用 CASE WHEN 给数据打业务标签，用 SUM(CASE WHEN) 做行转列",
        "用 WITH CTE 把套娃子查询改写成自上而下的流水线",
        "掌握 Python「前缀和 + 哈希表」核心模板，轻松处理负数子数组",
    ], "day04_preview.sql", """-- 用 CTE 找出总消费高于站内平均值的用户
WITH user_spend AS (
    SELECT user_id, SUM(amount) AS total_amount
    FROM orders WHERE status = 'paid'
    GROUP BY user_id
)
SELECT user_id, total_amount
FROM user_spend
WHERE total_amount > (SELECT AVG(total_amount) FROM user_spend);""")

    slide_split_code(prs, "DAY 04 · CASE WHEN", c, "CASE WHEN：SQL 里的 if / elif / else", "既能给明细打等级标签，更能塞进 SUM() 里一行算出多个指标", 2, T, [
        ("基础用法：打业务标签", "CASE WHEN amount>=1000 THEN '高额' WHEN amount>=300 THEN '中额' ELSE '小额' END。"),
        ("高频大招：条件聚合（行转列）", "把 CASE WHEN 放进 SUM() 里：满足条件算 1（或算金额），不满足算 0，一次扫描同时算出多列指标！"),
        ("为什么面试极高频？", "日常 BI 报表最常见需求就是把「已支付单数、已取消单数、支付金额」铺在同一行里展示。"),
    ], "conditional_agg.sql", """SELECT
    user_id,
    SUM(CASE WHEN status = 'paid'      THEN 1 ELSE 0 END) AS paid_cnt,
    SUM(CASE WHEN status = 'cancelled' THEN 1 ELSE 0 END) AS cancelled_cnt,
    SUM(CASE WHEN status = 'paid'      THEN amount ELSE 0 END) AS paid_amount
FROM orders
GROUP BY user_id
ORDER BY user_id ASC;""", "记住模板：SUM(CASE WHEN 条件 THEN 1 ELSE 0 END) = 按条件计数！")

    slide_cards(prs, "DAY 04 · CTE 思维", c, "告别子查询套娃：用 WITH CTE 流水线写复杂 SQL", "把一道大题拆成 2–3 张命名清晰的临时中间表，逻辑一目了然", 3, T, [
        ("第 1 步 CTE", "先清洗 / 聚合明细", "WITH user_spend AS (...)\n先把原始订单按用户聚合成一张干净的中间表。", BLUE),
        ("第 2 步 CTE", "再算全局参照值", "如果需要多个中间表，用英文逗号隔开继续定义，像 Python 依次赋值临时变量一样自然！", TEAL),
        ("最终查询", "拿中间表做筛选/关联", "最后一句 SELECT 直接对前面的 CTE 表做过滤或 JOIN，可读性满分，面试官秒懂！", AMBER),
    ])

    slide_split_code(prs, "DAY 04 · 前缀和", c, "Python 算法核心模板：前缀和 + 哈希表", "遇到「连续子数组和等于 K」且数组包含负数时，前缀和是唯一优雅解", 4, T, [
        ("前缀和公式", "记 pre[i] 为前 i 个数之和，那么任意子数组 (j, i] 的和 = pre[i] - pre[j]。"),
        ("结合哈希降维", "要求 pre[i] - pre[j] == k，等价于查「之前出现过几次 pre[j] == pre[i] - k」！"),
        ("最易漏的初始化", "一定要先写 count_map[0] = 1！表示从下标 0 开始的整段子数组刚好等于 k 的情况。"),
    ], "subarray_sum_k.py", """from collections import defaultdict

def subarray_sum(nums: list[int], k: int) -> int:
    count_map = defaultdict(int)
    count_map[0] = 1  # 空前缀和为 0，出现 1 次
    prefix = 0
    ans = 0
    for x in nums:
        prefix += x
        ans += count_map[prefix - k]
        count_map[prefix] += 1
    return ans""", "进阶变式：数组元素「除自身以外的乘积」也是同样思想——左侧前缀积 × 右侧后缀积！")

    slide_table_and_code(prs, "DAY 04 · 前后缀积", c, "前缀思维延伸：除自身以外数组的乘积（不许用除法）", "每个位置的答案 = 左边所有数的乘积 × 右边所有数的乘积", 5, T,
        "以 nums = [1, 2, 3, 4] 为例拆解左右乘积", ["位置 i", "nums[i]", "左侧前缀积", "右侧后缀积", "最终乘积"], [
            ["0", "1", "1", "24", "24"],
            ["1", "2", "1", "12", "12"],
            ["2", "3", "2", "4", "8"],
            ["3", "4", "6", "1", "6"],
        ], [1.6, 2.0, 2.7, 2.7, 2.97], "product_except_self.py", """def product_except_self(nums: list[int]) -> list[int]:
    n = len(nums)
    ans = [1] * n
    left = 1
    for i in range(n): ans[i] = left; left *= nums[i]
    right = 1
    for i in range(n - 1, -1, -1): ans[i] *= right; right *= nums[i]
    return ans""")

    slide_compare(prs, "DAY 04 · 常见误区", c, "本课 3 个最容易写错的细节", "写前扫一眼，直接避坑", 6, T, [
        ("CASE WHEN 漏写 ELSE", "SUM(CASE WHEN status='paid' THEN 1 END)", "SUM(CASE WHEN status='paid' THEN 1 ELSE 0 END)", "无命中时避免返回NULL"),
        ("CTE 之间多写 WITH", "WITH a AS (...), WITH b AS (...)", "WITH a AS (...), b AS (...)", "只需开头写一次WITH"),
        ("前缀和漏初始化 0", "count_map = defaultdict(int)", "count_map[0] = 1", "漏掉从第0项开始的解"),
    ])

    slide_closing(prs, 4, "Day 4 完成：写出结构化 CTE 与前缀和算法", [
        ("条件聚合", "SUM(CASE WHEN 条件 THEN 1 ELSE 0 END) 一行实现多列透视统计"),
        ("CTE 拆分", "WITH t1 AS (...), t2 AS (...) SELECT ... 让复杂 SQL 像流水线一样清晰"),
        ("前缀和+哈希", "子数组和 = pre[i] - pre[j]，记住 count_map[0] = 1，时间 O(n)"),
        ("前后缀积", "两趟扫描分别累乘左边和右边，不用除法且 O(n) 完成"),
    ], [
        "1. [SQL] 用户订单状态透视表（条件聚合行转列）",
        "2. [SQL] 用 CTE 找出消费高于站内平均值的用户",
        "3. [Python] 和为 K 的连续子数组个数",
        "4. [Python] 除自身以外数组的乘积",
    ], "Day 5 · SQL 窗口函数（上）Top-N + Python 堆 (heapq)")

    out = SLIDES_DIR / "Day04_SQL条件聚合CTE与前缀和.pptx"
    prs.save(out)
    return out


def build_day05() -> Path:
    prs = Presentation()
    prs.slide_width, prs.slide_height = W, H
    c = "Day 5 · SQL 窗口函数 (Top-N) 与 Python 堆"
    T = 7
    slide_cover(prs, 5, "SQL 窗口函数（上）：排名与 Top-N\n+ Python 堆 (heapq)", "进入 DA/DE 实习笔面试出现率第一名的核心分水岭！", [
        "彻底理解窗口函数 OVER() 与 GROUP BY 的核心区别",
        "熟练区分 ROW_NUMBER、RANK、DENSE_RANK 三大排序函数",
        "掌握分组 Top-N 万能模板，并联动 Python heapq 求海量数据 Top-K",
    ], "day05_preview.sql", """WITH ranked AS (
    SELECT
        user_id, order_id, amount, order_date,
        ROW_NUMBER() OVER (
            PARTITION BY user_id
            ORDER BY amount DESC, order_date DESC
        ) AS rn
    FROM orders
    WHERE status = 'paid'
)
SELECT user_id, order_id, amount, order_date
FROM ranked WHERE rn = 1;""")

    slide_cards(prs, "DAY 05 · 核心直觉", c, "一句话听懂：窗口函数 vs GROUP BY", "为什么普通 GROUP BY 查不出“每个用户金额最高的那笔订单的订单号”？", 2, T, [
        ("GROUP BY", "折叠压缩明细行", "按 user_id 分组后，每组多笔订单缩成 1 行（只能拿到 MAX(amount)，却丢掉了对应的 order_id 和 order_date！）。", AMBER),
        ("窗口函数 OVER()", "保留每一行明细", "不压缩行数！只是按 PARTITION BY 划出无形窗口，在每行旁边贴一列「组内排名 / 组内汇总」标签。", BLUE),
        ("外层过滤", "CTE + WHERE rn <= N", "窗口函数不能直接写在 WHERE 里！标准套路永远是：先在 CTE 里算出 rn，再在外层 WHERE rn <= N。", TEAL),
    ])

    slide_table_and_code(prs, "DAY 05 · 三大排名函数", c, "ROW_NUMBER vs RANK vs DENSE_RANK（必背对比）", "假设 4 笔订单金额分别为 1000, 800, 800, 500，按金额降序排名：", 3, T,
        "遇到并列值（两个 800）时三者的区别", ["函数", "排名输出", "记忆口诀", "最常考场景"], [
            ["ROW_NUMBER()", "1, 2, 3, 4", "强制不并列（连号）", "每组唯一 Top-1、按最新时间去重"],
            ["RANK()", "1, 2, 2, 4", "并列跳号（奥运奖牌）", "严格竞赛名次"],
            ["DENSE_RANK()", "1, 2, 2, 3", "并列不跳号（致密）", "“销售额前 3 高的档位/薪资”"],
        ], [2.4, 2.2, 3.0, 4.37], "top2_per_category.sql", """-- 每个商品类目金额前 2 高的已支付订单
WITH ranked AS (
    SELECT category, order_id, amount,
           ROW_NUMBER() OVER (PARTITION BY category ORDER BY amount DESC, order_id ASC) AS rn
    FROM orders WHERE status = 'paid'
)
SELECT category, order_id, amount FROM ranked WHERE rn <= 2;""")

    slide_split_code(prs, "DAY 05 · Python 堆", c, "双线联动：Python 面对海量 Top-K 用什么？——小根堆 heapq", "全排序需要 O(n log n)；维护容量只有 K 的小根堆只需 O(n log k)！", 4, T, [
        ("守门员直觉", "找全班前 K 名最高分：准备一个只装 K 个人的小根堆，堆顶永远是前 K 名里分数最低的「守门员」。"),
        ("进出规则", "每来一个新分数，先入堆；一旦堆里超过 K 个人，就把最矮的堆顶踢出去！扫完后堆顶就是第 K 大！"),
        ("Python 细节提醒", "Python 标准库 heapq 默认只有「小根堆」；如果要大根堆，把数值取负号 -x 存进去即可。"),
    ], "kth_largest.py", """import heapq

def find_kth_largest(nums: list[int], k: int) -> int:
    min_heap = []
    for x in nums:
        heapq.heappush(min_heap, x)
        if len(min_heap) > k:
            heapq.heappop(min_heap)  # 踢掉最小的，只留前 k 大
    return min_heap[0]""", "面试高频加分点：答出「堆的时间复杂度 O(n log k) 在 k 远小于 n 时优于排序 O(n log n)，且适合流式数据！」")

    slide_split_code(prs, "DAY 05 · 堆进阶实战", c, "前 K 个高频元素：哈希计数 + 小根堆组合技", "先 Counter 统计每个数出现次数，再用 (频次, 数值) 丢进容量 K 的小根堆", 5, T, [
        ("第 1 步：统计频次", "freq = Counter(nums)，这一步像极了 SQL 里的 GROUP BY val COUNT(*)。"),
        ("第 2 步：按频次维护 Top-K", "把元组 (cnt, num) 推入小根堆，heapq 自动按元组第 1 项 cnt 比较大小！"),
        ("第 3 步：提取结果", "最后堆里剩下的 K 个元素就是出现频率最高的 K 个数（可按频次降序整理输出）。"),
    ], "top_k_frequent.py", """from collections import Counter
import heapq

def top_k_frequent(nums: list[int], k: int) -> list[int]:
    freq = Counter(nums)
    min_heap = []
    for num, cnt in freq.items():
        heapq.heappush(min_heap, (cnt, num))
        if len(min_heap) > k:
            heapq.heappop(min_heap)
    return [num for _, num in sorted(min_heap, reverse=True)]""", "你看：SQL 的「先 GROUP BY 计数，再 ROW_NUMBER() 取前 K」和 Python 的「Counter + heapq」底层思想完全一致！")

    slide_compare(prs, "DAY 05 · 避坑速查", c, "窗口 Top-N 与堆的 3 个易错点", "笔面试写白板代码前务必自检", 6, T, [
        ("WHERE 直接写窗口函数", "WHERE ROW_NUMBER() OVER(...) = 1", "WITH t AS (SELECT ..., ROW_NUMBER()... rn) SELECT ... WHERE rn=1", "窗口函数跑在WHERE之后"),
        ("漏写并列次序规则", "ORDER BY amount DESC", "ORDER BY amount DESC, order_date DESC", "并列时结果可能不稳定"),
        ("用大根堆找第 K 大", "把全部 n 个数压大根堆 pop k 次", "维护容量 k 的小根堆（仅占 O(k) 空间）", "海量数据流更省内存"),
    ])

    slide_closing(prs, 5, "Day 5 完成：攻克 SQL 分组 Top-N 与 Python 堆", [
        ("窗口本质", "保留明细行 + 按 PARTITION BY 分窗贴标签，外层 CTE 过滤 rn <= N"),
        ("排名三兄弟", "ROW_NUMBER 连号去重 | RANK 并列跳号 | DENSE_RANK 并列不跳号"),
        ("Python 堆", "heapq 默认小根堆；容量 K 的小根堆 O(n log k) 专治第 K 大 / Top-K"),
        ("组合套路", "Counter 频次统计 + heapq Top-K 是面试最常见的双结构组合"),
    ], [
        "1. [SQL] 每个用户金额最高的那 1 笔订单（分组 Top-1）",
        "2. [SQL] 每个商品类目金额前 2 高的已支付订单（分组 Top-2）",
        "3. [Python] 数组中的第 K 个最大元素（heapq）",
        "4. [Python] 前 K 个高频元素",
    ], "Day 6 · SQL 偏移/滚动窗口 (LAG/SUM OVER) + Python 双指针与滑窗")

    out = SLIDES_DIR / "Day05_SQL窗口TopN与Python堆.pptx"
    prs.save(out)
    return out


def build_day06() -> Path:
    prs = Presentation()
    prs.slide_width, prs.slide_height = W, H
    c = "Day 6 · SQL 偏移/滚动窗口与 Python 滑窗双指针"
    T = 7
    slide_cover(prs, 6, "SQL 偏移与滚动窗口\n+ Python 双指针与滑动窗口", "算清复购间隔、累计消费、滚动均价，并吃透 O(n) 滑动窗口模板", [
        "掌握 LAG() / LEAD() 跨行取上一条或下一条记录",
        "掌握 SUM/AVG OVER + ROWS BETWEEN 计算累计值与滚动均值",
        "吃透 Python 滑动窗口与对撞双指针，告别 O(n^2) 暴力枚举",
    ], "day06_preview.sql", """-- 每个用户的历史累计消费 & 近 2 单滚动均价
SELECT
    user_id, order_date, amount,
    SUM(amount) OVER (
        PARTITION BY user_id ORDER BY order_date, order_id
        ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW
    ) AS cum_amount
FROM orders WHERE status = 'paid';""")

    slide_split_code(prs, "DAY 06 · LAG / LEAD", c, "跨行神器：LAG() 看上一行，LEAD() 看下一行", "复购周期、同环比增长、用户点击跳转路径全靠它", 2, T, [
        ("语法一看就懂", "LAG(列名, 偏移行数, 默认值) OVER (PARTITION BY 分组 ORDER BY 排序)。默认偏移 1 行、无上一行时为 NULL。"),
        ("核心业务场景 1：复购间隔", "按用户分组、下单日期升序，用 LAG(order_date, 1) 拿到上一笔订单日期，两日期相减即复购间隔天数！"),
        ("核心业务场景 2：环比增长", "按月聚合后用 LAG(月销售额, 1) 拿到上月销售额，轻松算出 (本月 - 上月) / 上月。"),
    ], "repurchase_gap.sql", """WITH with_prev AS (
    SELECT user_id, order_id, order_date,
           LAG(order_date, 1) OVER (
               PARTITION BY user_id ORDER BY order_date, order_id
           ) AS prev_date
    FROM orders WHERE status = 'paid'
)
SELECT user_id, order_id,
       CAST(JULIANDAY(order_date) - JULIANDAY(prev_date) AS INTEGER) AS days_gap
FROM with_prev WHERE prev_date IS NOT NULL;""", "日期差方言速查：SQLite 用 JULIANDAY 相减；MySQL 用 DATEDIFF(d2, d1)；PostgreSQL 直接 d2::date - d1::date。")

    slide_table_and_code(prs, "DAY 06 · 滚动窗口帧", c, "聚合窗口 + ROWS BETWEEN：累计值与滚动均值", "指定窗口滑动的物理行数范围，对应 Python 的前缀和与定长滑窗", 3, T,
        "最常用的 3 种 ROWS BETWEEN 窗口帧", ["窗口帧写法", "含义", "典型分析指标"], [
            ["ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW", "从组内第 1 行到当前行", "历史累计 GMV、累计注册用户"],
            ["ROWS BETWEEN 6 PRECEDING AND CURRENT ROW", "前 6 行 + 当前行（共 7 行）", "近 7 日滚动平均销售额（平滑波动）"],
            ["ROWS BETWEEN 1 PRECEDING AND CURRENT ROW", "前 1 行 + 当前行（共 2 行）", "近 2 单滚动客单价"],
        ], [5.4, 3.1, 3.47], "rolling_window.sql", """SELECT user_id, order_date, amount,
       SUM(amount) OVER (PARTITION BY user_id ORDER BY order_date, order_id
                         ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW) AS cum_amt,
       ROUND(AVG(amount) OVER (PARTITION BY user_id ORDER BY order_date, order_id
                               ROWS BETWEEN 1 PRECEDING AND CURRENT ROW), 2) AS rolling_2_avg
FROM orders WHERE status = 'paid';""")

    slide_split_code(prs, "DAY 06 · 滑动窗口", c, "Python 滑动窗口万能模板（不定长连续子串）", "像毛毛虫一样：右脚先往前迈，不合法就缩左脚，每步记录最优值", 4, T, [
        ("识别信号", "题目求「最长 / 最短连续子串或子数组」，且元素满足某种单调收缩条件（如不能有重复字符）。"),
        ("三步固定模板", "① right 进窗更新状态；② while 不合法时 left 出窗并 left += 1；③ 更新答案 best。"),
        ("为什么是 O(n)？", "虽然 for 里套了 while，但 left 和 right 都只单向向右走，每个元素最多进窗 1 次、出窗 1 次！"),
    ], "sliding_window.py", """def length_of_longest_substring(s: str) -> int:
    window = set()
    left = 0
    best = 0
    for right, ch in enumerate(s):
        while ch in window:          # 出现重复 -> 收缩左边界
            window.remove(s[left])
            left += 1
        window.add(ch)
        best = max(best, right - left + 1)
    return best""", "记忆技巧：窗口内维护什么状态（set / Counter / cur_sum），就决定了 while 何时收缩！")

    slide_split_code(prs, "DAY 06 · 对撞双指针", c, "对撞双指针：从两端向中间步步逼近（盛最多水的容器）", "核心问题：left 和 right 谁该往里移动？——永远移动更短的那一边！", 5, T, [
        ("面积公式", "盛水量 = 宽度 (right - left) × 较短边高度 min(h[left], h[right])。"),
        ("为什么移动短板？", "宽度一定会变小；如果移动长板，新高度不可能超过当前短板，面积只会更小！只有抛弃短板，才可能遇到更高的板子翻盘！"),
        ("时间复杂度", "两根指针相向而行只碰面一次，时间 O(n)，额外空间 O(1)！"),
    ], "max_area.py", """def max_area(height: list[int]) -> int:
    left, right = 0, len(height) - 1
    best = 0
    while left < right:
        w = right - left
        h = min(height[left], height[right])
        best = max(best, w * h)
        if height[left] < height[right]:
            left += 1
        else:
            right -= 1
    return best""", "回顾：你学过链表，链表判环/找中点是「快慢双指针」，数组两端夹逼是「对撞双指针」！")

    slide_compare(prs, "DAY 06 · 易错点", c, "窗口帧与滑窗双指针的 3 个细节坑", "面试写出 0 bug 代码的关键检查点", 6, T, [
        ("LAG 首行返回 NULL", "直接做差后未过滤首行", "外层加 WHERE prev_date IS NOT NULL", "每组第1笔没有上一笔"),
        ("SQL 默认 RANGE 帧", "有相同日期时 SUM OVER 会把同日合算", "显式写 ROWS BETWEEN ... AND CURRENT ROW", "ROWS 按物理行更精确"),
        ("滑窗误用 if 代替 while", "if ch in window: left += 1", "while ch in window: window.remove(s[left]); left += 1", "重复字符可能在窗口中间"),
    ])

    slide_closing(prs, 6, "Day 6 完成：掌握跨行/滚动窗口与 O(n) 滑窗双指针", [
        ("LAG / LEAD", "窗口内向前/向后跨行取值，秒算复购天数与同环比"),
        ("ROWS BETWEEN", "UNBOUNDED PRECEDING 算累计；N PRECEDING 算近 N+1 项滚动均值"),
        ("滑动窗口", "右扩进窗 → while 非法左缩 → 更新答案，严格 O(n)"),
        ("对撞双指针", "从两端向中间逼近，每次果断淘汰受限的“短板”"),
    ], [
        "1. [SQL] 计算每个用户相邻两笔订单的复购间隔天数",
        "2. [SQL] 统计用户历史累计消费与近 2 笔滚动均价",
        "3. [Python] 无重复字符的最长子串（滑动窗口）",
        "4. [Python] 盛最多水的容器（对撞双指针）",
    ], "Day 7 · SQL 连续登录 & 留存率 + Python 栈与单调栈")

    out = SLIDES_DIR / "Day06_SQL滚动窗口与滑窗双指针.pptx"
    prs.save(out)
    return out


def build_day07() -> Path:
    prs = Presentation()
    prs.slide_width, prs.slide_height = W, H
    c = "Day 7 · SQL 连续登录/留存率与 Python 单调栈"
    T = 7
    slide_cover(prs, 7, "SQL 大厂业务模型（上）：连登与留存\n+ Python 栈与单调栈", "攻克字节 / 美团 / 腾讯笔面试最高频的两大 SQL 压轴模型与单调栈模板", [
        "彻底吃透「连续登录 N 天」的「日期 - ROW_NUMBER() 锚点法」",
        "掌握次日 / 7 日留存率的标准口径与防除零/防整数截断写法",
        "掌握普通栈匹配与单调栈找“右边第一个更大元素”的固定模板",
    ], "day07_preview.sql", """-- 连续登录的核心：日期减去组内序号 = 恒定锚点！
WITH distinct_logins AS (
    SELECT DISTINCT user_id, login_date FROM user_logins
),
numbered AS (
    SELECT user_id, login_date,
           DATE(login_date, '-' || ROW_NUMBER() OVER (
               PARTITION BY user_id ORDER BY login_date
           ) || ' day') AS grp_anchor
    FROM distinct_logins
)
SELECT user_id, MAX(cnt) FROM (
    SELECT user_id, COUNT(*) AS cnt
    FROM numbered GROUP BY user_id, grp_anchor
) GROUP BY user_id HAVING MAX(cnt) >= 3;""")

    slide_table_and_code(prs, "DAY 07 · 连续登录神技", c, "30 秒看懂「日期 - 序号 = 分组锚点」的数学魔法", "只要日期连续，日期每天 +1、rn 每天 +1，两者之差就恒定不变！", 2, T,
        "以 U01 的去重登录记录为例（⚠️ 必须先 DISTINCT 去重！）", ["login_date", "ROW_NUMBER() rn", "login_date - rn 天（锚点）", "归属连续段"], [
            ["2026-03-01", "1", "2026-02-28", "第 1 段（连续 3 天）"],
            ["2026-03-02", "2", "2026-02-28（相同！）", "第 1 段"],
            ["2026-03-03", "3", "2026-02-28（相同！）", "第 1 段"],
            ["2026-03-06", "4", "2026-03-02（断开了！）", "第 2 段（连续 2 天）"],
            ["2026-03-07", "5", "2026-03-02（相同！）", "第 2 段"],
        ], [2.6, 2.5, 3.6, 3.27], "consecutive_steps.sql", """-- 记住 4 步流水线，面试 2 分钟默写出来：
-- Step 1: DISTINCT (user_id, login_date) 去重（防一天登多次！）
-- Step 2: 算锚点 grp = login_date - ROW_NUMBER() 天
-- Step 3: 按 (user_id, grp) 分组 COUNT(*) 得每段连续天数
-- Step 4: 按 user_id 取 MAX(streak) 并筛选 >= N""")

    slide_split_code(prs, "DAY 07 · 留存率分析", c, "数据分析必考：次日留存率 / 7 日留存率", "核心公式：次日也登录的新用户数 ÷ 当日首登新用户总数", 3, T, [
        ("第 1 步：定义“新用户”", "按 user_id 分组取 MIN(login_date) AS first_date（或直接取 users 表的注册日 register_date）。"),
        ("第 2 步：左连接次日行为", "把首登表 f 左连接去重登录表 d1，条件：用户相同 AND d1.login_date = f.first_date + 1 天。"),
        ("第 3 步：防整数除法截断！", "SQLite / PostgreSQL 中 2 / 3 = 0！一定要写 1.0 * COUNT(d1.user_id) / COUNT(f.user_id)！"),
    ], "d1_retention.sql", """WITH distinct_logins AS (
    SELECT DISTINCT user_id, login_date FROM user_logins
),
first_login AS (
    SELECT user_id, MIN(login_date) AS first_date
    FROM distinct_logins GROUP BY user_id
)
SELECT
    f.first_date,
    COUNT(f.user_id)  AS new_users,
    COUNT(d1.user_id) AS retained_d1_users,
    ROUND(1.0 * COUNT(d1.user_id) / COUNT(f.user_id), 4) AS d1_retention_rate
FROM first_login AS f
LEFT JOIN distinct_logins AS d1
    ON f.user_id = d1.user_id
   AND d1.login_date = DATE(f.first_date, '+1 day')
GROUP BY f.first_date ORDER BY f.first_date;""", "举一反三：把 '+1 day' 改成 '+7 day' 就是 7 日留存率，一次 LEFT JOIN 甚至能同时算出次日/3日/7日留存矩阵！")

    slide_split_code(prs, "DAY 07 · 栈与括号", c, "Python 栈：专治对称嵌套匹配（有效括号）", "后进先出（LIFO）：最近打开的左括号，必须最先被对应的右括号闭合", 4, T, [
        ("Python 里的栈", "直接用内置 list：append() 压栈 O(1)，pop() 弹栈 O(1)，stack[-1] 看栈顶 O(1)。"),
        ("配对字典技巧", "建一个右→左字典 pairs = {')':'(', ']':'[', '}':'{'}，遇到右括号直接核对栈顶！"),
        ("收尾必查条件", "循环结束必须 return not stack（防止只剩孤零零的左括号 '(' 未闭合）！"),
    ], "valid_parentheses.py", """def is_valid_parentheses(s: str) -> bool:
    pairs = {")": "(", "]": "[", "}": "{"}
    stack = []
    for ch in s:
        if ch in pairs:
            if not stack or stack[-1] != pairs[ch]:
                return False
            stack.pop()
        else:
            stack.append(ch)
    return not stack""", "识别信号：括号匹配、HTML 标签配对、表达式计算、撤销操作（Undo）→ 第一时间想到栈！")

    slide_split_code(prs, "DAY 07 · 单调栈", c, "单调栈模板：O(n) 寻找「右边第一个更大的元素」", "面试超高频！套路极其固定，吃透一道「每日温度」通杀一类题", 5, T, [
        ("排队比喻", "栈里存「还没等到更暖和的日期下标」，对应温度从栈底到栈顶严格递减。"),
        ("触发弹栈", "今天温度 temp > temperatures[stack[-1]] 时，说明栈顶那天终于等到升温了！弹出它并记录等待天数 i - prev！"),
        ("为什么是 O(n)？", "每个下标最多入栈 1 次、出栈 1 次，绝不会重复扫描，总复杂度严格 O(n)！"),
    ], "daily_temperatures.py", """def daily_temperatures(temperatures: list[int]) -> list[int]:
    ans = [0] * len(temperatures)
    stack = []  # 存日期下标，对应温度单调递减
    for i, temp in enumerate(temperatures):
        while stack and temp > temperatures[stack[-1]]:
            prev = stack.pop()
            ans[prev] = i - prev
        stack.append(i)
    return ans""", "只要题目问「左边/右边第一个更大/更小的元素位置」，立刻套这个 while 弹栈模板！")

    slide_compare(prs, "DAY 07 · 避坑清单", c, "连登、留存与单调栈 3 大高频失误", "面试官最容易在追问里卡住你的 3 个细节", 6, T, [
        ("连登忘记先去重", "直接对原 user_logins 编 ROW_NUMBER", "先 SELECT DISTINCT user_id, login_date", "一天登2次会让日期差错位"),
        ("留存率整数相除", "COUNT(d1.id) / COUNT(f.id)", "1.0 * COUNT(d1.id) / COUNT(f.id)", "PG/SQLite 整数除法会截断成0"),
        ("单调栈里存值不存下标", "stack.append(temp)", "stack.append(i)  # 存下标！", "存下标既能查温度又能算距离"),
    ])

    slide_closing(prs, 7, "Day 7 完成：拿下大厂 SQL 连登/留存与单调栈", [
        ("连续登录", "去重 → 日期减 ROW_NUMBER 构造锚点 → 按锚点分组计数"),
        ("留存率", "首登表 LEFT JOIN 去重登录表 (+1天)，记得乘 1.0 防整数截断"),
        ("有效括号", "右括号映射字典 + 栈顶比对 + 结尾判空 not stack"),
        ("单调栈", "栈存下标保持单调性，遇更大值循环弹栈结算距离，严格 O(n)"),
    ], [
        "1. [SQL] 连续登录至少 3 天的用户",
        "2. [SQL] 计算每日新用户的次日留存率",
        "3. [Python] 有效的括号",
        "4. [Python] 每日温度（单调栈模板题）",
    ], "Day 8 · SQL 峰值事件流 + 从零秒懂贪心、扫描线与二分")

    out = SLIDES_DIR / "Day07_SQL连登留存与单调栈.pptx"
    prs.save(out)
    return out


def build_day08() -> Path:
    prs = Presentation()
    prs.slide_width, prs.slide_height = W, H
    c = "Day 8 · SQL 在线峰值 + 贪心、扫描线与二分"
    T = 7
    slide_cover(prs, 8, "SQL 同时在线峰值\n+ 从零秒懂贪心、扫描线与二分", "把听起来唬人的进阶名词全部还原成你已经会的「排序 + 累加」", [
        "用「+1 / -1 事件流 + 累计求和」同时秒杀 SQL 直播间峰值 & Python 会议室 II",
        "用最直观的区间合并彻底听懂贪心算法（排序后一步到位）",
        "背熟一套永不写错边界的闭区间二分查找万能模板",
    ], "day08_preview.py", """# 扫描线核心代码不到 10 行！
def min_meeting_rooms(intervals):
    events = []
    for s, e in intervals:
        events.append((s, 1))   # 开始：+1
        events.append((e, -1))  # 结束：-1
    events.sort(key=lambda x: (x[0], x[1]))
    cur = peak = 0
    for _, delta in events:
        cur += delta
        peak = max(peak, cur)
    return peak""")

    slide_split_code(prs, "DAY 08 · 扫描线直觉", c, "什么是「扫描线」？其实就是按时间排队做 +1 / -1！", "SQL 的直播间最大同时在线人数 & Python 的会议室 II，本质完全是同一道题", 2, T, [
        ("千万别去两两比区间重叠", "两两比较是 O(n^2) 又容易漏边界！换个角度：只关心「人数发生变化的瞬间」。"),
        ("拆成两类独立事件", "有人进入 (enter_time, +1)；有人离开 (leave_time, -1)。SQL 用 UNION ALL 合并两张事件表！"),
        ("按时间排序一路累加", "像一根竖线从左向右「扫描」时间轴，累加过程中的最大值就是历史峰值！"),
    ], "peak_online.sql", """WITH events AS (
    SELECT enter_time AS t,  1 AS delta FROM live_room_logs
    UNION ALL
    SELECT leave_time AS t, -1 AS delta FROM live_room_logs
),
running AS (
    SELECT SUM(delta) OVER (
        ORDER BY t ASC, delta DESC
        ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW
    ) AS online_cnt FROM events
)
SELECT MAX(online_cnt) AS peak_online_users FROM running;""", "注意同秒边界：直播间同时有人进出若算同时在线，写 delta DESC（先+1再-1）；会议室衔接可复用，写 delta ASC（先-1再+1）！")

    slide_split_code(prs, "DAY 08 · 贪心入门", c, "什么是「贪心」？排完序后每一步只做当下最划算的决定", "经典入门第一题：合并所有重叠区间（Merge Intervals）", 3, T, [
        ("核心前置动作：先按起点排序", "intervals.sort(key=lambda x: x[0])。排完序后，凡是可能重叠的区间一定会紧挨在一起！"),
        ("逐个扫描做局部决策", "若新区间起点 <= 上一个已合并区间的终点，说明撞上了，直接把右边界拉长到 max(旧终点, 新终点)！"),
        ("无重叠就单开", "如果起点 > 旧终点，直接把新区间放进结果列表，整题 O(n log n) 搞定！"),
    ], "merge_intervals.py", """def merge_intervals(intervals: list[list[int]]) -> list[list[int]]:
    if not intervals:
        return []
    intervals.sort(key=lambda x: x[0])
    merged = [intervals[0][:]]
    for start, end in intervals[1:]:
        if start <= merged[-1][1]:
            merged[-1][1] = max(merged[-1][1], end)
        else:
            merged.append([start, end])
    return merged""", "看！贪心一点都不神秘——很多区间类贪心题的灵魂都是「先按起点或终点排个序」！")

    slide_split_code(prs, "DAY 08 · 二分万能模板", c, "永不死循环的二分查找：统一闭区间 [left, right] 模板", "有序数组 / 单调性 = O(log n)，100 万条数据只需查 20 次！", 4, T, [
        ("统一定义：找第一个 >= target 的位置", "这个函数叫 lower_bound，学会它一个就能解决精确查找、左边界、右边界、插入位置全部 4 类题！"),
        ("记住 3 个不变量", "① right = len(nums) - 1；② 循环条件 while left <= right；③ 最后永远返回 left！"),
        ("举一反三找右边界", "想找最后一个 == target 的下标？只需调用 lower_bound(nums, target + 1) - 1！"),
    ], "binary_search.py", """def lower_bound(nums: list[int], target: int) -> int:
    left, right = 0, len(nums) - 1
    while left <= right:
        mid = (left + right) // 2
        if nums[mid] >= target:
            right = mid - 1  # 答案可能是 mid 或在更左边
        else:
            left = mid + 1   # mid 太小，答案一定在右边
    return left""", "这就是 SQL B+Tree 索引能极快定位数据的底层思想——有序结构上的对数级折半搜索！")

    slide_table_and_code(prs, "DAY 08 · 双线思维总对照", c, "把 SQL 和 Python 放在一起看，原来底层都是相通的！", "打通这两列对应关系，你学一道题等于同时会了两边", 5, T,
        "SQL 写法 ↔ Python 算法思想一一映射", ["业务问题", "SQL 解决方案", "Python 算法方案"], [
            ["Top-K / 分组前 N", "ROW_NUMBER() OVER (...) WHERE rn <= K", "容量为 K 的小根堆 heapq"],
            ["累计值 / 滚动均值", "SUM/AVG OVER (ROWS BETWEEN ...)", "前缀和 / 滑动窗口"],
            ["最大同时在线人数", "UNION ALL (+1/-1) + SUM OVER", "扫描线（事件排序累加）"],
            ["快速精准查记录", "B+Tree 索引查找", "二分查找 O(log n)"],
        ], [2.8, 4.9, 4.27], "insight.txt", """-- 面试官最欣赏的候选人不是死背题库的人，
-- 而是能把 SQL 数据处理思维和 Python 算法复杂度融会贯通的人！""")

    slide_compare(prs, "DAY 08 · 易错点", c, "扫描线、贪心与二分的 3 个边界坑", "面试手撕代码必查", 6, T, [
        ("会议室同时间顺序写反", "events.sort(key=lambda x: (x[0], -x[1]))", "events.sort(key=lambda x: (x[0], x[1]))", "先释放(-1)再占用(+1)"),
        ("合并区间忘了取 max", "merged[-1][1] = end", "merged[-1][1] = max(merged[-1][1], end)", "防大区间完全包住小区间"),
        ("二分死循环", "while left < right 且 left = mid", "闭区间 while left <= right，每次 mid±1", "区间严格缩小永不死循环"),
    ])

    slide_closing(prs, 8, "Day 8 完成：彻底攻克扫描线、贪心与二分模板", [
        ("扫描线", "区间拆 (start,+1) 和 (end,-1)，排序后累加求峰值，SQL/Python 通吃"),
        ("贪心合并", "按起点排序后单趟扫描，start <= 上一终点即合并并取 max"),
        ("二分模板", "闭区间 [left, right] 求 lower_bound，循环条件 <=，结尾返回 left"),
        ("知识融通", "你之前没学过的贪心/扫描线，其实全建立在你已会的「排序」之上！"),
    ], [
        "1. [SQL] 直播间最大同时在线人数（扫描线事件流）",
        "2. [Python] 合并重叠区间（贪心入门）",
        "3. [Python] 会议室 II（扫描线）",
        "4. [Python] 二分查找左边界（闭区间万能模板）",
    ], "Day 9 · SQL 索引调优 & 数仓分层 + Python 图搜索与拓扑排序")

    out = SLIDES_DIR / "Day08_SQL峰值与贪心扫描线二分.pptx"
    prs.save(out)
    return out


def build_day09() -> Path:
    prs = Presentation()
    prs.slide_width, prs.slide_height = W, H
    c = "Day 9 · SQL 调优、数仓分层与 Python 树图拓扑"
    T = 7
    slide_cover(prs, 9, "SQL 索引调优与数仓分层\n+ Python 图搜索与拓扑排序", "拉开你和普通实习生差距的底层原理与工程视野（DE 必考 / DA 降维打击）", [
        "理解 B+Tree 索引、最左前缀原则、覆盖索引与 4 大索引失效坑",
        "掌握大厂数仓 4 层架构（ODS → DWD → DWS → ADS）与宽表构建",
        "掌握图搜索 DFS/BFS（岛屿数量）与数仓调度底层算法：拓扑排序",
    ], "day09_preview.py", """# 数仓 500 张 SQL 表的依赖调度 = Kahn 拓扑排序！
from collections import deque, defaultdict
def topo_sort(num_tasks, deps):
    g, indeg = defaultdict(list), [0] * num_tasks
    for a, b in deps:
        g[a].append(b); indeg[b] += 1
    q = deque(i for i in range(num_tasks) if indeg[i] == 0)
    order = []
    while q:
        u = q.popleft(); order.append(u)
        for v in g[u]:
            indeg[v] -= 1
            if indeg[v] == 0: q.append(v)
    return order if len(order) == num_tasks else []""")

    slide_cards(prs, "DAY 09 · 索引原理", c, "为什么加了索引能快 100 倍？—— B+Tree 目录原理", "无索引 = 翻遍 1000 页厚书 O(N)；B+Tree 索引 = 查 3 层目录精准定位 O(log N)", 2, T, [
        ("最左前缀原则", "联合索引 (user_id, order_date)", "查 user_id ✅ 命中\n查 user_id + order_date ✅ 命中\n跳过 user_id 只查 order_date ❌ 失效！", BLUE),
        ("覆盖索引", "不用“回表”最快！", "如果你 SELECT 的列全都在索引里（如索引包含 user_id, order_date，且只查这两列），引擎不用再回主表读整行，速度起飞！", TEAL),
        ("EXPLAIN 体检", "在 SQL 前加 EXPLAIN", "看到 FULL TABLE SCAN / ALL 代表全表扫描（大表极其危险）；看到 INDEX / RANGE / REF 代表健康命中索引！", AMBER),
    ])

    slide_compare(prs, "DAY 09 · 索引失效", c, "面试必考：导致索引突然失效的 4 种常见写法", "口头问答高频题，记住左边错在哪、右边怎么改写", 3, T, [
        ("1. 对索引列做函数/运算", "WHERE YEAR(order_date) = 2026", "WHERE order_date >= '2026-01-01'\n  AND order_date < '2027-01-01'", "列被加工后无法走目录"),
        ("2. 模糊查询左通配符 %", "WHERE user_name LIKE '%明'", "WHERE user_name LIKE '小%'", "左前缀不固定无法查目录"),
        ("3. 隐式类型转换", "WHERE user_id = 101  -- 文本列", "WHERE user_id = '101'", "字符串列用数字查会强转"),
        ("4. 滥用 SELECT *", "SELECT * FROM orders LIMIT 10", "SELECT order_id, amount FROM orders", "破坏覆盖索引且浪费IO"),
    ])

    slide_table_and_code(prs, "DAY 09 · 数仓分层", c, "大厂数据仓库 4 层架构：ODS → DWD → DWS → ADS", "以后你写简历项目直接按这 4 层建表加工，面试官立刻刮目相看！", 4, T,
        "数据仓库分层职责一览", ["层级", "全称与定位", "核心工作", "电商示例表"], [
            ["ODS", "操作数据层（贴源层）", "原样同步业务库，保留脏数据方便溯源", "ods_orders_raw"],
            ["DWD", "明细数据层（清洗层）", "去重、过滤取消单、补空值、统一口径", "dwd_paid_orders"],
            ["DWS", "汇总数据层（宽表层）", "按用户/城市/类目轻度汇总，供多报表复用", "dws_city_category_sales"],
            ["ADS", "应用数据层（指标层）", "面向老板看板和算法模型的最终结果表", "ads_d1_retention / ads_rfm"],
        ], [1.4, 2.8, 4.3, 3.47], "dws_wide_table.sql", """-- DWS 宽表示例：城市 × 类目交叉销售汇总表
SELECT u.city, o.category, COUNT(*) AS order_cnt, SUM(o.amount) AS total_sales
FROM orders AS o INNER JOIN users AS u ON o.user_id = u.user_id
WHERE o.status = 'paid'
GROUP BY u.city, o.category ORDER BY total_sales DESC, u.city ASC;""")

    slide_split_code(prs, "DAY 09 · 图搜索 DFS/BFS", c, "网格图搜索：岛屿数量（DFS 沉岛法）", "遇陆地 '1' 计数器 +1，然后用递归 DFS 把相连的整座岛全部淹成 '0'！", 5, T, [
        ("什么是 DFS 与 BFS？", "DFS（深度优先）一条路走到底再回头，适合统计连通块；BFS（广度优先，用 deque 队列）一圈圈外扩，适合求最短步数。"),
        ("网格四方向移动", "在二维网格 (r, c) 中，上下左右邻居就是 (r+1,c), (r-1,c), (r,c+1), (r,c-1)。"),
        ("防重复访问秘诀", "把访问过的 '1' 原地改成 '0'（沉岛），既省去了 visited 集合空间，又绝不会死循环！"),
    ], "num_islands.py", """def num_islands(grid: list[list[str]]) -> int:
    if not grid: return 0
    rows, cols = len(grid), len(grid[0])
    def dfs(r, c):
        if r < 0 or r >= rows or c < 0 or c >= cols or grid[r][c] != "1":
            return
        grid[r][c] = "0"  # 淹掉已访问陆地
        dfs(r+1, c); dfs(r-1, c); dfs(r, c+1); dfs(r, c-1)
    ans = 0
    for r in range(rows):
        for c in range(cols):
            if grid[r][c] == "1":
                ans += 1; dfs(r, c)
    return ans""", "网格 DFS 是面试最常考的图题之一，学会这一道，腐烂橘子、岛屿最大面积全部迎刃而解！")

    slide_cards(prs, "DAY 09 · 拓扑排序", c, "拓扑排序（Kahn 算法）：数仓 DAG 任务调度的灵魂", "表 B 依赖表 A 跑完才能跑——如何排定合法执行顺序并检测循环依赖？", 6, T, [
        ("Step 1 算入度", "统计每个任务的前置依赖数", "indegree[v] 表示任务 v 前面有几个必须先完成的任务。\n\n入度为 0 = 没有任何前置依赖，马上可以开跑！", BLUE),
        ("Step 2 队列剥洋葱", "弹出一个，解锁后续", "把所有入度为 0 的任务放进 deque。每次弹出 u 加入结果，把 u 指向的下游任务入度减 1；减到 0 就入队！", TEAL),
        ("Step 3 判环检测", "长度不等说明存在死循环", "如果最终排出的任务数 == 总任务数，返回合法顺序；否则图中有环（死锁），无法调度，返回空列表 []！", AMBER),
    ])

    slide_closing(prs, 9, "Day 9 完成：建立底层调优、数仓分层与图论视野", [
        ("索引核心", "B+Tree O(log N) | 最左前缀 | 覆盖索引免回表 | 忌列上用函数和左%"),
        ("数仓四层", "ODS 贴源 → DWD 清洗明细 → DWS 汇总宽表 → ADS 最终应用报表"),
        ("网格 DFS", "遇 '1' 计数 +1 并向四方向递归沉岛，时间 O(M×N)"),
        ("拓扑排序", "入度数组 + deque 队列剥洋葱，轻松搞定依赖调度与判环检测"),
    ], [
        "1. [SQL] 构建 DWS 宽表：城市 × 类目交叉销售汇总",
        "2. [SQL] 按城市统计总营收与客单价（含用户数去重）",
        "3. [Python] 岛屿数量（网格 DFS）",
        "4. [Python] 数仓任务 DAG 拓扑排序与环检测",
    ], "Day 10 · 动态规划五步法 + RFM 综合建模与实习冲刺")

    out = SLIDES_DIR / "Day09_SQL调优数仓与图拓扑排序.pptx"
    prs.save(out)
    return out


def build_day10() -> Path:
    prs = Presentation()
    prs.slide_width, prs.slide_height = W, H
    c = "Day 10 · 动态规划五步法与实习面试总冲刺"
    T = 7
    slide_cover(prs, 10, "从零秒懂动态规划五步法\n+ RFM 业务建模与面试冲刺", "10 天闭环收官：掌握 DP 核心范式，拿下综合业务大题与实习投递策略", [
        "用通用「DP 五步法」拆解线性 DP（最大子数组和）与完全背包（零钱兑换）",
        "独立写出数据分析经典压轴 SQL：RFM 用户价值分层模型",
        "梳理 DA / DE 实习简历亮点与笔面试临场破题 Checklist",
    ], "day10_preview.py", """# 完全背包 DP：零钱兑换（最少硬币数）
def coin_change(coins: list[int], amount: int) -> int:
    inf = amount + 1
    dp = [inf] * (amount + 1)
    dp[0] = 0
    for x in range(1, amount + 1):
        for c in coins:
            if x >= c:
                dp[x] = min(dp[x], dp[x - c] + 1)
    return dp[amount] if dp[amount] != inf else -1""")

    slide_cards(prs, "DAY 10 · DP 五步法", c, "别怕动态规划！本质就是「用表格存小问题答案，避免重复算」", "任何一道 DP 题，都严格按这 3 个核心阶段拆解", 2, T, [
        ("1. 定义状态", "dp[i] 到底代表什么？", "最关键的一步！必须用一句极其精准的中文写出来。\n\n例：dp[x] = 凑出金额 x 所需的最少硬币枚数。", BLUE),
        ("2. 转移方程", "如何由前面推出当前？", "思考「最后一步做了什么选择」：\n• 爬楼梯：最后跨 1 步或 2 步 → dp[i-1] + dp[i-2]\n• 零钱兑换：最后选一枚硬币 c → min(dp[x-c] + 1)", TEAL),
        ("3. 初始化与顺序", "定起点、从小推到大", "填好 base case（如 dp[0] = 0），用 for 循环从小规模推到目标规模，最后返回 dp[target] 或 max(dp)！", AMBER),
    ])

    slide_split_code(prs, "DAY 10 · 线性 DP", c, "面试超高频线性 DP：最大连续子数组和（Kadane）", "走到当前数字 x 时，只有两个选择：接着前面继续加，还是另起炉灶？", 3, T, [
        ("精准状态定义", "dp[i] = 「必须以 nums[i] 结尾」的最大连续子数组和。"),
        ("二选一转移方程", "如果前面的和 cur_max 已经拖后腿（变成负数），还不如直接从 x 重新开始！即 cur_max = max(x, cur_max + x)。"),
        ("空间压缩到 O(1)", "因为只依赖前一个状态，连整个 dp 数组都不用开，两个变量搞定！"),
    ], "max_subarray.py", """def max_subarray(nums: list[int]) -> int:
    cur_max = nums[0]
    global_max = nums[0]
    for x in nums[1:]:
        cur_max = max(x, cur_max + x)
        global_max = max(global_max, cur_max)
    return global_max""", "易错点：global_max 必须初始化为 nums[0] 而不能是 0，否则全负数数组 [-3, -2, -5] 会错返回 0！")

    slide_table_and_code(prs, "DAY 10 · 背包 DP 演练", c, "手推一遍零钱兑换：coins = [1, 2, 5], amount = 6", "亲眼看着 dp 表格一步步填满，你瞬间就彻底懂了动态规划！", 4, T,
        "dp[x] = 凑出金额 x 的最少硬币枚数", ["金额 x", "0", "1", "2", "3", "4", "5", "6"], [
            ["dp[x]", "0", "1 (1)", "1 (2)", "2 (2+1)", "2 (2+2)", "1 (5)", "2 (5+1)"],
        ], [1.9, 1.3, 1.4, 1.4, 1.5, 1.5, 1.4, 1.57], "coin_change.py", """def coin_change(coins: list[int], amount: int) -> int:
    inf = amount + 1
    dp = [inf] * (amount + 1)
    dp[0] = 0
    for x in range(1, amount + 1):
        for c in coins:
            if x >= c and dp[x - c] + 1 < dp[x]:
                dp[x] = dp[x - c] + 1
    return dp[amount] if dp[amount] != inf else -1""")

    slide_split_code(prs, "DAY 10 · 综合压轴 SQL", c, "数据分析王牌模型：RFM 用户价值分层（SQL 综合收官）", "把 CTE + 聚合 + CASE WHEN + 多维度业务口径融合成一道简历级分析题", 5, T, [
        ("什么是 RFM 模型？", "电商/增长分析最经典的用户分层框架：R（最近一次消费距今天数）、F（消费频次）、M（总消费金额）。"),
        ("分层口径示例", "总消费 >= 1000 且下单 >= 2 次 →「高价值核心用户」；总消费 >= 500 →「潜力成长用户」；其余 →「普通/待激活用户」。"),
        ("写进简历怎么包装？", "用 STAR 法则：搭建 ODS→DWD→DWS→ADS 分层，输出 RFM 分层与留存漏斗，识别高价值人群贡献 66% GMV！"),
    ], "rfm_user_tier.sql", """WITH user_rfm AS (
    SELECT u.user_id, u.user_name,
           COUNT(o.order_id) AS freq,
           COALESCE(SUM(o.amount), 0) AS monetary
    FROM users u
    LEFT JOIN orders o ON u.user_id = o.user_id AND o.status = 'paid'
    GROUP BY u.user_id, u.user_name
)
SELECT user_id, user_name, freq, monetary,
       CASE WHEN monetary >= 1000 AND freq >= 2 THEN '核心高价值'
            WHEN monetary >= 500 THEN '潜力成长'
            ELSE '待激活' END AS user_tier
FROM user_rfm ORDER BY monetary DESC, user_id ASC;""", "这道题串联了 Day 1–4 的全部 SQL 核心功底，是极佳的业务面试收官题！")

    slide_cards(prs, "DAY 10 · 拿 Offer 攻略", c, "实习投递与面试临场 Checklist", "你已经拥有超越多数同龄零基础竞争者的系统化武器库", 6, T, [
        ("简历关键词", "DA / DE 双版本微调", "DA 突出：窗口函数、留存/漏斗/RFM、SQL 业务指标拆解、Python 数据处理。\n\nDE 突出：ODS-ADS 数仓分层、EXPLAIN 调优、索引原理、Python 算法与 DAG 调度。", BLUE),
        ("手撕 SQL 三步", "稳住不慌的临场套路", "1. 先向面试官复述口径（去重吗？NULL 怎么算？状态要过滤吗？）\n2. 用 WITH CTE 分步写草稿\n3. 拿 3 行假数据在脑内跑一遍边界！", TEAL),
        ("手撕算法三步", "先暴力再优化", "先口述最直观暴力解与复杂度 → 指出重复计算在哪 → 亮出哈希 / 滑窗 / 栈 / 堆 / 排序 / DP 降维优化！", AMBER),
    ])

    slide_closing(prs, 10, "恭喜完成全部 10 天核心课程！准备收割实习 Offer", [
        ("DP 五步法", "定义状态 dp[i] → 找转移方程 → 初始化 → 按序递推 → 返回答案"),
        ("线性与背包", "最大子数组和 O(n)/O(1)；零钱兑换完全背包 O(amount × coins)"),
        ("SQL 综合力", "从 0 到单表、分组、JOIN、CTE、窗口、连登留存峰值、调优数仓全打通"),
        ("持续进阶", "把错题再刷一遍，随时让我往 LocalCode 里加目标公司的面试真题！"),
    ], [
        "1. [SQL 压轴] 电商 RFM 用户价值分层模型",
        "2. [Python DP] 最大连续子数组和（Kadane）",
        "3. [Python DP] 零钱兑换（最少硬币数）",
        "4. [冲刺] 在 LocalCode 刷满 38/38 题 + 约我做模拟面试！",
    ], "实战模拟面试 & 简历精修（随时在对话中发起）")

    out = SLIDES_DIR / "Day10_动态规划与实习综合冲刺.pptx"
    prs.save(out)
    return out


def main() -> None:
    # Ensure Day 1 has a clean standardized Day01 filename copy alongside Lesson01_SQL_Basics.pptx
    d1_src = SLIDES_DIR / "Lesson01_SQL_Basics.pptx"
    d1_dst = SLIDES_DIR / "Day01_SQL零基础单表查询.pptx"
    if d1_src.exists():
        shutil.copy2(d1_src, d1_dst)
        print(f"[OK] Day 01 synced: {d1_dst.name}")

    builders = [
        build_day02, build_day03, build_day04, build_day05,
        build_day06, build_day07, build_day08, build_day09, build_day10,
    ]
    for fn in builders:
        path = fn()
        print(f"[OK] Generated: {path.name}")


if __name__ == "__main__":
    main()
