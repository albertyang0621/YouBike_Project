# 臺北市 YouBike 使用熱度與歷史供需等級分析

本專案使用臺北市政府與行政院人事行政總處之官方公開資料，完成 2026 年 6 月（6,309,401 筆成功交易、30 天、1,762 個租借站名、1,747 個配對供需站點）的使用熱度、日別比較與站點供需分析。本版已完成本機 macOS 14.7.6 的 Python 3.12.16 與桌面 R 4.6.1（`renv 1.3.1`）重跑驗證，組別、公開署名、分工審查與影片錄製仍須由組員依真實情況補齊後定稿。

## 組別、成員與版本資訊

- **組別代號**：`[GXX 待填寫]`
- **成員公開署名與交叉審查**：見 [docs/TEAM_RECORDS.md](docs/TEAM_RECORDS.md)（`[待填寫]`）
- **GitHub Repository**：`[待建立並填入網址]`
- **交件版本**：`final-v1.0`（Commit SHA：`[定稿後填入 git rev-parse HEAD]`）

## 最快看成果

解壓縮後，以 Chrome、Edge 或 Firefox 開啟 `GXX/index.htm`。資料、Plotly.js 與行政區界都在本地，無須登入、API 金鑰或網路即可篩選。

主要結果：6,309,401 筆紀錄，30 天，1,762 個租借站名；1,747 個站名可配對供需表，按交易筆數的配對率 99.7658%。放假日平均每日較辦公日少約 24,694 次，但 Welch 與 7 天循環區塊重抽樣的 95% 區間皆含零；中見車組（n=42）的每車柱日均強度中位數（6.43）高於高見車組（n=1,705，中位數 3.48），且總量與強度排名前十名僅 3 站重疊。

## 檔案入口

| 位置 | 內容 |
|---|---|
| `GXX/index.htm` | 完整離線互動儀表板（已擴充至課程要求 8 大區塊） |
| `GXX/repro/` | 快速重現說明與公開最小示例資料（`rental_example_1000.csv`） |
| `app.py` | 同資料的 Streamlit 版 |
| `GXX/report/GXX_Report.docx` | 整合更新版 Word 報告（含自動目錄功能變數，待 Word 更新頁碼後匯出 PDF） |
| `GXX/slides/` | 簡報來源與 `YouBike_Slides.pdf`（待匯出與補填 `.pptx`） |
| `GXX/media/` | 約六分鐘影片講稿、字幕草稿與錄影檢核清單 |
| `docs/TEST_LOG.md` | `T01`–`T15` 測試驗收表、Skill 實測與重跑紀錄 |
| `docs/AI_WORKFLOW.md` | AI 協作流程圖、Prompt 0–10 分評量表與去識別化對話摘要 |
| `docs/actual_debug_record.md` | 實際除錯（`BUG-01`、`BUG-02`、`AUDIT-01`）與 15＋5 未配對站點查核 |
| `docs/TEAM_RECORDS.md` | 團隊分工、會議決議、著作權與素材授權清單、私密隔離檢核 |
| `docs/操作教學.md` | 從零安裝、逐步執行與結果解讀 |
| `data/raw/` | 官方原始快照（`rentals_202606.zip` 因 >100 MB 不推入 Git，由 `00_download.py` 重取） |
| `data/processed/` | 整理後 CSV、品質紀錄與地理資料（`station_hourly.csv` 46 MB 排除於 Git，重跑即重建） |
| `results/` | 本機 R 4.6.1 實際計算結果與 `sessionInfo.txt` |

## 測試與執行環境

已於下列實測環境完成完整重跑驗證：
- **作業系統**：macOS 14.7.6（arm64）— 完整平台資訊見 `docs/python_environment.txt`
- **Python**：3.12.16（虛擬環境 `.venv/`，套件版本鎖定於 `requirements.txt`）
- **R**：4.6.1（正式鎖定檔見 `renv.lock` 及啟動檔 `.Rprofile`、`renv/activate.R`，執行紀錄見 `results/sessionInfo.txt`）

### 建立環境（首次安裝需要網路）

```bash
python3.12 -m venv .venv
# macOS / Linux：source .venv/bin/activate
# Windows PowerShell：.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

R 環境若需於全新電腦還原：開啟專案目錄執行 R 並載入 `renv::restore()`（分析腳本僅使用 base R 與 `stats`，`renv.lock` 記錄 R 4.6.1 與 `renv 1.3.1`）。另保留 `analysis/run_r_webr.mjs` 作為無桌面 R 時的 WebR 備援入口。

## 最小示例與預期輸出／容差

- 公開最小示例：`GXX/repro/rental_example_1000.csv`（或 `data/processed/rental_example_1000.csv`），為來源順序前 1,000 筆合法紀錄，僅供讀檔與計算驗證。
- 快速驗證指令（執行時間約 1 秒）：

```bash
.venv/bin/python -m unittest discover -s tests -v
.venv/bin/python src/check_quality.py data/raw/bike_availability.csv --output docs/skill_runs/normal_result.json
.venv/bin/python src/check_quality.py docs/skill_runs/duplicate_id_input.csv --output docs/skill_runs/duplicate_id_result.json
```

- 預期輸出與容差：
  - `unittest` 15 項核心與邊界測試全數 `OK`（含已知手算例：A 站 12 時 2 筆、13 時 1 筆、B 站 12 時 1 筆，總數 4 筆，不去重）。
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

第一步會驗證既有原始檔 SHA-256，僅缺檔時才連網下載（約 111 MB）；`01_prepare.py` 分塊彙總全月 735 MB CSV 通常約數十秒至數分鐘，其餘步驟均在數十秒內完成。若無網路，已附資料與離線 `GXX/index.htm` 均可獨立運作。

## 已知問題（Known Issues）與研究限制

1. **未配對站名（15 站，0.234%）**：主要為交通局租借檔匯出時罕見字「瑠、廍、舘」變為 `?`（如 `?公公園` 對應 `瑠公公園`，佔未配對筆數 95.03%），嚴守不猜測修補原則保留於 `data/processed/unmatched_stations.csv`。
2. **資料粒度限制**：僅含 2026 年 6 月單月（30 天）；借車時間皆為整點；供需僅提供高／中／低有序等級；成功租借紀錄不含無車放棄借車的未滿足需求。
3. **待組員真人補齊項目（定稿前）**：套用教師提供之網頁樣版並替換 `GXX` 為正式組別；由組員確認 `git diff` 並提交各自帳號之 commit；非主要作者新資料夾獨立重跑（`U01`）；同意試用者測試（`U02`）；於 Microsoft Word 更新 `GXX_Report.docx` 目錄並匯出同版 PDF；匯出與補填 `GXX_Slides.pptx/.pdf`；錄製 5–7 分鐘 MP4 影片並同步 SRT 字幕；私密提交附錄 D 同意書、他組互評與個人反思。

## 來源、授權與隱私

- 原始資料來源、下載日、SHA-256 與「政府資料開放授權條款-第1版」見 `data/source_manifest.json`。
- 專案程式碼採 MIT License（見 [LICENSE](LICENSE)）；Plotly.js 採 MIT 授權（見 [GXX/assets/plotly_LICENSE.txt](GXX/assets/plotly_LICENSE.txt)）；無外部付費 API 依賴。
- 環境變數範例見 [`.env.example`](.env.example)（不含密碼或個人資訊）；私密反思、組內互評與簽名同意書（附錄 D）僅交教師私密收件區，絕不放入 repo 或公開成果包。
