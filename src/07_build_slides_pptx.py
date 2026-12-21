"""Generate editable 16:9 native PowerPoint slides (G36/slides/G36_Slides.pptx)
strictly aligned with G36_Slides.html, test_results.txt, and R/Python outputs.

Run via:
    uv run --with python-pptx python src/07_build_slides_pptx.py
"""
from pathlib import Path
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.oxml.ns import qn
from pptx.util import Inches, Pt

ROOT = Path(__file__).resolve().parents[1]
ASSETS = ROOT / "G36" / "assets"
OUT_PPTX = ROOT / "G36" / "slides" / "G36_Slides.pptx"

PAPER = RGBColor(0xFF, 0xFD, 0xF8)
FOREST = RGBColor(0x0B, 0x4F, 0x4A)
FOREST_DEEP = RGBColor(0x07, 0x38, 0x34)
MINT = RGBColor(0xD7, 0xEF, 0xEA)
MINT_SOFT = RGBColor(0xED, 0xF8, 0xF5)
CORAL = RGBColor(0xD9, 0x5D, 0x39)
CORAL_SOFT = RGBColor(0xFF, 0xF5, 0xF2)
INK = RGBColor(0x13, 0x22, 0x20)
MUTED = RGBColor(0x55, 0x68, 0x64)
BORDER = RGBColor(0xCB, 0xE0, 0xDC)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)
TEAL_LIGHT = RGBColor(0x99, 0xF6, 0xE4)

FONT_TC = "Noto Sans TC"
FONT_NUM = "Plus Jakarta Sans"


def set_bg(slide, color: RGBColor) -> None:
    bg = slide.background
    fill = bg.fill
    fill.solid()
    fill.fore_color.rgb = color


def add_rect(slide, left, top, width, height, fill_color: RGBColor, line_color: RGBColor | None = None, radius=False):
    shape_type = MSO_SHAPE.ROUNDED_RECTANGLE if radius else MSO_SHAPE.RECTANGLE
    shp = slide.shapes.add_shape(shape_type, Inches(left), Inches(top), Inches(width), Inches(height))
    shp.fill.solid()
    shp.fill.fore_color.rgb = fill_color
    if line_color is not None:
        shp.line.color.rgb = line_color
        shp.line.width = Pt(1.2)
    else:
        shp.line.fill.background()
    if radius and len(shp.adjustments) > 0:
        shp.adjustments[0] = 0.04
    return shp


def add_text_box(
    slide,
    left,
    top,
    width,
    height,
    text="",
    font_size=18,
    bold=False,
    color=INK,
    font_name=FONT_TC,
    align=PP_ALIGN.LEFT,
    valign=MSO_ANCHOR.TOP,
):
    tb = slide.shapes.add_textbox(Inches(left), Inches(top), Inches(width), Inches(height))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = valign
    tf.margin_left = Inches(0.05)
    tf.margin_right = Inches(0.05)
    tf.margin_top = Inches(0.03)
    tf.margin_bottom = Inches(0.03)
    p = tf.paragraphs[0]
    p.alignment = align
    run = p.add_run()
    run.text = text
    run.font.name = font_name
    run.font.size = Pt(font_size)
    run.font.bold = bold
    run.font.color.rgb = color
    return tb


def add_bullets(slide, left, top, width, height, items: list[tuple[str, str]], font_size=18, space_after=10):
    tb = slide.shapes.add_textbox(Inches(left), Inches(top), Inches(width), Inches(height))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.margin_left = Inches(0.06)
    tf.margin_right = Inches(0.06)
    tf.margin_top = Inches(0.04)
    tf.margin_bottom = Inches(0.04)
    for idx, (lead, body) in enumerate(items):
        p = tf.paragraphs[0] if idx == 0 else tf.add_paragraph()
        p.space_after = Pt(space_after)
        p.line_spacing = 1.25
        r0 = p.add_run()
        r0.text = "• "
        r0.font.name = FONT_TC
        r0.font.size = Pt(font_size)
        r0.font.bold = True
        r0.font.color.rgb = FOREST
        if lead:
            r1 = p.add_run()
            r1.text = lead + "："
            r1.font.name = FONT_TC
            r1.font.size = Pt(font_size)
            r1.font.bold = True
            r1.font.color.rgb = INK
        r2 = p.add_run()
        r2.text = body
        r2.font.name = FONT_TC
        r2.font.size = Pt(font_size)
        r2.font.color.rgb = INK
    return tb


def add_picture_with_alt(slide, img_path: Path, left, top, max_w, max_h, alt_text: str):
    pic = slide.shapes.add_picture(str(img_path), Inches(left), Inches(top))
    iw, ih = pic.width, pic.height
    scale = min(Inches(max_w) / iw, Inches(max_h) / ih)
    pic.width = int(iw * scale)
    pic.height = int(ih * scale)
    pic.left = int(Inches(left) + (Inches(max_w) - pic.width) / 2)
    pic.top = int(Inches(top) + (Inches(max_h) - pic.height) / 2)
    c_nv_pr = pic._element.xpath("./p:nvPicPr/p:cNvPr")[0]
    c_nv_pr.set("descr", alt_text)
    return pic


def add_header_footer(slide, kicker: str, title: str, lead: str, footer_src: str, page_num: int):
    set_bg(slide, PAPER)
    add_text_box(slide, 0.65, 0.35, 7.5, 0.32, kicker, font_size=13, bold=True, color=FOREST)
    add_text_box(slide, 0.65, 0.68, 12.0, 0.65, title, font_size=30, bold=True, color=INK)
    add_text_box(slide, 0.65, 1.32, 12.0, 0.42, lead, font_size=16, bold=False, color=MUTED)
    add_rect(slide, 0.65, 1.78, 12.03, 0.025, BORDER)
    add_rect(slide, 0.65, 6.86, 12.03, 0.018, BORDER)
    add_text_box(slide, 0.65, 6.94, 10.6, 0.35, footer_src, font_size=12, color=MUTED)
    add_text_box(slide, 11.4, 6.94, 1.28, 0.35, f"{page_num:02d} / 12", font_size=13, bold=True, color=INK, font_name=FONT_NUM, align=PP_ALIGN.RIGHT)


def set_notes(slide, notes: str):
    slide.notes_slide.notes_text_frame.text = notes


def build_deck() -> None:
    prs = Presentation()
    prs.slide_width = Inches(13.3333)
    prs.slide_height = Inches(7.5)
    blank = prs.slide_layouts[6]

    # === SLIDE 01: COVER ===
    s1 = prs.slides.add_slide(blank)
    set_bg(s1, PAPER)
    add_rect(s1, 0, 0, 5.4, 7.5, FOREST)
    add_text_box(s1, 0.65, 0.65, 4.2, 0.4, "115-1 程式設計與統計軟體 ｜ 第 36 組（G36）", font_size=14, bold=True, color=TEAL_LIGHT)
    add_text_box(s1, 0.65, 1.35, 4.3, 2.7, "熱門站點\n也更容易\n沒車嗎？", font_size=44, bold=True, color=WHITE)
    add_text_box(
        s1,
        0.65,
        4.35,
        4.2,
        1.4,
        "臺北市 YouBike 2.0 使用熱度與歷史供需等級實證分析——以完整公開交易、官方日曆、區界與跨語言測試回答一個具體問題。",
        font_size=16,
        color=MINT_SOFT,
    )
    add_text_box(
        s1,
        0.65,
        6.15,
        4.3,
        0.95,
        "研究期間：2026 年 6 月（30 日）｜ Python 3.12.16 ＋ R 4.6.1\n組員：吳家旭（組長）、陽浩鈞、李宇澤、林晉全（統二）",
        font_size=13,
        color=TEAL_LIGHT,
    )
    # Right side hero + 4 mini cards
    add_rect(s1, 5.85, 0.55, 6.85, 2.15, WHITE, BORDER, radius=True)
    add_text_box(s1, 6.15, 0.72, 6.2, 0.35, "全月公開成功借車紀錄", font_size=15, bold=True, color=FOREST)
    add_text_box(s1, 6.15, 1.08, 6.2, 0.95, "6,309,401", font_size=54, bold=True, color=INK, font_name=FONT_NUM)
    add_text_box(s1, 6.15, 2.12, 6.2, 0.4, "配對 1,747 站供需等級（交易筆數涵蓋率 99.77%）", font_size=15, color=MUTED)

    mini_data = [
        (5.85, 2.95, "放假 vs. 辦公日均差", "p = 0.285", "−24,694 次／日，區間含 0", False),
        (9.4, 2.95, "中／高見車強度中位數", "6.43 vs 3.48", "Mann–Whitney p ≈ 3.7e-6", True),
        (5.85, 4.82, "兩種排名前十名重疊", "僅 3 站", "總量 vs. 每車柱強度差異大", False),
        (9.4, 4.82, "可重現測試與重跑", "16 / 16 通過", "含 BUG-03 敏感度、U01 與 U02", False),
    ]
    for x, y, lbl, val, sub, hi in mini_data:
        add_rect(s1, x, y, 3.3, 1.65, CORAL_SOFT if hi else WHITE, CORAL if hi else BORDER, radius=True)
        add_text_box(s1, x + 0.2, y + 0.16, 2.9, 0.32, lbl, font_size=14, bold=True, color=CORAL if hi else FOREST)
        add_text_box(s1, x + 0.2, y + 0.52, 2.9, 0.55, val, font_size=28, bold=True, color=INK, font_name=FONT_NUM)
        add_text_box(s1, x + 0.2, y + 1.15, 2.9, 0.35, sub, font_size=13, color=MUTED)

    add_text_box(s1, 5.85, 6.88, 5.4, 0.35, "臺北市 YouBike 使用熱度與歷史供需等級分析", font_size=13, color=MUTED)
    add_text_box(s1, 11.4, 6.88, 1.28, 0.35, "01 / 12", font_size=13, bold=True, color=INK, font_name=FONT_NUM, align=PP_ALIGN.RIGHT)
    set_notes(s1, "第 36 組（G36）組員：吳家旭、陽浩鈞、李宇澤、林晉全。以 2026 年 6 月 630 萬筆完整公開紀錄與官方供需等級，檢驗熱門站點與見車難度之間的關係。")

    # === SLIDE 02: PROBLEM & SCOPE ===
    s2 = prs.slides.add_slide(blank)
    add_header_footer(
        s2,
        "01 ｜ 題目與動機",
        "高租借量，不等於容易沒車",
        "把「成功借出幾次」與「歷史上有沒有車可借」分開衡量，避免用單一總量誤判調度壓力。",
        "來源：臺北市政府交通局租借紀錄、資訊局見車／見位統計",
        2,
    )
    add_rect(s2, 0.65, 2.05, 5.85, 3.55, MINT_SOFT, FOREST, radius=True)
    add_text_box(s2, 0.9, 2.25, 5.3, 0.35, "使用熱度（需求側結果）", font_size=14, bold=True, color=FOREST)
    add_text_box(s2, 0.9, 2.62, 5.3, 0.48, "成功完成的借車交易", font_size=22, bold=True, color=INK)
    add_bullets(
        s2,
        0.9,
        3.2,
        5.3,
        2.2,
        [
            ("月租借總量", "反映服務人次規模（次／月）。"),
            ("每車柱租借強度", "總量 ÷ 30 ÷ 車柱數（次／車柱／日），另附實際有交易天數指標。"),
            ("基準對照", "同時保留兩種排名，比較服務規模與車柱負荷。"),
        ],
        font_size=17,
    )
    add_rect(s2, 6.83, 2.05, 5.85, 3.55, CORAL_SOFT, CORAL, radius=True)
    add_text_box(s2, 7.08, 2.25, 5.3, 0.35, "歷史供需（供給側等級）", font_size=14, bold=True, color=CORAL)
    add_text_box(s2, 7.08, 2.62, 5.3, 0.48, "官方見車／見位分級", font_size=22, bold=True, color=INK)
    add_bullets(
        s2,
        7.08,
        3.2,
        5.3,
        2.2,
        [
            ("官方分級定義", "營運時段（06:00–23:59）有車／有位比例分級（高／中／低）。"),
            ("嚴守資料邊界", "絕不把有序類別轉造成假百分比或未來缺車率。"),
            ("配對檢驗", "以同月 1,747 個配對站點檢驗兩者探索性關聯。"),
        ],
        font_size=17,
    )
    add_rect(s2, 0.65, 5.85, 12.03, 0.8, WHITE, BORDER, radius=True)
    add_text_box(
        s2,
        0.9,
        5.95,
        11.5,
        0.6,
        "研究範圍控制：專注於「2026 年 6 月可驗證歷史分析」，明確排除無歷史快照可支持的「未來 30 分鐘即時缺車預測」。",
        font_size=17,
        bold=True,
        color=FOREST_DEEP,
        valign=MSO_ANCHOR.MIDDLE,
    )
    set_notes(s2, "先釐清問題與範圍邊界：借車量只代表已成功交易次數，未包含無車離開的未滿足需求，因此不誇張做即時預測。")

    # === SLIDE 03: DATA & WORKFLOW ===
    s3 = prs.slides.add_slide(blank)
    add_header_footer(
        s3,
        "02 ｜ 資料與方法（1/2）",
        "五份官方資料 × 兩個獨立來源",
        "保守將臺北市府各局處計為 1 個地方來源，加上行政院人事行政總處構成獨立驗證。",
        "來源：data/source_manifest.json（皆為政府資料開放授權條款第 1 版）",
        3,
    )
    ds_items = [
        ("來源 1｜交通局", "月租借紀錄", "6,309,401 筆整點交易", False),
        ("來源 1｜資訊局", "見車率等級", "1,752 站・高/中/低", False),
        ("來源 1｜資訊局", "見位率等級", "1,752 站・一對一合併", False),
        ("來源 1｜民政局", "臺北市區界圖", "TWD97 轉 WGS84", False),
        ("獨立來源 2｜人事總處", "官方辦公日曆", "21 辦公日 / 9 放假日", True),
    ]
    for i, (org, name, meta, indep) in enumerate(ds_items):
        x = 0.65 + i * 2.44
        add_rect(s3, x, 2.05, 2.28, 1.85, CORAL_SOFT if indep else WHITE, CORAL if indep else BORDER, radius=True)
        add_text_box(s3, x + 0.14, 2.2, 2.0, 0.35, org, font_size=13, bold=True, color=CORAL if indep else FOREST)
        add_text_box(s3, x + 0.14, 2.62, 2.0, 0.45, name, font_size=19, bold=True, color=INK)
        add_text_box(s3, x + 0.14, 3.18, 2.0, 0.55, meta, font_size=14, color=MUTED)

    steps = [
        ("STEP 01｜PYTHON", "SHA-256 驗證與分塊", "250,000 列分塊讀取 735 MB CSV，整點彙總不爆記憶體。", False),
        ("STEP 02｜PYTHON", "嚴格鍵值整合", "NFKC 標準化與 many_to_one 防呆；保留 active_days 與區界。", False),
        ("STEP 03｜R 4.6.1", "推論與敏感度分析", "Welch t、7 天區塊重抽樣、HAC、Mann–Whitney 與營運日檢定。", True),
        ("STEP 04｜PYTHON", "跨語言核對與離線頁", "SciPy 獨立核對 R 數值，輸出單檔離線互動儀表板。", False),
    ]
    for i, (num, stitle, desc, is_r) in enumerate(steps):
        x = 0.65 + i * 3.05
        add_rect(s3, x, 4.2, 2.88, 2.35, MINT_SOFT if is_r else WHITE, FOREST if is_r else BORDER, radius=True)
        add_text_box(s3, x + 0.18, 4.38, 2.52, 0.32, num, font_size=13, bold=True, color=FOREST, font_name=FONT_NUM)
        add_text_box(s3, x + 0.18, 4.78, 2.52, 0.45, stitle, font_size=20, bold=True, color=INK)
        add_text_box(s3, x + 0.18, 5.32, 2.52, 1.05, desc, font_size=15, color=MUTED)
    set_notes(s3, "說明 5 份資料如何整合為 2 個獨立來源，並分工給 Python 清理核對與本機 R 4.6.1 執行統計推論。")

    # === SLIDE 04: DATA QUALITY AUDIT ===
    s4 = prs.slides.add_slide(blank)
    add_header_footer(
        s4,
        "02 ｜ 資料與方法（2/2）",
        "筆數配對率 99.77%，不猜測修補站名",
        "透明保留 15 個未配對站名與整點時間限制，防止強制模糊比對扭曲結果。",
        "來源：data/processed/quality_report.json、unmatched_stations.csv、supply_without_rental_match.csv",
        4,
    )
    add_rect(s4, 0.65, 2.05, 4.5, 4.55, MINT_SOFT, FOREST, radius=True)
    add_text_box(s4, 0.9, 2.28, 4.0, 0.35, "按成功借車筆數計算", font_size=15, bold=True, color=FOREST)
    add_text_box(s4, 0.9, 2.7, 4.0, 1.0, "99.77%", font_size=54, bold=True, color=INK, font_name=FONT_NUM)
    add_bullets(
        s4,
        0.9,
        3.85,
        4.0,
        2.5,
        [
            ("1,747 / 1,762", "個租借站名精確配對供需表。"),
            ("保留 _1／_2 後綴", "區分同一捷運站不同出口。"),
            ("不整列去重", "官方時間分鐘全為 00，同站同時多列為不同真實交易。"),
        ],
        font_size=16,
    )
    add_rect(s4, 5.4, 2.05, 7.28, 4.55, CORAL_SOFT, CORAL, radius=True)
    add_text_box(s4, 5.68, 2.28, 6.7, 0.35, "未配對 15 站（14,775 筆｜0.234%）人工查核", font_size=15, bold=True, color=CORAL)
    add_text_box(s4, 5.68, 2.68, 6.7, 0.5, "為什麼有站點對不上？", font_size=24, bold=True, color=INK)
    add_bullets(
        s4,
        5.68,
        3.3,
        6.7,
        2.3,
        [
            ("5 站（14,041 筆，佔 95.03%）", "官方匯出罕見字（瑠、廍、舘）變 ?（如 ?公公園 ↔ 瑠公公園）。"),
            ("6 站（699 筆，4.73%）", "月中新設或供需快照未收錄站點。"),
            ("4 站（35 筆，0.24%）", "維修中心、服務中心與放置場。"),
        ],
        font_size=17,
    )
    add_rect(s4, 5.68, 5.7, 6.7, 0.65, WHITE, CORAL, radius=True)
    add_text_box(
        s4,
        5.82,
        5.75,
        6.45,
        0.55,
        "處理原則：保留於全市總量，供需分組排除並公開 unmatched_stations.csv。",
        font_size=15,
        bold=True,
        color=CORAL,
        valign=MSO_ANCHOR.MIDDLE,
    )
    set_notes(s4, "強調人工查核 15+5 未配對站點的發現（95% 來自罕見字問號），以及嚴格不強制模糊比對的資料品質原則。")

    # === SLIDE 05: RESULTS 1 - HOTSPOTS & HOURLY ===
    s5 = prs.slides.add_slide(blank)
    add_header_footer(
        s5,
        "03 ｜ 展示與成果（1/4）",
        "公館二號出口居冠，辦公日呈雙峰節奏",
        "時段平均除以各日別實際天數（21 vs 9 天），避免總量比較偏差。",
        "來源：臺北市政府交通局 2026 年 6 月租借紀錄（n = 6,309,401）與人事行政總處辦公日曆",
        5,
    )
    add_rect(s5, 0.65, 2.02, 5.85, 4.6, WHITE, BORDER, radius=True)
    add_picture_with_alt(
        s5,
        ASSETS / "top_stations.png",
        0.8,
        2.12,
        5.55,
        3.7,
        "2026 年 6 月 YouBike 租借量前十名水平長條圖，捷運公館站 2 號出口居冠。",
    )
    add_text_box(s5, 0.85, 5.95, 3.8, 0.5, "月借車量最高：捷運公館站(2號出口)", font_size=16, bold=True, color=INK)
    add_text_box(s5, 4.65, 5.95, 1.65, 0.5, "39,298 次／月", font_size=16, bold=True, color=FOREST, align=PP_ALIGN.RIGHT)

    add_rect(s5, 6.83, 2.02, 5.85, 4.6, WHITE, BORDER, radius=True)
    add_picture_with_alt(
        s5,
        ASSETS / "hourly_pattern.png",
        6.98,
        2.12,
        5.55,
        3.7,
        "辦公日與放假日每小時平均租借量折線圖，辦公日呈現 8 時與 17 至 18 時雙峰。",
    )
    add_text_box(s5, 7.03, 5.95, 3.7, 0.5, "辦公日高峰：8 時與 17–18 時", font_size=16, bold=True, color=INK)
    add_text_box(s5, 10.6, 5.95, 1.88, 0.5, "~20,149 次／時／日", font_size=16, bold=True, color=FOREST, align=PP_ALIGN.RIGHT)
    set_notes(s5, "說明總量前十名與分時結構：辦公日尖峰明確落在早上 8 時與傍晚 17–18 時，放假日則呈午後單峰。")

    # === SLIDE 06: RESULTS 2 - DAY TYPE UNCERTAINTY ===
    s6 = prs.slides.add_slide(blank)
    add_header_footer(
        s6,
        "03 ｜ 展示與成果（2/4）",
        "放假日平均較低，但差異區間皆包含零",
        "以 30 個「日曆日」為分析單位，不把 630 萬筆交易誤當作獨立樣本。",
        "來源：R 4.6.1 實際輸出 results/welch_test.csv、block_bootstrap.csv（5,000 次）、hac_model.csv",
        6,
    )
    add_rect(s6, 0.65, 2.0, 5.85, 3.85, WHITE, BORDER, radius=True)
    add_picture_with_alt(
        s6,
        ASSETS / "daily_trend.png",
        0.8,
        2.08,
        5.55,
        3.15,
        "2026 年 6 月每日租借量波動折線圖，金色圓點標示 9 天官方放假日。",
    )
    add_text_box(s6, 0.85, 5.32, 4.3, 0.42, "辦公日均 217,722 vs. 放假日均 193,027 次", font_size=15, bold=True, color=INK)
    add_text_box(s6, 5.1, 5.32, 1.2, 0.42, "n = 30 日", font_size=15, bold=True, color=FOREST, align=PP_ALIGN.RIGHT)

    add_rect(s6, 6.83, 2.0, 5.85, 3.85, WHITE, BORDER, radius=True)
    add_picture_with_alt(
        s6,
        ASSETS / "uncertainty.png",
        6.98,
        2.08,
        5.55,
        3.15,
        "Welch t 與 7 天循環區塊重抽樣 95% 信賴區間圖，兩條區間皆跨過零線。",
    )
    add_text_box(s6, 7.03, 5.32, 3.85, 0.42, "Welch p = 0.285，兩種 95% 區間均含 0", font_size=15, bold=True, color=INK)
    add_text_box(s6, 10.9, 5.32, 1.58, 0.42, "−24,694 次／日", font_size=15, bold=True, color=CORAL, align=PP_ALIGN.RIGHT)

    add_rect(s6, 0.65, 6.0, 12.03, 0.68, CORAL_SOFT, CORAL, radius=True)
    add_text_box(
        s6,
        0.88,
        6.06,
        11.6,
        0.56,
        "謹慎推論：單月資料不足以支持穩定的平均差異，也不能說兩組完全相同；Newey–West (lag=3) 趨勢模型亦不顯著（p = 0.538）。",
        font_size=16,
        bold=True,
        color=INK,
        valign=MSO_ANCHOR.MIDDLE,
    )
    set_notes(s6, "強調以日為分析單位（n=30），不把 630 萬筆交易當獨立樣本；加上區塊重抽樣與 HAC 檢定，誠實呈現不確定性。")

    # === SLIDE 07: RESULTS 3 - SUPPLY VS INTENSITY ===
    s7 = prs.slides.add_slide(blank)
    add_header_footer(
        s7,
        "03 ｜ 展示與成果（3/4）",
        "中見車組的每車柱租借強度顯著較高",
        "高見車 1,705 站 vs. 中見車 42 站（全月無「低」見車分類），屬探索性關聯。",
        "來源：results/station_test.csv、data/processed/district_boundaries.json（群組不平衡且存在地理相依，未證明因果）",
        7,
    )
    add_rect(s7, 0.65, 2.02, 5.85, 4.6, WHITE, BORDER, radius=True)
    add_picture_with_alt(
        s7,
        ASSETS / "supply_comparison.png",
        0.8,
        2.12,
        5.55,
        3.7,
        "高見車與中見車組每車柱日租借強度箱形圖，中見車中位數 6.43 高於高見車 3.48。",
    )
    add_text_box(s7, 0.85, 5.95, 3.9, 0.5, "強度中位數：中見車 6.43 vs. 高見車 3.48", font_size=16, bold=True, color=INK)
    add_text_box(s7, 4.8, 5.95, 1.5, 0.5, "p ≈ 3.7e-6", font_size=16, bold=True, color=FOREST, align=PP_ALIGN.RIGHT)

    add_rect(s7, 6.83, 2.02, 5.85, 4.6, WHITE, BORDER, radius=True)
    add_picture_with_alt(
        s7,
        ASSETS / "station_map.png",
        6.98,
        2.12,
        5.55,
        3.7,
        "臺北市 12 行政區 YouBike 站點與歷史見車等級空間分布圖。",
    )
    add_text_box(s7, 7.03, 5.95, 3.55, 0.5, "42 個中見車站點空間分布（WGS84）", font_size=16, bold=True, color=INK)
    add_text_box(s7, 10.6, 5.95, 1.88, 0.5, "rank-biserial = −0.417", font_size=15, bold=True, color=FOREST, align=PP_ALIGN.RIGHT)
    set_notes(s7, "說明高／中見車兩組的強度分布差異，同時交待群組極度不平衡（1,705 vs 42）與地理相依限制。")

    # === SLIDE 08: RESULTS 4 - BASELINE & PROTOTYPE ===
    s8 = prs.slides.add_slide(blank)
    add_header_footer(
        s8,
        "03 ｜ 展示與成果（4/4）",
        "總量與強度前十名，只有三站重疊",
        "兩種指標回答不同營運問題，已整合於完全離線互動儀表板。",
        "來源：results/baseline_comparison.csv（n = 1,747 站）、G36/index.htm",
        8,
    )
    add_rect(s8, 0.65, 2.02, 5.1, 4.6, MINT_SOFT, FOREST, radius=True)
    add_text_box(s8, 0.9, 2.22, 4.6, 0.35, "簡單基準 vs. 容量標準化", font_size=14, bold=True, color=FOREST)
    add_text_box(s8, 0.9, 2.6, 4.6, 0.8, "僅 3 / 10 重疊", font_size=38, bold=True, color=CORAL, font_name=FONT_NUM)
    add_bullets(
        s8,
        0.9,
        3.48,
        4.6,
        2.2,
        [
            ("Spearman 相關 = 0.809", "但前十名 Jaccard 僅 0.176。"),
            ("共同上榜 3 站", "科技大樓、東門(5號出口)、永春(2號出口)。"),
            ("離線原型操作", "支援搜尋、行政區／等級篩選、點選地圖與無結果提示。"),
        ],
        font_size=16,
    )
    add_rect(s8, 0.9, 5.82, 4.6, 0.58, WHITE, FOREST, radius=True)
    add_text_box(s8, 1.02, 5.86, 4.35, 0.5, "局部篩選僅更新站點區，全市統計面板維持完整資料。", font_size=14, bold=True, color=FOREST_DEEP, valign=MSO_ANCHOR.MIDDLE)

    add_rect(s8, 6.0, 2.02, 6.68, 4.6, WHITE, BORDER, radius=True)
    add_picture_with_alt(
        s8,
        ASSETS / "dashboard_preview.png",
        6.15,
        2.12,
        6.38,
        3.72,
        "離線單檔互動儀表板 G36/index.htm 操作畫面截圖，包含指標卡片、每日趨勢與站點篩選。",
    )
    add_text_box(s8, 6.2, 5.95, 4.6, 0.5, "離線單檔 HTML 儀表板（免網路、免 API 金鑰）", font_size=16, bold=True, color=INK)
    add_text_box(s8, 10.8, 5.95, 1.65, 0.5, "G36/index.htm", font_size=15, bold=True, color=FOREST, align=PP_ALIGN.RIGHT)
    set_notes(s8, "對照簡單基準「月總量」與「每車柱日均強度」，兩者前十名僅 3 站重疊，並展示可離線操作的 G36/index.htm 原型。")

    # === SLIDE 09: VERIFICATION 1 - TESTS & SKILL ===
    s9 = prs.slides.add_slide(blank)
    add_header_footer(
        s9,
        "04 ｜ 驗證與 AI 協作（1/2）",
        "16 項自動測試 ＋ 同一技能 3 組實測",
        "不把 AI 自己說「已通過」當結論，以已知答案、邊界反例與跨語言容差驗收。",
        "來源：tests/test_core.py、docs/test_results.txt、docs/skills/youbike-data-quality-check/SKILL.md",
        9,
    )
    add_rect(s9, 0.65, 2.05, 5.85, 4.5, WHITE, BORDER, radius=True)
    add_text_box(s9, 0.9, 2.25, 5.3, 0.35, "計算與邊界驗證（16 / 16 通過）", font_size=14, bold=True, color=FOREST)
    add_text_box(s9, 0.9, 2.62, 5.3, 0.48, "跨語言獨立核對", font_size=22, bold=True, color=INK)
    add_bullets(
        s9,
        0.9,
        3.22,
        5.3,
        3.1,
        [
            ("小例子手算核對", "A 站 12 時 2 筆、13 時 1 筆、B 站 12 時 1 筆 → 總數 4。"),
            ("R vs. Python SciPy", "Welch t（1e-9）、p（1e-10）、active_days 敏感度全數吻合。"),
            ("總數守恆", "衍生表加總嚴格等於 6,309,401 筆、30 日。"),
        ],
        font_size=18,
    )

    add_rect(s9, 6.83, 2.05, 5.85, 4.5, MINT_SOFT, FOREST, radius=True)
    add_text_box(s9, 7.08, 2.25, 5.3, 0.35, "可重用 Skill：youbike-data-quality-check", font_size=14, bold=True, color=FOREST)
    add_text_box(s9, 7.08, 2.62, 5.3, 0.48, "拒絕髒資料進入合併", font_size=22, bold=True, color=INK)
    add_bullets(
        s9,
        7.08,
        3.22,
        5.3,
        3.1,
        [
            ("正常案例", "官方 1,752 站 → Exit 0（status: pass）。"),
            ("異常 A（重複 ID）", "偵測重複 stop_id → Exit 2（中止合併）。"),
            ("異常 B（非數值容量）", "輸入 capacity=\"abc\" → Exit 2（拒絕）。"),
        ],
        font_size=18,
    )
    set_notes(s9, "展示 16 項核心與邊界單元測試（含手算例、SciPy 跨語言容差與 BUG-03 測試）以及 Skill 3 組真實案例。")

    # === SLIDE 10: VERIFICATION 2 - HUMAN REVIEW, U01 & U02 ===
    s10 = prs.slides.add_slide(blank)
    add_header_footer(
        s10,
        "04 ｜ 驗證與 AI 協作（2/2）",
        "Prompt 評量 10/10 ＋ 真人審查與重跑",
        "嚴格區分「AI 自修」與「學生審查修改」，並完成獨立冷啟動重跑與試用修正。",
        "來源：docs/AI_WORKFLOW.md、docs/actual_debug_record.md、docs/U01_INDEPENDENT_RERUN.md、docs/U02_USER_TEST_FORM.md",
        10,
    )
    add_rect(s10, 0.65, 2.05, 3.8, 4.5, MINT_SOFT, FOREST, radius=True)
    add_text_box(s10, 0.88, 2.25, 3.35, 0.35, "附錄 B Prompt 品質評量", font_size=14, bold=True, color=FOREST)
    add_text_box(s10, 0.88, 2.7, 3.35, 0.85, "2 → 10", font_size=46, bold=True, color=INK, font_name=FONT_NUM)
    add_bullets(
        s10,
        0.88,
        3.68,
        3.35,
        2.6,
        [
            ("修訂前（2/10）", "口語發散、無邊界與驗收規格。"),
            ("修訂後（10/10）", "納入指引頁碼、環境限制與真實測試門檻。"),
        ],
        font_size=16,
    )

    add_rect(s10, 4.7, 2.05, 3.9, 4.5, WHITE, BORDER, radius=True)
    add_text_box(s10, 4.93, 2.25, 3.45, 0.35, "真人審查與修正（李宇澤）", font_size=14, bold=True, color=FOREST)
    add_text_box(s10, 4.93, 2.65, 3.45, 0.45, "揪出三項真實缺口", font_size=21, bold=True, color=INK)
    add_bullets(
        s10,
        4.93,
        3.22,
        3.45,
        3.1,
        [
            ("BUG-02 & AUDIT-01", "保護正式 renv.lock，補齊空白站名／容量防呆（ff5c4584）。"),
            ("BUG-03", "揭露 39 站未滿 30 天分母偏差（樹德公園 1.57→3.37），補 active_days 與 R 敏感度（p=1.25e-6）。"),
        ],
        font_size=15,
    )

    add_rect(s10, 8.85, 2.05, 3.83, 4.5, CORAL_SOFT, CORAL, radius=True)
    add_text_box(s10, 9.08, 2.25, 3.4, 0.35, "獨立重跑（U01）與試用（U02）", font_size=14, bold=True, color=CORAL)
    add_text_box(s10, 9.08, 2.65, 3.4, 0.45, "全新資料夾零誤差", font_size=21, bold=True, color=INK)
    add_bullets(
        s10,
        9.08,
        3.22,
        3.4,
        3.1,
        [
            ("U01（李宇澤）", "空白環境重跑 9 步驟通過，統計 max_abs_diff = 0。"),
            ("U02（試用者 P1）", "4/4 任務與判讀全對；依建議修正步驟 3 空圖表與橫軸四捨五入。"),
        ],
        font_size=16,
    )
    set_notes(s10, "詳述附錄 B Prompt 2→10 評量、李宇澤發現之 BUG-02/AUDIT-01/BUG-03 真實修正，以及 U01 獨立重跑與 U02 試用結果。")

    # === SLIDE 11: CONCLUSIONS & LIMITATIONS ===
    s11 = prs.slides.add_slide(blank)
    add_header_footer(
        s11,
        "05 ｜ 結論與限制（1/2）",
        "結論有界線，誠實揭露四項限制",
        "所有推論嚴守單月歷史觀察資料所能支持的範圍，不誇大因果與預測能力。",
        "參考原則：ASA Ethical Guidelines for Statistical Practice [2]",
        11,
    )
    add_rect(s11, 0.65, 2.05, 5.85, 4.5, MINT_SOFT, FOREST, radius=True)
    add_text_box(s11, 0.9, 2.25, 5.3, 0.35, "本研究可以支持的發現", font_size=14, bold=True, color=FOREST)
    add_text_box(s11, 0.9, 2.62, 5.3, 0.48, "三大核心結論", font_size=22, bold=True, color=INK)
    add_bullets(
        s11,
        0.9,
        3.22,
        5.3,
        3.1,
        [
            ("定義影響排名", "總量與每車柱強度前十名僅 3 站重疊。"),
            ("日別差異未定", "放假日平均較低，但 95% 區間跨零，須更多月份確認。"),
            ("供需存在探索關聯", "中見車組每車柱強度中位數較高（6.43 vs. 3.48）。"),
        ],
        font_size=18,
    )

    add_rect(s11, 6.83, 2.05, 5.85, 4.5, WHITE, BORDER, radius=True)
    add_text_box(s11, 7.08, 2.25, 5.3, 0.35, "資料與方法限制（未來延伸方向）", font_size=14, bold=True, color=FOREST)
    add_text_box(s11, 7.08, 2.62, 5.3, 0.48, "四項誠實限制", font_size=22, bold=True, color=INK)
    add_bullets(
        s11,
        7.08,
        3.22,
        5.3,
        3.1,
        [
            ("單月與營業天數", "僅 2026-06（30 日），其中 39 站未滿 30 天已補 active_days 敏感度檢定。"),
            ("未滿足需求缺失", "無車可借而離開者不出現在交易紀錄中。"),
            ("僅有整點與等級", "無法重建分鐘騎乘時長或確切缺車率。"),
            ("未來延伸", "納入多月資料、氣象觀測與歷史即時庫存快照。"),
        ],
        font_size=17,
    )
    set_notes(s11, "總結三大實證發現與四項研究限制（含 39 站未滿 30 天營業天數限制），守住統計倫理邊界。")

    # === SLIDE 12: TEAM, LINKS & LICENSE ===
    s12 = prs.slides.add_slide(blank)
    add_header_footer(
        s12,
        "05 ｜ 結論與限制（2/2）",
        "團隊分工、重現入口與授權聲明",
        "第 36 組（G36）每人負責一項可查核產出並循環交叉審查；私密同意書與反思隔離繳交。",
        "註：第 36 組（G36）同版提供 PPTX／PDF／HTML；附錄 D 授權表與個人反思採私密收件區隔離繳交",
        12,
    )
    roles = [
        ("1. 問題與統計設計", "負責人：林晉全 ｜ 審查人：李宇澤", "研究問題、指標設計、analysis/02_statistics.R、統計限制說明"),
        ("2. 資料與程式實作", "負責人：陽浩鈞 ｜ 審查人：林晉全", "Python 分塊清理整合、source_manifest.json、requirements.txt、renv.lock"),
        ("3. 測試與 AI 協作", "負責人：李宇澤（ff5c4584）｜ 審查人：吳家旭", "16 項測試、Skill 3 案例、Prompt 評量、BUG-02/AUDIT-01/BUG-03、U01 與 U02"),
        ("4. 整合與溝通（組長）", "負責人：吳家旭 ｜ 審查人：陽浩鈞", "G36/index.htm、報告 Word/PDF、簡報 PPTX/PDF、5–7 分鐘影片與授權清單"),
    ]
    for idx, (rtitle, rowner, rdesc) in enumerate(roles):
        col = idx % 2
        row = idx // 2
        x = 0.65 + col * 6.18
        y = 2.02 + row * 1.85
        add_rect(s12, x, y, 5.85, 1.68, MINT_SOFT, FOREST, radius=True)
        add_text_box(s12, x + 0.2, y + 0.14, 5.45, 0.36, rtitle, font_size=18, bold=True, color=FOREST_DEEP)
        add_text_box(s12, x + 0.2, y + 0.54, 5.45, 0.36, rowner, font_size=15, bold=True, color=INK)
        add_text_box(s12, x + 0.2, y + 0.94, 5.45, 0.62, rdesc, font_size=14, color=MUTED)

    add_rect(s12, 0.65, 5.86, 12.03, 0.72, WHITE, BORDER, radius=True)
    add_text_box(
        s12,
        0.88,
        5.92,
        11.6,
        0.6,
        "成果入口：GitHub albertyang0621/YouBike_Project ｜ 離線首頁 G36/index.htm ｜ 授權：程式碼 MIT ｜ 資料 政府資料開放授權第 1 版",
        font_size=15,
        bold=True,
        color=INK,
        valign=MSO_ANCHOR.MIDDLE,
    )
    set_notes(s12, "結尾展示 G36 四位成員（吳家旭、陽浩鈞、李宇澤、林晉全）的循環交叉審查分工、GitHub 與離線首頁入口及授權說明。")

    OUT_PPTX.parent.mkdir(parents=True, exist_ok=True)
    prs.save(OUT_PPTX)
    print(f"Wrote {OUT_PPTX} ({len(prs.slides)} slides)")


if __name__ == "__main__":
    build_deck()
