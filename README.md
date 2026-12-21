# 臺北市 YouBike 使用熱度與歷史供需等級分析

本專案使用臺北市政府與行政院人事行政總處之官方公開資料，完成 2026 年 6 月（6,309,401 筆成功交易、30 天、1,762 個租借站名、1,747 個配對供需站點）的使用熱度、日別比較與站點供需分析。本版（**第 36 組 `G36`**）已完成本機 macOS 14.7.6 的 Python 3.12.16 與桌面 R 4.6.1（`renv 1.3.1`）重跑驗證、非主要作者獨立重跑（`U01`）、試用者操作實測（`U02`）與學生審查修正（`BUG-02`、`AUDIT-01`、`BUG-03`）；組員影片錄製與 Word 匯出 PDF 將於定稿前補齊。

## 組別、成員與版本資訊

- **組別代號**：`G36`（第 36 組）
- **成員公開署名與交叉審查**：`吳家旭`（組長，整合與溝通）、`陽浩鈞`（資料與程式實作）、`李宇澤`（測試與 AI 協作）、`林晉全`（問題與統計設計）— 循環交叉審查與真實協作紀錄見 [docs/TEAM_RECORDS.md](docs/TEAM_RECORDS.md)
- **GitHub Repository**：<https://github.com/albertyang0621/YouBike_Project>
- **交件版本**：`final-v1.0`（PR #1 合併基準：`db2ec94e` / 審核修正 `ff5c4584`；定稿建立 `final-v1.0` tag 後填入最終 SHA）

## 最快看成果

解壓縮後，以 Chrome、Edge 或 Firefox 開啟 `G36/index.htm`。資料、Plotly.js 與行政區界都在本地，無須登入、API 金鑰或網路即可篩選。

主要結果：6,309,401 筆紀錄，30 天，1,762 個租借站名；1,747 個站名可配對供需表，按交易筆數的配對率 99.7658%。放假日平均每日較辦公日少約 24,694 次，但 Welch 與 7 天循環區塊重抽樣的 95% 區間皆含零；中見車組（n=42）的每車柱日均強度中位數（6.43）高於高見車組（n=1,705，中位數 3.48），且總量與強度排名前十名僅 3 站重疊。針對 39 站當月實際有交易天數未滿 30 天（`BUG-03`），改以實際 `active_days` 為分母進行 R 敏感度檢定後，`W = 20,150`、`p = 1.25e-06`，探索性結論方向維持一致。

## 檔案入口

| 位置 | 內容 |
|---|---|
| [G36/index.htm](G36/index.htm) | 完整離線互動儀表板（已擴充至課程要求 8 大區塊） |
| [G36/repro/](G36/repro/) | 快速重現說明與公開最小示例資料（`rental_example_1000.csv`） |
| [app.py](app.py) | 同資料的 Streamlit 版 |
| [G36/report/G36_Report.docx](G36/report/G36_Report.docx) | 整合更新版 Word 報告（含自動目錄、`BUG-03`、`U01`/`U02`、`G36` 分工；待 Word 更新頁碼後匯出同版 `G36_Report.pdf`） |
| [G36/slides/G36_Slides.pptx](G36/slides/G36_Slides.pptx) | 同版 12 頁可編輯 16:9 PowerPoint 簡報（另附 [G36_Slides.pdf](G36/slides/G36_Slides.pdf) 與互動版 [G36_Slides.html](G36/slides/G36_Slides.html)） |
| [G36/media/](G36/media/) | 約六分鐘影片講稿、字幕草稿與錄影檢核清單 |
| [G36/docs/](G36/docs/) | 依指引第 16 頁提交結構同步收錄之公開文件副本（含提案、字典、測試、AI 揭露與授權表） |
| [docs/TEST_LOG.md](docs/TEST_LOG.md) | `T01`–`T16` 測試驗收表、Skill 3 案例實測、`U01`/`U02` 與重跑紀錄 |
| [docs/U01_INDEPENDENT_RERUN.md](docs/U01_INDEPENDENT_RERUN.md) | 非主要作者（李宇澤）於全新乾淨資料夾完成之獨立重跑驗收紀錄（誤差 `0.000e+00`） |
| [docs/U02_USER_TEST_FORM.md](docs/U02_USER_TEST_FORM.md) | 同意試用者 `P1` 實測回饋表與依回饋完成之前端修正紀錄 |
| [docs/AI_WORKFLOW.md](docs/AI_WORKFLOW.md) | AI 協作流程圖、附錄 B Prompt 0–10 分評量表（2→10）與去識別化對話摘要 |
| [docs/actual_debug_record.md](docs/actual_debug_record.md) | 實際除錯（`BUG-01`、`BUG-02`、`AUDIT-01`、`BUG-03`）與 15＋5 未配對站點查核 |
| [docs/TEAM_RECORDS.md](docs/TEAM_RECORDS.md) | 團隊分工、會議決議、著作權與素材授權清單、私密隔離檢核 |
| [docs/操作教學.md](docs/操作教學.md) | 從零安裝、逐步執行與結果解讀 |
| `data/raw/` | 官方原始快照（`rentals_202606.zip` 因 >100 MB 不推入 Git，由 `00_download.py` 重取） |
| `data/processed/` | 整理後 CSV（含 `active_days`）、品質紀錄與地理資料（`station_hourly.csv` 46 MB 排除於 Git，重跑即重建） |
| `results/` | 本機 R 4.6.1 實際計算結果（含 `station_test_active_days.csv`）與 `sessionInfo.txt` |

## 教師評分規準證據對照表（對照指引 v1.1 第 18 頁 7 大構面）

| 評分構面（權重） | 關鍵評量要求 | 本專案可查核證據路徑與實測數字 | 目前狀態 |
|---|---|---|---|
| 1. 問題與設計 (15%) | 痛點、範圍、可檢驗指標、基準方案比較 | [docs/Proposal.md](docs/Proposal.md)（附錄 A 9 欄位、簡單基準「總量排名」vs.「容量標準化／營運日均」比較） | 已完成 |
| 2. 統計數理 (20%) | 方法適切、假設檢查、不確定性與限制 | [analysis/02_statistics.R](analysis/02_statistics.R)、[results/welch_test.csv](results/welch_test.csv)、[results/block_bootstrap.csv](results/block_bootstrap.csv)、[results/hac_model.csv](results/hac_model.csv)、[results/station_test_active_days.csv](results/station_test_active_days.csv)（Welch + 5,000 次區塊重抽樣 + HAC + 39 站分母敏感度檢定） | 已完成 |
| 3. 資料品質 (15%) | 多來源整合可追溯、缺失／未配對與偏差評估 | [data/source_manifest.json](data/source_manifest.json)、[docs/資料字典.md](docs/資料字典.md)、[data/processed/unmatched_stations.csv](data/processed/unmatched_stations.csv)、[docs/actual_debug_record.md](docs/actual_debug_record.md)（2 獨立來源 5 資料集、99.7658% 配對、15+5 `?` 字元稽核、39 站 `active_days` 揭露） | 已完成 |
| 4. 程式與重現 (15%) | R/Python 實質分工、獨立重跑、完整測試與環境鎖定 | [requirements.txt](requirements.txt)、[renv.lock](renv.lock)、[docs/test_results.txt](docs/test_results.txt)（`16/16 OK`）、[docs/U01_INDEPENDENT_RERUN.md](docs/U01_INDEPENDENT_RERUN.md)（非作者乾淨環境 `max_abs_diff = 0.000e+00`） | 程式與測試已完成；待定稿標記 `final-v1.0` |
| 5. AI 協作驗證 (15%) | Workflow、可重用 Skill、Prompt 評量、人為決策與真實除錯 | [docs/AI_WORKFLOW.md](docs/AI_WORKFLOW.md)（Prompt 2→10 分）、[docs/skills/youbike-data-quality-check/SKILL.md](docs/skills/youbike-data-quality-check/SKILL.md)（3 次實測 [execution_log.json](docs/skill_runs/execution_log.json)）、[docs/actual_debug_record.md](docs/actual_debug_record.md)（`BUG-02`/`AUDIT-01`/`BUG-03`） | 已完成 |
| 6. 表達交付 (10%) | 網站、Word/PDF、PPTX/PDF、影片／字幕一致且連結有效 | [G36/index.htm](G36/index.htm)（8 區塊、0 斷鏈）、[G36/report/G36_Report.docx](G36/report/G36_Report.docx)、[G36/slides/G36_Slides.pptx](G36/slides/G36_Slides.pptx)、[G36_Slides.pdf](G36/slides/G36_Slides.pdf)、[G36/media/](G36/media/) | 簡報 PPTX/PDF 已就緒；待 Word 匯出 `G36_Report.pdf` 與錄製 MP4 |
| 7. 合作管理 (10%) | 分工、交叉審查、每週會議與決議、授權清單與版本管理 | [docs/TEAM_RECORDS.md](docs/TEAM_RECORDS.md)（`G36` 4 人循環交叉審查＋4 筆非同步協作紀錄）、[LICENSE](LICENSE)、PR #1（`db2ec94e`） | 公開紀錄已完成；待全組確認 `final-v1.0` 與私密附錄 D |

## 附錄 B：AI 輸出驗證與 GitHub 11 項檢核表（對照指引第 22 頁）

- [x] **引用存在且支持主張**：官方資料網址、下載日與 SHA-256 皆經核對並記於 [data/source_manifest.json](data/source_manifest.json)。
- [x] **計算有獨立答案**：[tests/test_core.py](tests/test_core.py) 含手算小例子（A 站 12 時 2 筆、13 時 1 筆、B 站 12 時 1 筆 → 總數 4）及 Python SciPy vs. R `1e-10` 容差跨語言核對。
- [x] **測試含邊界與失敗**：`T01`–`T16`（16/16 通過）與 Skill 3 組案例（含重複 ID、非數值容量異常退出 code `2`）。
- [x] **無資料洩漏與過度因果推論**：日別與見車強度分析皆明確標示探索性關聯與單月限制（見 [docs/Proposal.md](docs/Proposal.md) 與報告第 7 節）。
- [x] **重要修改經人審查**：`BUG-02`、`AUDIT-01`、`BUG-03`（39 站分母偏差）與 `U02` 介面修正皆由學生真人審查／要求並留有文字與程式紀錄（[docs/actual_debug_record.md](docs/actual_debug_record.md)）。
- [x] **README 可操作**：含 OS、Python/R 版本、建立環境、1 秒最小示例指令與完整重跑順序。
- [x] **環境與資料版本固定**：已鎖定 [requirements.txt](requirements.txt) 與正式 [renv.lock](renv.lock)（R 4.6.1 / `renv 1.3.1`）。
- [x] **權利與秘密資訊檢查**：已備 [LICENSE](LICENSE)、[.env.example](.env.example)、[.gitignore](.gitignore)（排除 `.venv`、`station_hourly.csv` 等），且私密同意書與反思採隔離繳交。
- [ ] **交件版本已標記**：待全組定稿並同步 GitHub `main` 後建立 `final-v1.0` tag / release 與寫入最終 commit SHA。
- [x] **非主要作者重跑通過**：`李宇澤` 已於 2026-12-15 在全新乾淨資料夾完成 `U01`（9 步驟全過、統計 `max_abs_diff = 0.000e+00`，見 [docs/U01_INDEPENDENT_RERUN.md](docs/U01_INDEPENDENT_RERUN.md)）。
- [x] **限制已揭露**：已完整揭露 15＋5 未配對站點（95.03% 為 `?` 罕見字失真）、整點粒度、未滿足需求缺失，以及 39 站未滿 30 天（`BUG-03`）與敏感度檢定。

## 測試與執行環境

已於下列實測環境完成完整重跑驗證：
- **作業系統**：macOS 14.7.6（arm64）— 完整平台資訊見 [docs/python_environment.txt](docs/python_environment.txt)
- **Python**：3.12.16（虛擬環境 `.venv/`，套件版本鎖定於 [requirements.txt](requirements.txt)）
- **R**：4.6.1（正式鎖定檔見 [renv.lock](renv.lock) 及啟動檔 [.Rprofile](.Rprofile)、[renv/activate.R](renv/activate.R)，執行紀錄見 [results/sessionInfo.txt](results/sessionInfo.txt)）

### 建立環境（首次安裝需要網路）

```bash
python3.12 -m venv .venv
# macOS / Linux：source .venv/bin/activate
# Windows PowerShell：.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

R 環境若需於全新電腦還原：開啟專案目錄執行 R 並載入 `renv::restore()`（分析腳本僅使用 base R 與 `stats`，`renv.lock` 記錄 R 4.6.1 與 `renv 1.3.1`）。另保留 `analysis/run_r_webr.mjs` 作為無桌面 R 時的 WebR 備援入口。

## 最小示例與預期輸出／容差

- 公開最小示例：`G36/repro/rental_example_1000.csv`（或 `data/processed/rental_example_1000.csv`），為來源順序前 1,000 筆合法紀錄，僅供讀檔與計算驗證。
- 快速驗證指令（執行時間約 1 秒）：

```bash
.venv/bin/python -m unittest discover -s tests -v
.venv/bin/python src/check_quality.py data/raw/bike_availability.csv --output docs/skill_runs/normal_result.json
.venv/bin/python src/check_quality.py docs/skill_runs/duplicate_id_input.csv --output docs/skill_runs/duplicate_id_result.json
```

- 預期輸出與容差：
  - `unittest` **16 項**核心與邊界測試全數 `OK`（含已知手算例：A 站 12 時 2 筆、13 時 1 筆、B 站 12 時 1 筆，總數 4 筆，不去重；以及 `BUG-03` `active_days` 與 `station_test_active_days.csv` 一致性測試）。
  - `check_quality.py` 對官方正常檔回傳 exit code `0`（`status="pass"`, 1,752 站）；對重複 ID 與非數值容量異常檔回傳 exit code `2`（`status="rejected"`）。
  - R／Python 跨語言核對容差：p 值 `1e-10`、t 值 `1e-9`、區間端點 `1e-5`、Wilcoxon W `1e-6`。區塊重抽樣設定 `seed=1150601`、`block=7`、`repetitions=5000`。

## 完整重跑順序

```bash
.venv/bin/python src/00_download.py
.venv/bin/python src/01_prepare.py
.venv/bin/python src/03_geography.py
Rscript --vanilla analysis/02_statistics.R
.venv/bin/python src/04_build_dashboard.py
.venv/bin/python src/05_build_report.py
.venv/bin/python -m unittest discover -s tests -v
.venv/bin/python -m streamlit run app.py
```

第一步會驗證既有原始檔 SHA-256，僅缺檔時才連網下載（約 111 MB）；`01_prepare.py` 分塊彙總全月 735 MB CSV 通常約數十秒至數分鐘，其餘步驟均在數十秒內完成。若無網路，已附資料與離線 `G36/index.htm` 均可獨立運作。

## 已知問題（Known Issues）與研究限制

1. **未配對站名（15 站，0.234%）**：主要為交通局租借檔匯出時罕見字「瑠、廍、舘」變為 `?`（如 `?公公園` 對應 `瑠公公園`，佔未配對筆數 95.03%），嚴守不猜測修補原則保留於 `data/processed/unmatched_stations.csv`。
2. **站點營業天數不均（39 站未滿 30 天，17 站少於 20 天）**：已依 `BUG-03` 審查意見於 `station_summary.csv` 與網頁站點表保留 `active_days`，並以 `results/station_test_active_days.csv` 確認不改動探索性結論方向。
3. **其他資料粒度限制**：僅含 2026 年 6 月單月（30 天）；借車時間皆為整點；供需僅提供高／中／低有序等級；成功租借紀錄不含無車放棄借車的未滿足需求。
4. **定稿前尚待組員真人補齊項目**（`G36` 分工、`U01`、`U02` 與 `G36_Slides.pptx/.pdf` 已完成）：於 Microsoft Word 更新 `G36_Report.docx` 目錄並匯出同版 `G36_Report.pdf`；錄製 5–7 分鐘 MP4 影片並校對 SRT 字幕；同步推送更新至 GitHub 建立 `final-v1.0` release 與固定版本 ZIP；私密提交附錄 D 同意書、全班互評與個人反思。

## 來源、授權與隱私

- 原始資料來源、下載日、SHA-256 與「政府資料開放授權條款-第1版」見 [data/source_manifest.json](data/source_manifest.json)。
- 專案程式碼採 MIT License（見 [LICENSE](LICENSE)）；Plotly.js 採 MIT 授權（見 [G36/assets/plotly_LICENSE.txt](G36/assets/plotly_LICENSE.txt)）；無外部付費 API 依賴。
- 環境變數範例見 [`.env.example`](.env.example)（不含密碼或個人資訊）；私密反思、組內互評與簽名同意書（附錄 D）僅交教師私密收件區，絕不放入 repo 或公開成果包。
