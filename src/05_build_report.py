"""Build G36/report/G36_Report.docx from actual saved results with native Word TOC field."""
from pathlib import Path
import json
import pandas as pd
from docx import Document
from docx.shared import Inches, Pt, RGBColor
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.enum.text import WD_ALIGN_PARAGRAPH

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "G36/report"


def add_toc_field(doc):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(4)
    p.paragraph_format.space_after = Pt(6)
    run = p.add_run()
    fld_begin = OxmlElement("w:fldChar")
    fld_begin.set(qn("w:fldCharType"), "begin")
    instr = OxmlElement("w:instrText")
    instr.set(qn("xml:space"), "preserve")
    instr.text = 'TOC \\o "1-2" \\h \\z \\u'
    fld_sep = OxmlElement("w:fldChar")
    fld_sep.set(qn("w:fldCharType"), "separate")
    placeholder = OxmlElement("w:t")
    placeholder.text = "（請在 Microsoft Word 中於此處按右鍵選「更新功能變數」→「更新整個目錄」，再匯出同版 PDF。）"
    fld_end = OxmlElement("w:fldChar")
    fld_end.set(qn("w:fldCharType"), "end")
    run._r.append(fld_begin)
    run._r.append(instr)
    run._r.append(fld_sep)
    run._r.append(placeholder)
    run._r.append(fld_end)


def enable_update_fields_on_open(doc):
    settings = doc.settings.element
    update = OxmlElement("w:updateFields")
    update.set(qn("w:val"), "true")
    settings.append(update)


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    p = ROOT / "data/processed"
    r = ROOT / "results"
    qa = json.loads((p / "quality_report.json").read_text(encoding="utf-8"))
    s = pd.read_csv(p / "station_summary.csv")
    w = pd.read_csv(r / "welch_test.csv").iloc[0]
    b = pd.read_csv(r / "block_bootstrap.csv").iloc[0]
    t = pd.read_csv(r / "station_test.csv").iloc[0]
    baseline = pd.read_csv(r / "baseline_comparison.csv").iloc[0]
    hac = pd.read_csv(r / "hac_model.csv")
    hac_hol = hac.loc[hac["term"] == "is_holiday"].iloc[0]

    doc = Document()
    enable_update_fields_on_open(doc)
    sec = doc.sections[0]
    sec.page_width = Inches(8.5)
    sec.page_height = Inches(11)
    sec.top_margin = sec.bottom_margin = sec.left_margin = sec.right_margin = Inches(1)
    sec.different_first_page_header_footer = True

    for name in ["Normal", "Title", "Subtitle", "Heading 1", "Heading 2", "Caption"]:
        st = doc.styles[name]
        st.font.name = "Times New Roman"
        st.font.color.rgb = RGBColor(0x14, 0x2B, 0x3A) if name in ["Title", "Heading 1", "Heading 2"] else RGBColor(0, 0, 0)
        st._element.get_or_add_rPr().rFonts.set(qn("w:eastAsia"), "Noto Sans CJK TC")
        st.font.size = Pt(
            18 if name == "Title" else
            14 if name == "Heading 1" else
            12.5 if name == "Heading 2" else
            11 if name == "Normal" else 10
        )
        st.paragraph_format.line_spacing = 1.15
        st.paragraph_format.space_after = Pt(5)
    doc.styles["Heading 1"].paragraph_format.space_before = Pt(10)
    doc.styles["Heading 2"].paragraph_format.space_before = Pt(6)
    for border in doc.styles["Title"].element.xpath("./w:pPr/w:pBdr/w:bottom"):
        border.set(qn("w:val"), "nil")

    hdr = sec.header.paragraphs[0]
    hdr_run = hdr.add_run("115-1 程式設計與統計軟體｜臺北市 YouBike 使用熱度與歷史供需等級分析")
    hdr_run.font.size = Pt(9)
    hdr_run.font.color.rgb = RGBColor(0x55, 0x55, 0x55)

    foot = sec.footer.paragraphs[0]
    foot.alignment = WD_ALIGN_PARAGRAPH.CENTER
    fr = foot.add_run("第 ")
    fr.font.size = Pt(9)
    field = OxmlElement("w:fldSimple")
    field.set(qn("w:instr"), "PAGE")
    foot._p.append(field)
    fr2 = foot.add_run(" 頁")
    fr2.font.size = Pt(9)

    def para(text):
        return doc.add_paragraph(text)

    def h1(text):
        return doc.add_heading(text, level=1)

    def h2(text):
        return doc.add_heading(text, level=2)

    def table(headers, rows):
        tab = doc.add_table(rows=1, cols=len(headers))
        tab.style = "Table Grid"
        for cell, text in zip(tab.rows[0].cells, headers):
            cell.text = str(text)
            for rr in cell.paragraphs[0].runs:
                rr.bold = True
                rr.font.size = Pt(9.5)
            shade = OxmlElement("w:shd")
            shade.set(qn("w:fill"), "EAEFF0")
            cell._tc.get_or_add_tcPr().append(shade)
        repeat = OxmlElement("w:tblHeader")
        repeat.set(qn("w:val"), "true")
        tab.rows[0]._tr.get_or_add_trPr().append(repeat)
        for row in rows:
            for cell, text in zip(tab.add_row().cells, row):
                cell.text = str(text)
                for pp in cell.paragraphs:
                    pp.paragraph_format.space_after = Pt(2.5)
                    pp.paragraph_format.line_spacing = 1.05
                    for rr in pp.runs:
                        rr.font.size = Pt(9.5)
        doc.add_paragraph()

    def figure(name, caption, width=5.9):
        doc.add_picture(str(ROOT / "G36/assets" / name), width=Inches(width))
        cp = doc.add_paragraph(caption, style="Caption")
        cp.alignment = WD_ALIGN_PARAGRAPH.CENTER

    # Cover Page
    doc.add_paragraph("115 學年度第 1 學期　程式設計與統計軟體期末專題報告", style="Subtitle")
    doc.add_paragraph("臺北市 YouBike 使用熱度與歷史供需等級分析", style="Title")
    para("結合公開租借紀錄、站點供需資料與官方辦公日曆的可重現統計分析與互動儀表板")
    para("")
    para("組別與公開署名：G36（第 36 組）｜ 吳家旭（組長）、陽浩鈞、李宇澤、林晉全")
    para("研究期間：2026 年 6 月 1 日至 6 月 30 日（n = 30 日；6,309,401 筆租借紀錄）")
    para("執行環境：macOS 14.7.6、Python 3.12.16（.venv）、R 4.6.1（renv 1.3.1）")
    para("版本資訊：依課程指引 v1.1 定稿版（2026-12-17｜final-v1.0，含 BUG-03、U01/U02 與 16 項測試）")
    para("GitHub 儲存庫：https://github.com/albertyang0621/YouBike_Project（版次標籤：final-v1.0）")

    # TOC Page
    doc.add_page_break()
    toc_title = doc.add_paragraph("目錄")
    toc_title.runs[0].bold = True
    toc_title.runs[0].font.size = Pt(15)
    add_toc_field(doc)

    # Main Content
    doc.add_page_break()
    h1("摘要")
    para(
        f"本研究整合臺北市政府交通局 YouBike 2.0 租借紀錄、資訊局歷史見車率與見位率統計、行政院人事行政總處官方辦公日曆及臺北市政府民政局行政區界圖，"
        f"分析 2026 年 6 月臺北市 YouBike 站點之使用熱度與供需特徵。資料處理以 Python 3.12.16 分塊（250,000 列）讀取並彙總全月 {qa['valid_rental_rows']:,} 筆紀錄；"
        f"統計推論於本機桌面 R 4.6.1 執行日別平均比較（Welch t、7 天循環區塊重抽樣、Newey–West HAC 模型）與站點供需分組檢定（Mann–Whitney U）。"
        f"結果顯示，全月租借量最高站點為「{s.iloc[0].station_key}」（{int(s.iloc[0].rent_count):,} 次）；放假日平均每日較辦公日少 {abs(w.difference):,.2f} 次，但兩種 95% 信賴區間皆包含零，"
        f"尚不足以支持穩定平均差異。配對站點（n = {qa['matched_station_names']:,}）中，中見車組之每車柱日均租借強度中位數（{t.median_medium:.3f}）高於高見車組（{t.median_high:.3f}），"
        f"且總量與強度排名前十名僅 {int(baseline.top10_overlap)} 站重疊。本專題已通過 16 項核心與邊界測試、3 組 Skill 驗證與非主要作者獨立重跑，並提供離線互動儀表板與完整重現腳本；結論限於單月整點成功交易，無法直接推估未滿足需求。"
    )
    para("可重現性聲明：本文所有統計數據、檢定結果、16 項自動化測試、U01 獨立重跑與 U02 使用者試用紀錄均來自隨附 Python 3.12.16 與 R 4.6.1 程式之實際執行結果；組員公開授權同意書（附錄 D）、組內互評與個人反思依規定另行提交至教師私密收件區，不納入公開檔案。")

    h1("1. 動機與研究問題")
    h2("1.1 使用者痛點與研究邊界")
    para("一般市民與通勤族在選擇 YouBike 站點時，常關心「哪裡最常有人使用」與「是否容易遇到無車可借」。然而高租借量反映的是成功完成的交易次數，見車等級則描述營運時段（06:00–23:59）站內維持至少一台車的歷史時間比例。本專題將發散的「短期缺車預測」構想收斂為「歷史使用熱度與供需等級分析」，明確排除未來 30 分鐘即時庫存預測、自動調度最佳化與逐分鐘事件重建。")
    h2("1.2 核心研究問題與驗收指標")
    table(
        ["研究問題", "分析單位與樣本數", "統計方法與比較基準"],
        [
            ["哪些站點最熱門？", f"各站點全月成功借車量（配對 n = {qa['matched_station_names']:,} 站）", "比較「月租借總量」簡單基準與「每車柱日均強度」（Spearman 相關、前十名 Jaccard）"],
            ["哪些時段較常借車？", "全市日期 × 整點時段（00–23 時，n = 30 日）", "依辦公日（21 天）與放假日（9 天）實際天數標準化平均時段流量"],
            ["放假日與辦公日是否不同？", "全市每日總借車量（n = 30 日）", "Welch t 檢定、7 天循環區塊重抽樣（5,000 次）、Newey–West（lag = 3）趨勢模型"],
            ["熱門程度與供需有何關聯？", f"同月配對站點（高見車 {int(t.n_high):,}、中見車 {int(t.n_medium)}）", "Mann–Whitney U 檢定與 rank-biserial 效果量比較兩組強度分布"],
        ],
    )

    h1("2. 資料蒐集、權利與實質整合")
    h2("2.1 多來源資料與授權清單")
    para("本研究整合 5 份具備不同資訊內容之官方公開資料集（表 2），皆採「政府資料開放授權條款第 1 版」。保守將臺北市各局處視為單一地方政府來源，加上行政院人事行政總處辦公日曆，構成 2 個彼此獨立來源並完成實質日期、站名與空間整合。每份原始檔之下載日期、網址、大小與 SHA-256 皆鎖定於 data/source_manifest.json，原始檔唯讀保存。")
    table(
        ["資料集名稱", "提供機關", "核心欄位與內容", "本案實際用途"],
        [
            ["YouBike 2.0 租借紀錄 [1]", "臺北市政府交通局", "借還時間（整點）、站名、時長、車種、infodate", "計算站點熱度、每日總量與整點時段彙總"],
            ["YouBike 見車率統計 [2]", "臺北市政府資訊局", "stop_id、站名、車柱容量、經緯度、見車等級", "供需分組、容量標準化與站名配對"],
            ["YouBike 見位率統計 [3]", "臺北市政府資訊局", "stop_id、位置與見位等級（高／中／低）", "與見車表一對一整合與還車狀況展示"],
            ["115 年辦公日曆表 [4]", "行政院人事行政總處", "西元日期、星期、是否放假（0/2）、備註", "依日期鍵區分辦公日（21）與放假日（9）"],
            ["臺北市區界圖 20220915 [5]", "臺北市政府民政局", "12 行政區界線（原座標 TWD97）", "轉 WGS84 供地圖底圖與行政區含點判定"],
        ],
    )
    h2("2.2 整合鍵設計、品質檢查與未配對站點查核")
    para("租借原始 ZIP 約 111 MB（解壓 CSV 約 735 MB），Python 以 250,000 列分塊讀取並以 many_to_one／one_to_one 強制防呆。公開時間分鐘值全為 00 且無交易唯一 ID，故不以整列相同去重。表 3 彙整清理結果；針對 15 個未配對租借站名（14,775 筆，0.234%）與 5 個供需未配對站點人工逐一核對，確認其中 5 站（14,041 筆，佔未配對 95.03%）源於官方匯出罕見字「瑠、廍、舘」失真為問號（如 `?公公園` 對應 `瑠公公園`），6 站（699 筆）為當月供需快照未收錄之一般站點，4 站（35 筆）為維修／服務中心。本案嚴守不猜測修補原則，完整保留於 unmatched_stations.csv 揭露。")
    table(
        ["檢查項目", "實際結果", "處理規則與品質說明"],
        [
            ["來源列數／保留列數", f"{qa['raw_rental_rows']:,} ／ {qa['valid_rental_rows']:,}", "全數保留有效成功交易，未以整列相同誤刪"],
            ["異常時間／空站名／月份外／日期不符", f"{qa['invalid_time']} ／ {qa['invalid_station_name']} ／ {qa['outside_target_month']} ／ {qa['infodate_disagrees_with_rent_date']}", "全數時間格式合法、皆落於 2026 年 6 月且與 infodate 一致"],
            ["租借站名數／供需站點數／成功配對", f"{qa['rental_station_names']:,} ／ {qa['supply_stations']:,} ／ {qa['matched_station_names']:,}", "Unicode NFKC ＋ 去首尾空白，保留 _1/_2 後綴"],
            ["未配對租借筆數／按筆數配對率", f"{qa['unmatched_rental_rows']:,}（{1-qa['matched_rental_share']:.3%}）／ {qa['matched_rental_share']:.4%}", "保留於全市總量，供需分組排除並輸出未配對清單"],
        ],
    )

    h1("3. 方法與假設")
    para("本研究以「月租借總量（次／月）」為簡單基準，並定義容量標準化指標「每車柱日均租借強度＝全月借車次數 ÷ 30 ÷ 車柱數（次／車柱／日）」，以 Spearman 等級相關與前十名 Jaccard 相似度比較兩者差異。日別比較以 30 個日曆日為分析單位（不把 630 萬筆交易誤作獨立樣本），採 Welch t 檢定並搭配 7 天循環區塊重抽樣（seed = 1150601, 5,000 次）與 Newey–West（lag = 3）對數線性趨勢模型進行時間相依敏感度檢查。站點供需比較維持官方有序等級，採雙尾 Mann–Whitney U 檢定與 rank-biserial 相關，明確區分探索性關聯與因果推論。")

    h1("4. 系統流程與工具分工")
    para("本專題依課程「R 與 Python 各完成至少一項實質任務」規範建立自動化流程，並於 2026-12-08 在本機 macOS 14.7.6（arm64）完成 Python 3.12.16 與桌面 R 4.6.1（含 renv 1.3.1 正式鎖定檔）完整重跑驗證。")
    table(
        ["工具／環境", "已執行之實質任務", "主要輸入與輸出證據"],
        [
            ["Python 3.12.16（.venv）", "SHA-256 驗證下載、25 萬列分塊清理整合、TWD97→WGS84 轉換、離線互動網站／Streamlit、SciPy 獨立驗算與 16 項測試", "requirements.txt、data/processed/*、G36/index.htm、docs/test_results.txt"],
            ["本機 R 4.6.1（renv 1.3.1）", "僅用 base／stats 執行 Welch t、區塊重抽樣、Newey–West HAC、Mann–Whitney U 與基準排序比較", "analysis/02_statistics.R、results/*.csv、results/sessionInfo.txt、renv.lock"],
            ["AI 協作與品質 Skill", "範圍收斂、程式與邊界防呆審查、SKILL.md 3 組實測、Prompt 修訂前後 0–10 分評量與除錯紀錄", "docs/AI_WORKFLOW.md、docs/actual_debug_record.md、docs/skill_runs/*"],
        ],
    )

    h1("5. 分析結果與基準比較")
    h2("5.1 站點熱度排名與尖峰時段特徵")
    para(f"2026 年 6 月累計 {qa['valid_rental_rows']:,} 筆成功借車紀錄（一般車 5,888,427 筆、電輔車 420,974 筆），月租借量最高為「{s.iloc[0].station_key}」（{int(s.iloc[0].rent_count):,} 次，圖 1）。經各日別實際天數標準化後，辦公日尖峰集中於 18 時（約 20,149 次／日）、17 時（約 20,098 次／日）與 8 時（約 18,002 次／日）；因缺乏旅次目的欄位，不據此斷言皆屬通勤。")
    figure("top_stations.png", "圖 1：2026 年 6 月臺北市 YouBike 租借量前十名站點（單位：次／月；n = 6,309,401 筆；來源：臺北市政府交通局）。")

    h2("5.2 辦公日與放假日每日租借量比較")
    table(
        ["統計指標", "辦公日（21 天）", "放假日（9 天）", "放假日減辦公日摘要"],
        [
            ["日平均租借量（次／日）", "217,721.71", "193,027.22", f"{w.difference:,.2f} 次／日（{w.relative_difference:.2%}）"],
            ["日標準差（次／日）", "74,483.96", "47,029.89", f"Welch t = {w.t:.3f}（df = {w.df:.2f}, p = {w.p_value:.3f}）, d = {w.cohens_d:.3f}"],
            ["95% 信賴區間（Welch／區塊重抽樣）", "—", "—", f"Welch [{w.confidence_low:,.2f}, {w.confidence_high:,.2f}]；Bootstrap [{b.confidence_low:,.2f}, {b.confidence_high:,.2f}]"],
        ],
    )
    para(f"另配合 Newey–West（lag = 3）日序趨勢模型，放假日係數為 {hac_hol.estimate:.3f}（p = {hac_hol.p_value:.3f}）。圖 2 顯示兩種 95% 區間皆包含零，合理詮釋為「本月觀察到放假日平均較低，但單月資料不足以支持穩定的平均差異」，不可誤解為兩組完全相同。")
    figure("uncertainty.png", "圖 2：放假日減辦公日平均差之 95% 信賴區間比較（n = 30 日，區塊重抽樣 5,000 次；單位：千次／日；資料期間：2026-06；來源：本研究計算）。", width=5.6)

    h2("5.3 供需等級分組與基準排序比較")
    para(f"在 {qa['matched_station_names']:,} 個配對站點中，高見車組（n = {int(t.n_high):,}）之每車柱日均強度中位數為 {t.median_high:.3f}，中見車組（n = {int(t.n_medium)}）為 {t.median_medium:.3f}（圖 3），Mann–Whitney W = {t.W:,.0f}（雙尾 p = {t.p_value:.3g}，rank-biserial = {t.rank_biserial:.3f}）。此結果支持探索性分布差異，但受群組不平衡、地理相依與調度影響，不得宣稱高強度造成缺車。基準比較顯示，總量與容量強度兩項排名的 Spearman 相關為 {baseline.spearman_rho:.3f}，但前十名僅 {int(baseline.top10_overlap)} 站重疊（Jaccard = {baseline.top10_jaccard:.3f}），顯示兩指標回答不同營運問題。")
    para("分母敏感度查核（BUG-03）：實測 station_daily_observed.csv 發現，1,747 個配對站點中有 39 站當月有交易天數（active_days）未滿 30 天、17 站少於 20 天（例如 林安泰古厝 9 天、臺北當代藝術館 9 天、通安區民活動中心 11 天、中見車組 樹德公園 14 天——強度由實際營運日均 3.37 被壓低為 1.57 次／車柱／日）。本版保留 active_days 與 rentals_per_capacity_active_day 欄位，並於 R 執行營運日敏感度檢定（results/station_test_active_days.csv：W = 20,150、p = 1.25e-06、Spearman = 0.805），主要探索性結論方向一致。")
    figure("supply_comparison.png", "圖 3：見車等級與每車柱日均租借強度分布（次／車柱／日；樣本：n = 1,747 站，高 1,705、中 42；期間：2026-06；來源：交通局與資訊局）。", width=5.6)

    h1("6. 測試與 AI 協作驗證")
    h2("6.1 核心程式測試、跨語言核對與除錯紀錄")
    para("本專案於本機 macOS Python 3.12.16 與 R 4.6.1 實跑 16 項核心與邊界單元測試全數通過（docs/test_results.txt），涵蓋正常資料、空表、非法與非數值容量、空白站名、越界座標、未知等級、重複查詢鍵、整點計數手算例、總數守恆、active_days 敏感度驗證及 R／SciPy 容差核對（t 1e-9、p 1e-10）。除錯紀錄（docs/actual_debug_record.md）嚴格區分：（1）BUG-01（AI 自修）：R 解析 Python 布林字串；（2）BUG-02（本機 R 重跑修補）：防止 02_statistics.R 覆寫正式 renv.lock；（3）AUDIT-01（資料品質邊界迭代）：強化 validate_stations() 空白站名與非數值容量防呆；（4）BUG-03（組員李宇澤 2026-12-17 發現並修正）：揭露 39 站未滿 30 交易日之分母偏差，新增 active_days 與 R 敏感度檢定，單元測試擴充至 16 項。")
    h2("6.2 可重用 AI Skill 與 Prompt 品質評量（依附錄 B）")
    para("可重用技能 docs/skills/youbike-data-quality-check/SKILL.md 搭配 src/check_quality.py 已於本機實測 3 組輸入（docs/skill_runs/execution_log.json）。表 6 依指引附錄 B 比較初期口語提示與修訂後結構化規格提示之 0–10 分評量差異（詳見 docs/AI_WORKFLOW.md）。")
    table(
        ["評量面向（各 0–2 分）", "修訂前（初期口語提示）", "修訂後（結構化規格與審查提示）"],
        [
            ["問題與背景", "1 分（僅提做簡單版，缺目標與里程碑）", "2 分（明確 115-1 主題、12/11 與 12/17 檢核點）"],
            ["輸入與假設", "0 分（未交代檔案、欄位與環境）", "2 分（指定全工作區、指引頁碼與 Python 3.12／R 4.6.1）"],
            ["限制與倫理", "0 分（要求全部代做，無防造假約束）", "2 分（嚴禁補腦代寫、不動備份檔、區分 AI 與真人項）"],
            ["輸出規格", "0 分（無交付格式與驗收結構）", "2 分（指定 6 大面向、表格、自動 TOC 與 renv.lock）"],
            ["驗證與追問", "1 分（偶有追問但無邊界測試要求）", "2 分（經 /grill-me 決策並要求 16 項測試與 Skill 實測）"],
            ["總分（0–10）", "2 / 10", "10 / 10（修訂後實際揪出 BUG-02、AUDIT-01 與 BUG-03 並通過驗證）"],
        ],
    )

    h1("7. 限制、反思與未來延伸")
    para("本研究主要限制包括：（1）僅涵蓋 2026 年 6 月單月（n = 30 日），無法反映季節性且小樣本下重抽樣與 HAC 仍具不穩定性；（2）成功租借紀錄無法觀測因無車而放棄借車的未滿足需求；（3）官方供需僅提供高／中／低有序等級，且缺乏每日維修與即時調度資訊；特別是 1,747 個配對站點中有 39 站當月有交易天數未滿 30 天（17 站少於 20 天，如 樹德公園 14 天、林安泰古厝 與 臺北當代藝術館 僅 9 天），一律除以 30 曆日會壓低月中啟用或暫停營運站點之日均強度，故已另行保存 active_days 與營運日敏感度檢定；（4）0.234% 未配對紀錄（主因罕見字編碼損毀）與氣象因素未納入模型。未來延伸可加入連續多月資料、中央氣象署逐日天氣與歷史即時庫存快照。")

    h1("8. 團隊分工與交件檢核")
    table(
        ["工作角色", "負責人（公開署名）", "主要產出與檔案位置", "交叉審查人與審查重點"],
        [
            ["問題與統計設計", "林晉全", "研究問題、指標設計、02_statistics.R、限制說明", "李宇澤（核對結論未逾越證據）"],
            ["資料與程式實作", "陽浩鈞", "src/00–04、source_manifest.json、requirements.txt、renv.lock、GitHub 管理", "林晉全（小例子核對與例外處理）"],
            ["測試與 AI 協作", "李宇澤", "16 項測試、SKILL.md 3 案例、Prompt 評量、BUG-02/AUDIT-01/BUG-03、U01/U02", "吳家旭（確認人工修正可追溯）"],
            ["整合與溝通（組長）", "吳家旭", "G36/index.htm、報告 Word/PDF、簡報 PPTX/PDF、影片字幕、授權", "陽浩鈞（核對數字、連結與版本）"],
        ],
    )
    table(
        ["交付與驗收項目", "對應檔案與可查核證據", "公開範圍與備註"],
        [
            ["本機 R 4.6.1 重跑與套件鎖定", "results/sessionInfo.txt、renv.lock（renv 1.3.1）、renv/activate.R", "公開（已驗證通過）"],
            ["Python 3.12.16、16 項測試與 Skill 3 案例", "docs/python_environment.txt、docs/test_results.txt、docs/skill_runs/*", "公開（16/16 通過）"],
            ["AI 協作流程、Prompt 評量與授權檔", "docs/AI_WORKFLOW.md、LICENSE、.env.example、docs/TEAM_RECORDS.md", "公開（已驗證通過）"],
            ["第 36 組分工與非同步協作紀錄", "docs/TEAM_RECORDS.md（4 位成員環狀交叉審查與 4 筆協作紀錄）", "公開（final-v1.0）"],
            ["獨立重跑（U01）與使用者試用（U02）", "docs/U01_INDEPENDENT_RERUN.md（誤差 0）、docs/U02_USER_TEST_FORM.md（4/4 完成）", "公開（去識別化）"],
            ["成果網站、報告與簡報交付檔", "G36/index.htm、G36/report/G36_Report.docx/.pdf、G36/slides/G36_Slides.pptx/.pdf/.html", "公開（離線可開）"],
            ["口述影片、字幕與私密繳交項目", "G36/media/ 講稿與字幕；附錄 D 同意書、組內互評與個人反思", "影片另附雲端連結；同意書與反思僅交私密收件區"],
        ],
    )

    h1("參考資料")
    refs = [
        "[1] 臺北市政府交通局。臺北市公共自行車 2.0 租借紀錄，2026 年 6 月。https://data.taipei/dataset/detail?id=c5924c17-25db-4f1e-99c4-f8ada40f2445",
        "[2] 臺北市政府資訊局。臺北市 YouBike 見車率統計，115 年 6 月。https://data.taipei/dataset/detail?id=ba0dafae-043c-4730-b97e-2defd7af766c",
        "[3] 臺北市政府資訊局。臺北市 YouBike 見位率統計，115 年 6 月。https://data.gov.tw/dataset/174976",
        "[4] 行政院人事行政總處。115 年政府行政機關辦公日曆表。https://data.gov.tw/dataset/14718",
        "[5] 臺北市政府民政局。臺北市區界圖_20220915。https://data.taipei/dataset/detail?id=1601ef3a-c253-4988-b047-943d9e786143",
        "[6] 吳漢銘。115-1 程式設計與統計軟體分組期末報告指引 v1.1，2026-11-12。",
        "[7] R Core Team。stats::t.test 文件。https://stat.ethz.ch/R-manual/R-devel/library/stats/html/t.test.html",
        "[8] Plotly Technologies。Plotly.js，MIT License。https://github.com/plotly/plotly.js/blob/master/LICENSE",
    ]
    for ref in refs:
        pp = para(ref)
        for rr in pp.runs:
            rr.font.size = Pt(9.5)

    doc.add_page_break()
    h1("附錄 A：資料字典與重現入口索引")
    table(
        ["檔案／路徑", "用途說明", "核心內容摘要"],
        [
            ["README.md / G36/repro/", "重現與安裝入口", "OS、Python 3.12.16、R 4.6.1、最小示例與完整重跑指令"],
            ["data/source_manifest.json", "原始資料快照與授權", "5 份資料集（對應 6 筆原始檔快照）之下載日期、官方網址、授權條款與 SHA-256"],
            ["docs/資料字典.md", "欄位與整合鍵定義", "原始與衍生表欄位型態、單位、缺失與未配對處理規則"],
            ["data/processed/unmatched_stations.csv", "未配對站點清單", "15 個未配對站名（14,775 筆），含 5 站罕見字 ? 損毀查核"],
            ["docs/TEST_LOG.md", "測試與驗收總表", "T01–T16 單元測試、S01–S03 Skill 實測、R01 本機重跑、U01 獨立重跑與 U02 試用"],
        ],
    )

    h1("附錄 B：組員真人審查簽核、獨立重跑（U01）與使用者試用（U02）紀錄")
    para("• 人工審查與修正簽核（對應 docs/actual_debug_record.md 之 BUG-02／AUDIT-01／BUG-03）：發現／審查人 李宇澤 ｜ 日期 2026-12-15、2026-12-17 ｜ Git 追溯基準 ff5c4584（BUG-03 併入 final-v1.0 版次） ｜ 審查意見與修正：核對空白站名與非數值容量防呆，並修正 39 站未滿 30 交易日之分母揭露與 R 營運日敏感度檢定（16 項測試全過）。")
    para("• 非主要作者獨立重跑驗收（U01）：測試者（非主要作者）李宇澤 ｜ 測試日期 2026-12-15 ｜ 作業系統與 R／Python 版本：macOS 14.7.6 (arm64)、Python 3.12.16（.venv）、R 4.6.1 ｜ 執行指令與結果：於全新空白資料夾 U01_clean_rerun 依 README.md 從零重跑全流程 9 步驟通過，5 份統計 CSV max_abs_diff = 0.000e+00、15/15 測試通過（後續 BUG-03 擴充至 16/16 通過）（見 docs/U01_INDEPENDENT_RERUN.md）。")
    para("• 同意試用者之使用者測試（U02）：招募方式與試用人數：邀請 1 位同意試用者 P1（2026-12-15，Mac Chrome） ｜ 操作項目與結果：4/4 任務完成、Q1/Q2 圖表判讀皆正確（選 B/B）；依 P1 建議修補步驟 3 空結果與排行橫軸四捨五入並重建 G36/index.htm（見 docs/U02_USER_TEST_FORM.md）。")

    out_path = OUT / "G36_Report.docx"
    doc.save(out_path)
    print("Wrote", out_path)


if __name__ == "__main__":
    main()
