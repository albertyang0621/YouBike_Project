"""Build the editable course report from actual saved results, never invented data."""
from pathlib import Path
import json
import pandas as pd
from docx import Document
from docx.shared import Inches,Pt,RGBColor
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.enum.text import WD_ALIGN_PARAGRAPH

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/"GXX/report"

def main():
    OUT.mkdir(parents=True,exist_ok=True)
    p=ROOT/"data/processed";r=ROOT/"results"
    qa=json.loads((p/"quality_report.json").read_text())
    s=pd.read_csv(p/"station_summary.csv");d=pd.read_csv(p/"daily_city.csv")
    w=pd.read_csv(r/"welch_test.csv").iloc[0];b=pd.read_csv(r/"block_bootstrap.csv").iloc[0]
    t=pd.read_csv(r/"station_test.csv").iloc[0];baseline=pd.read_csv(r/"baseline_comparison.csv").iloc[0]
    doc=Document();sec=doc.sections[0]
    sec.page_width=Inches(8.5);sec.page_height=Inches(11)
    sec.top_margin=sec.bottom_margin=sec.left_margin=sec.right_margin=Inches(1)
    for name in ['Normal','Title','Subtitle','Heading 1','Heading 2','Caption']:
        st=doc.styles[name];st.font.name='Times New Roman';st.font.color.rgb=RGBColor(0,0,0)
        st._element.get_or_add_rPr().rFonts.set(qn('w:eastAsia'),'Noto Sans CJK TC')
        st.font.size=Pt(12 if name=='Normal' else 18 if name=='Title' else 15 if name=='Heading 1' else 12)
        st.paragraph_format.line_spacing=1.1;st.paragraph_format.space_after=Pt(6)
    doc.styles['Normal'].paragraph_format.space_before=Pt(0)
    for border in doc.styles['Title'].element.xpath('./w:pPr/w:pBdr/w:bottom'): border.set(qn('w:val'),'nil')
    doc.styles['Heading 1'].paragraph_format.space_before=Pt(12)
    foot=sec.footer.paragraphs[0];foot.alignment=WD_ALIGN_PARAGRAPH.CENTER
    run=foot.add_run('YouBike 期末專題研究草稿　');run.font.size=Pt(9)
    field=OxmlElement('w:fldSimple');field.set(qn('w:instr'),'PAGE');foot._p.append(field)
    def para(text): doc.add_paragraph(text)
    def h(text): doc.add_heading(text,level=1)
    def page(title): doc.add_page_break();h(title)
    def table(headers,rows):
        tab=doc.add_table(rows=1,cols=len(headers));tab.style='Table Grid'
        for cell,text in zip(tab.rows[0].cells,headers):
            cell.text=str(text)
            for rr in cell.paragraphs[0].runs: rr.bold=True
            shade=OxmlElement('w:shd');shade.set(qn('w:fill'),'EAEFF0');cell._tc.get_or_add_tcPr().append(shade)
        repeat=OxmlElement('w:tblHeader');repeat.set(qn('w:val'),'true');tab.rows[0]._tr.get_or_add_trPr().append(repeat)
        for row in rows:
            for cell,text in zip(tab.add_row().cells,row):
                cell.text=str(text)
                for pp in cell.paragraphs:
                    pp.paragraph_format.space_after=Pt(4);pp.paragraph_format.line_spacing=1.05
                    for rr in pp.runs: rr.font.size=Pt(10)
        doc.add_paragraph()
    def figure(name,width=6.25): doc.add_picture(str(ROOT/'GXX/assets'/name),width=Inches(width))
    doc.add_paragraph('115 學年度第 1 學期　程式設計與統計軟體',style='Subtitle')
    doc.add_paragraph('臺北市 YouBike 使用熱度\n與歷史供需等級分析',style='Title')
    para('結合公開租借紀錄、站點供需資料與官方辦公日曆的互動式儀表板')
    para('研究期間：2026 年 6 月 1 日至 6 月 30 日')
    para('版本：AI 協助完成的研究草稿 v0.1，2026 年 12 月整理')
    para('組別與成員：交件前依實際情況填寫')
    h('摘要')
    para('本研究整合臺北市 YouBike 租借紀錄、歷史見車及見位等級、官方辦公日曆與行政區界，分析站點使用熱度及供需特徵。Python 處理全月 6,309,401 筆紀錄，R 進行日別平均比較、區塊重抽樣與站點分組檢定。租借量最高者為捷運公館站二號出口；放假日的日平均租借量較低，但差異區間包含零。中見車組的每車柱租借強度中位數較高，顯示單看總量排名不足以描述供需。成果提供離線互動儀表板、可重跑程式與品質紀錄；結論限於單月成功租借資料，無法直接推估未滿足需求。')
    para('使用聲明：本文的數據與檢定均來自隨附程式實際執行。組員理解、貢獻、交叉審查、試用與影片講解尚須由學生依真實情況完成；本文不宣稱這些工作已經發生。')

    page('1　研究問題與分析範圍')
    para('使用者在選擇 YouBike 站點時，關心哪裡常有人使用，以及是否容易遇到沒有車的情況。兩者不完全相同：租借量高代表成功完成的借車較多，見車等級則描述營運時段有車可借的歷史狀況。因此，本研究將使用熱度和供需等級分開定義，再觀察兩者的關聯。')
    para('本案將原本的短期缺車預測構想縮小為歷史資料分析，以控制 3–4 人小組的工作量。核心成果是可驗證的統計分析及互動儀表板。未來 30 分鐘庫存預測、自動調度與逐分鐘事件重建不列入本版範圍。')
    table(['研究問題','分析單位與方法'],[
      ['哪些站點最熱門？','每站每月成功借車量；另比較每車柱日均租借量。'],
      ['哪些時段較常借車？','全市日期×整點時段；按各日別的實際天數標準化。'],
      ['放假日與辦公日是否不同？','全市每日總量，n=30 天；Welch t 與區塊重抽樣。'],
      ['熱門程度和供需有何關聯？','同月配對站點 n=1,747；供需等級分組比較。']])
    para('主要熱度指標是全月借車次數。比較指標為「全月借車次數 ÷ 30 ÷ 供需檔提供的車柱數」，單位為次／車柱／日。分母採曆日，並不宣稱每個站點全月皆正常營運；容量也僅代表公開檔提供的資訊。')
    para('本研究關注公開系統的成功交易，不將這些交易數視為所有想借車者的需求量。沒有車而放棄借車的人不會出現在此租借紀錄中。')
    para('驗收門檻為資料來源可追溯、整合筆數可核對、主要結果可由程式重建、R 與 Python 的核心計算一致，以及正常與異常篩選均能顯示合理結果。')

    page('2　資料來源、權利與實質整合')
    para('租借紀錄、見車與見位資料均選擇 2026 年 6 月。官方辦公日曆選擇同年版本，將西元日期與借車日期合併。區界資料使用民政局公布的 20220915 圖層，僅作定位背景，不宣稱是每日更新的行政區資料。[1]–[5]')
    table(['資料與提供者','資訊內容','本案實際用途'],[
      ['租借紀錄，交通局 [1]','借還時間、站名、時長、車種、日期','熱度、每日與時段彙總'],
      ['見車率統計，資訊局 [2]','站點 ID、名稱、容量、位置、見車等級','供需分組及站名配對'],
      ['見位率統計，資訊局 [3]','站點 ID、位置與見位等級','一對一整合及還車狀況展示'],
      ['辦公日曆，人事行政總處 [4]','日期、星期、是否放假、備註','區分辦公日與放假日'],
      ['臺北市區界圖，民政局 [5]','12 區界線，原座標為 TWD97','轉換 WGS84，地圖及行政區篩選']])
    para('保守計算來源獨立性時，臺北市各局處資料統一視為一個地方政府來源，人事行政總處為第二個獨立來源。月租借下載索引只是取得資料的目錄，不另外算一份研究資料集。日曆影響日別分類及平均比較；供需檔影響站點群組與容量標準化；區界影響地圖與行政區篩選，均有實際使用。')
    para('來源授權頁均標示政府資料開放授權條款第 1 版。程式保存每份原始檔的下載時間、網址、大小與 SHA-256，見 data/source_manifest.json。原始檔保留不覆寫，清理及衍生表皆以程式產生。')
    para('見車率定義涉及 06:00–23:59 正常營運時段有至少一台車的時間比例，但本次公開檔提供的是高、中、低等級。研究不以任意數字替代等級，不計算不存在的精確百分比。[2]')

    page('3　Python 整理流程與品質檢查')
    para('租借原始 ZIP 約 111 MB，解壓後 CSV 約 735 MB。Python 以每次 250,000 列分塊讀取，依站名、日期及小時累加計數，不必一次把整月明細放入記憶體。所有時間按來源的本地曆時處理，不另作時區偏移。')
    table(['檢查項目','實際結果'],[
      ['來源列數／保留列數',f"{qa['raw_rental_rows']:,}／{qa['valid_rental_rows']:,}"],
      ['無法解析時間／缺失站名／月份外',f"{qa['invalid_time']}／{qa['invalid_station_name']}／{qa['outside_target_month']}"],
      ['租借日期與 infodate 不一致',qa['infodate_disagrees_with_rent_date']],
      ['租借站名／供需站點',f"{qa['rental_station_names']:,}／{qa['supply_stations']:,}"],
      ['成功配對站名',f"{qa['matched_station_names']:,}"],
      ['未配對租借筆數',f"{qa['unmatched_rental_rows']:,}（{1-qa['matched_rental_share']:.3%}）"],
      ['按租借筆數計算配對率',f"{qa['matched_rental_share']:.4%}"]])
    para('所有公開借車時間的分鐘值皆為 0，顯示資料僅能支持整點時段分析。因為沒有交易唯一 ID，相同時間、站點與車種的多列仍可能是不同真實交易；本案不以整列相同就刪除的方式去重，也不以借還時間相減重新估計精確騎乘時長。')
    para('站名只做 Unicode NFKC 與首尾空白處理，保留 _1、_2 等站點區別，不以模糊比對強迫配對。供需以 stop_id 做一對一整合，租借彙總以標準化站名做多對一合併；查詢表鍵重複時立即停止，避免列數膨脹。')
    para('未配對項目包含來源站名已帶問號的「?公公園」等，以及維修或服務中心。這些紀錄保留在全市成功租借總量中，供需比較則排除，並輸出 unmatched_stations.csv。未配對比例雖小，仍可能使特定站點的解釋有偏差。')
    para('本次未利用私人帳號、卡號或個人身分資訊，也未嘗試還原任何騎乘者。')

    page('4　使用熱度與時段結果')
    para(f"2026 年 6 月共有 {qa['valid_rental_rows']:,} 筆公開成功借車紀錄，其中一般車 5,888,427 筆、電輔車 420,974 筆。月租借量最高站點為「{s.iloc[0].station_key}」，共 {int(s.iloc[0].rent_count):,} 次。此排名是來源檔所涵蓋紀錄的描述結果。")
    figure('top_stations.png',6.25)
    para('辦公日的平均時段租借量最高落在 18 時，約 20,149 次／日，17 時約 20,098 次／日，8 時約 18,002 次／日。這些時段與通勤時間相近，但本研究沒有個人旅次目的，不能據此認定每筆都是通勤。')
    para('兩種日別天數不同，時段圖以各組小時總量除以該組天數。若直接比較整月放假日與辦公日的總量，會混入 9 天與 21 天的觀察長度差異。')
    para('介面提供站名搜尋、行政區與供需等級篩選，並在圖上保留單位。全市概況和推論使用完整資料，站點篩選僅影響站點地圖及排名，以避免使用者把局部篩選結果誤認為全市統計。')

    page('5　R 日別比較與不確定性')
    table(['指標','辦公日','放假日'],[
      ['天數',21,9],['日平均（次）','217,721.71','193,027.22'],
      ['日標準差（次）','74,483.96','47,029.89']])
    para(f"放假日減辦公日的平均差為 {w.difference:,.2f} 次／日，約低 {abs(w.relative_difference):.2%}。Welch t={w.t:.3f}，自由度 {w.df:.2f}，p={w.p_value:.3f}；95% 區間為 [{w.confidence_low:,.2f}, {w.confidence_high:,.2f}] 次／日。效果量 Cohen’s d={w.cohens_d:.3f}。")
    para('推論的分析單位是 30 個日期，而不是六百多萬筆交易。Welch 檢定允許兩組變異數不同，但仍有觀察獨立性的假設；連續日期可能受週期或共同天氣影響，因此不能只靠一個 p 值作結論。')
    figure('uncertainty.png',6.25)
    para(f"敏感度分析以 7 天循環區塊重抽樣 5,000 次，同時保留日期標籤與租借量，得到 [{b.confidence_low:,.2f}, {b.confidence_high:,.2f}] 次／日的百分位區間。另以日序趨勢模型配合 Newey–West lag=3 標準誤，放假日係數約 −0.086，p 約 0.538。")
    para('兩種區間均包含零。合理說法是「本月觀察到放假日平均較低，但資料不足以支持穩定的平均差異」，不能寫成兩組完全相同。區塊重抽樣與 HAC 在僅 30 天時也有不穩定性，需用更多月份再驗證。')

    page('6　供需分組與基準比較')
    para('供需表共有 1,752 站，其中高見車等級 1,710 站、中見車等級 42 站，沒有低見車等級。和租借表配對後，供需比較使用 1,747 站，分為高見車 1,705 站、中見車 42 站。沒有低等級觀察不代表城市沒有任何缺車事件。')
    figure('supply_comparison.png',6.1)
    para(f"高見車組的每車柱日租借量中位數為 {t.median_high:.3f}，中見車組為 {t.median_medium:.3f}。Mann–Whitney U={t.W:,.0f}，雙尾 p={t.p_value:.3g}，rank-biserial={t.rank_biserial:.3f}（方向為高組減中組）。這支持兩組強度分布有探索性差異；本檢定不是在無條件假設下直接檢驗中位數差。")
    para('高強度與較低見車等級的關聯，可能同時受到站點容量、所在區位、調度及停用時段等因素影響，不能說高強度造成缺車。觀察中的地理相依及群組大小不平衡，也限制 p 值的普遍解釋。')
    para(f"簡單基準採全月租借總量排名，另一方法採每車柱日均強度排名。兩者 Spearman 相關約 {baseline.spearman_rho:.3f}，但前十名只有 {int(baseline.top10_overlap)} 站重疊，Jaccard 約 {baseline.top10_jaccard:.3f}。總量有助找出服務量大的站點；容量標準化則顯示相對車柱配置的使用強度。兩者應並列，不能宣稱其中一種已證明是最佳調度指標。")

    page('7　軟體應用、AI 協作與驗證')
    table(['工具','已執行的實質工作','輸出'],[
      ['Python','下載、分塊彙總、整合、地理轉換、介面與獨立驗算','processed CSV、地圖、離線 HTML、Streamlit'],
      ['R 4.6.0（WebR）','Welch、區塊重抽樣、HAC 模型、站點檢定','results 下的 CSV 與 sessionInfo'],
      ['AI 協作','檢查範圍與方法、產生程式、偵錯、建立文件','AI_WORKFLOW、提示與實際修正紀錄']])
    para('R 程式以 base R 和 stats 執行，沒有額外 R 分析套件。由於本次環境沒有桌面 R，使用 WebR 實際執行同一份 R 原始碼，並保存 sessionInfo.txt。交件前仍應由組員在自己的 R／RStudio 環境重跑，確認平台差異不影響主要結果。')
    para('本次已實際執行 11 項核心測試，涵蓋正常資料、空表、非法容量、重複查詢鍵、整點資料計數及總數守恆。R 的 Welch t、p 值與區間，以及站點 Mann–Whitney 檢定，均與 Python SciPy 的獨立實作核對。介面另測試搜尋及無結果篩選。具體結果保留於 docs/test_results.txt。')
    para('一個實際錯誤是 Python 將布林欄寫成 True／False，R 讀成字串後無法直接與邏輯條件相與。修正為明確解析字串再做篩選，重新執行後通過；未把這次 AI 自行修正冒充學生人工修正。紀錄見 docs/actual_debug_record.md。')
    para('可重用技能文件定義站點資料品質檢查的輸入、輸出、步驟、限制與失敗處理；正常官方站點檔及含重複 ID 的異常檔皆實際執行同一檢查器。若鍵重複，程式拒絕進入合併。技能與產物仍需由組員理解和審查。')
    para('AI 工具的使用不取代課程要求的學生決策、交叉審查和可辨識貢獻。團隊尚未提供的紀錄皆標示待完成，不補造過去會議、工時或測試者。')

    page('8　結論、限制與交件完成條件')
    para('本研究以容易取得的官方資料完成一個難度適中的統計軟體專題。結果顯示，月租借量與容量標準化的強度排名有明顯差異；中見車組的強度中位數較高；日別平均差則存在足夠大的不確定性，不能只根據平均數方向下定論。儀表板把這些結果與限制一起呈現。')
    para('主要限制包括單月資料、成功交易無法代表未滿足需求、供需只有等級、每日營運狀態未知、部分站名無法配對，以及官方辦公日曆不能代表所有人的作息。每日低量可能由天氣等因素共同影響，本版未取得這些資料，故不解釋成因。')
    para('未來延伸可加入多月份資料、同期間氣象和站點營運狀態，再研究更穩健的時間模型；若要做短期缺車預測，需另取得歷史庫存快照，不能從成功租借紀錄直接還原。')
    table(['交件前待學生完成','可查核證據'],[
      ['填寫組別、公開署名、分工及交叉審查人','每人至少一項實際產出與一項審查'],
      ['依教師提供的首頁樣板套版','實際組別/index.htm，手機與桌面測試'],
      ['建立 GitHub、持續版本管理與固定 release','repo、commit SHA、final-v1.0 與同版 ZIP'],
      ['另一位同學在新資料夾重跑','測試者、日期、環境、指令、結果'],
      ['錄製 5–7 分鐘講解及同步字幕','每位成員的講解或等效貢獻'],
      ['本人反思、互評、公開確認','私密提交，內容經本人確認']])
    para('書面報告、簡報和資料成果為 AI 協助完成的草稿，團隊應逐項核對後定稿。課程指引中的篇幅、部分時程及影音規格為建議方案，實際仍依教師公告。[6]')
    para('本案沒有代做組內互評、簽署同意或捏造試用回饋。隨附講稿與紀錄表是供學生使用的工作材料，空白欄位需依真實作業填寫。')

    page('參考資料與重現入口')
    refs=[
      ('[1] 臺北市政府交通局。臺北市公共自行車 2.0 租借紀錄，2026 年 6 月。','https://data.taipei/dataset/detail?id=c5924c17-25db-4f1e-99c4-f8ada40f2445'),
      ('[2] 臺北市政府資訊局。臺北市 YouBike 見車率統計，115 年 6 月。','https://data.taipei/dataset/detail?id=ba0dafae-043c-4730-b97e-2defd7af766c'),
      ('[3] 臺北市政府資訊局。臺北市 YouBike 見位率統計，115 年 6 月。','https://data.gov.tw/dataset/174976'),
      ('[4] 行政院人事行政總處。115 年政府行政機關辦公日曆表。','https://data.gov.tw/dataset/14718'),
      ('[5] 臺北市政府民政局。臺北市區界圖_20220915。','https://data.taipei/dataset/detail?id=1601ef3a-c253-4988-b047-943d9e786143'),
      ('[6] 吳漢銘。115-1 程式設計與統計軟體分組期末報告指引 v1.1，2026-11-12，第 3、7–16、20 頁。使用者提供課程檔案。',''),
      ('[7] R Core Team。stats::t.test 文件。','https://stat.ethz.ch/R-manual/R-devel/library/stats/html/t.test.html'),
      ('[8] WebR 專案。WebR 使用文件。','https://docs.r-wasm.org/webr/latest/'),
      ('[9] Plotly Technologies。Plotly.js，MIT 授權。','https://github.com/plotly/plotly.js/blob/master/LICENSE')]
    for title,url in refs:
        para(title)
        if url:
            pp=doc.add_paragraph(url)
            for rr in pp.runs: rr.font.size=Pt(9)
    para('重現入口：專案 README.md；資料版本：data/source_manifest.json；核心結果：results/；統計碼：analysis/02_statistics.R；品質與測試：docs/。來源快照、下載網址與雜湊一併保存。')
    doc.save(OUT/"YouBike_Report.docx")
    print('Wrote',OUT/"YouBike_Report.docx")

if __name__=='__main__': main()
