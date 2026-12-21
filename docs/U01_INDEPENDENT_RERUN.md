# U01 非主要作者獨立重跑驗收紀錄（依指引第 10 頁）

本紀錄用於驗證：非主要作者從僅含原始輸入、原始碼與鎖定檔的**全新空白資料夾**出發，依 `README.md` 建立獨立環境後，能否完整重建所有資料表、統計檢定、離線互動網站、Word 報告與測試結果。

> 註：本次重跑執行於 2026-12-15 組別定名之前，當時目錄名為 `GXX/`，現已正式定名為 `G36/`。

---

## 1. 驗收基本資料

| 欄位 | 內容 |
|---|---|
| **測試者（非主要作者）** | `李宇澤` |
| **驗收日期** | `2026-12-15` |
| **測試方式** | 建立獨立全新資料夾 `U01_clean_rerun`（事前明確排除 `.venv`、`data/processed/`、`results/`、`GXX/index.htm`、`GXX/assets/*.png`、`GXX/assets/plotly.min.js`、`GXX/report/GXX_Report.docx` 等所有已產出檔案），從零建立 `.venv` 並重建全套產物。 |
| **作業系統** | `macOS 14.7.6`（`arm64`，Mac） |
| **Python 環境** | `Python 3.12.16`（以 `uv venv --python 3.12 .venv` 建立獨立虛擬環境，依 `requirements.txt` 安裝 45 個套件） |
| **R 環境** | `R 4.6.1`（`aarch64-apple-darwin23`，搭配既有 `renv.lock` 與 `Rscript --vanilla` 執行） |
| **對應版本** | 本專案 `test-v0.2`（正式交件標籤與 commit SHA 待建立 GitHub 後補填） |

---

## 2. 逐步驟指令、耗時與實測結果

全程 9 個步驟皆依序完成且無任何程式碼修改（總耗時約 52.80 秒，不含建立 `.venv` 約 13 秒）：

| 步驟 | 執行指令 | Exit Code | 耗時（秒） | 實際輸出摘要 | 判定 |
|---|---|---:|---:|---|---|
| 1 | `.venv/bin/python src/00_download.py` | `0` | `0.21` | 驗證 6 份原始檔 SHA-256 皆通過（`Verified ...`） | 通過 |
| 2 | `.venv/bin/python src/01_prepare.py` | `0` | `19.63` | 分塊讀取 6,309,401 筆；配對 1,747 站、未配對 14,775 筆 | 通過 |
| 3 | `.venv/bin/python src/03_geography.py` | `0` | `4.88` | 轉換 12 行政區界並指派站點行政區 | 通過 |
| 4 | `Rscript --vanilla analysis/02_statistics.R` | `0` | `2.56` | 產出 7 份統計 CSV、`sessionInfo.txt` 與 `R_run.log` | 通過 |
| 5 | `.venv/bin/python src/04_build_dashboard.py` | `0` | `10.08` | 重建 `GXX/index.htm`（1,161,479 bytes）、`plotly.min.js` 與 6 張圖表 | 通過 |
| 6 | `.venv/bin/python src/05_build_report.py` | `0` | `1.02` | 重建 `GXX/report/GXX_Report.docx`（238,287 bytes） | 通過 |
| 7 | `.venv/bin/python -m unittest discover -s tests -v` | `0` | `13.59` | **15 項單元測試全部 `ok`**（含 R／SciPy 獨立核對） | 通過 |
| 8 | `.venv/bin/python src/check_quality.py data/raw/bike_availability.csv --output docs/skill_runs/u01_normal.json` | `0` | `0.42` | `status: "pass"`, `rows: 1752`, `unique_station_ids: 1752` | 通過 |
| 9 | `.venv/bin/python src/check_quality.py docs/skill_runs/duplicate_id_input.csv --output docs/skill_runs/u01_dup.json` | `2` | `0.41` | `status: "rejected"`, `"stations: duplicate station ID; stop before merging"` | 通過 |

---

## 3. 新舊資料夾輸出數值比對（容差檢核）

將全新資料夾重跑產物與原專案目錄逐欄比對，確認確定性清理與隨機重抽樣（同 OS／同 `R 4.6.1` 與相同 `seed=1150601`）結果**完全一致**：

### 3.1 `data/processed/quality_report.json` 比對

| 指標 | 原專案數值 | 全新資料夾重跑數值 | 是否完全一致 |
|---|---:|---:|---|
| `raw_rental_rows` | `6,309,401` | `6,309,401` | 是 |
| `valid_rental_rows` | `6,309,401` | `6,309,401` | 是 |
| `matched_station_names` | `1,747` | `1,747` | 是 |
| `unmatched_rental_rows` | `14,775` | `14,775` | 是 |
| `matched_rental_share` | `0.9976582563067398` | `0.9976582563067398` | 是 |

### 3.2 `results/*.csv` 統計輸出容差檢核

| 結果檔 | 檢核容差標準 | 實測最大絕對誤差（`max_abs_diff`） | 判定 |
|---|---|---:|---|
| `welch_test.csv` | t `1e-9`、p `1e-10`、CI `1e-5` | `0.000e+00` | 通過 |
| `station_test.csv` | W `1e-6`、p `1e-10` | `0.000e+00` | 通過 |
| `block_bootstrap.csv` | `seed=1150601`, `reps=5000` | `0.000e+00` | 通過 |
| `hac_model.csv` | Newey–West lag=3 係數與 p 值 | `0.000e+00` | 通過 |
| `baseline_comparison.csv` | Spearman rho、前十重疊數與 Jaccard | `0.000e+00` | 通過 |

---

## 4. 觀察到的環境提醒與驗收結論

- **環境提醒（非錯誤）**：於部分受限權限執行 `03_geography.py` 與 `04_build_dashboard.py` 時，Matplotlib 會將快取改寫至系統暫存目錄並輸出提示訊息（`mkdir -p failed for path ~/.matplotlib ... created a temporary cache directory`），不影響產圖與數值結果。
- **複製品清理與修正結論**：驗收過程無需修改任何程式碼即一次通過；比對完成後已移除暫存資料夾 `U01_clean_rerun`，不佔用額外磁碟空間。
- **結論**：已確認從僅含原始資料與程式碼的全新資料夾出發，照 `README.md` 可於約 1 分鐘內完整重現本專題全部數據、統計檢定、互動網頁與報告草稿（`U01` 已由非主要作者 李宇澤 驗收通過）。
