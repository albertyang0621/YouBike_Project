# 實際錯誤修正與資料品質審查紀錄（依指引附錄 B）

本文件嚴格區分「AI 自行修正」與「資料品質審查／邊界迭代修正」，每項皆保留重現輸入、預期結果、實際修改前後與重測結果。

---

## 紀錄一（AI 自修）：R 讀取 Python 布林欄的型態不一致

- **錯誤編號／日期／發現人**：`BUG-01` ／ 2026-12-04 ／ AI（階段一實作測試，**非學生發現，不可冒充學生人工修正**）
- **重現輸入、預期結果與依據**：執行 `analysis/02_statistics.R` 讀取 `data/processed/station_summary.csv`，預期以 `matched_supply` 篩選出 1,747 個成功配對站點。
- **實際結果、影響與根本原因**：原本 `subset(station, matched_supply & is.finite(rentals_per_capacity_day))` 拋出 `operations are possible only for numeric, logical or complex types`。原因為 pandas 輸出 `True`/`False` 字串於部分 R 環境未自動解析為邏輯值。
- **AI 建議、人工判斷與修改前後**：
  - 修改前：`subset(station, matched_supply & is.finite(rentals_per_capacity_day))`
  - 修改後：`station$matched_supply <- tolower(as.character(station$matched_supply)) %in% c("true", "1")`
- **修正版本、重新測試與結果**：重跑 `analysis/02_statistics.R` 成功輸出全部結果檔，並通過跨語言 SciPy 核對。

---

## 紀錄二（本機重跑除錯）：`02_statistics.R` 執行時覆寫正式 `renv.lock`

- **錯誤編號／日期／發現人**：`BUG-02` ／ 2026-12-08 ／ 本機桌面 R 4.6.1 重跑審查（審查簽核人：李宇澤，確認日期：2026-12-15）
- **重現輸入、預期結果與依據**：在專案根目錄以本機 R 4.6.1 執行 `renv::snapshot()` 產出正式 `renv.lock` 後，重新執行 `Rscript analysis/02_statistics.R`；依指引第 10 頁預期 `renv.lock` 應維持完整套件鎖定內容。
- **實際結果、影響與根本原因**：原程式第 88–89 行無條件執行 `writeLines(..., "renv.lock")`，每次重跑皆會把 `renv::snapshot()` 產出的正式鎖定檔覆蓋回 1 行空殼 JSON。
- **修改前後**：
  - 修改前：無條件寫入 1 行 JSON 至 `renv.lock`。
  - 修改後：改為 `if (!file.exists("renv.lock")) { writeLines(..., "renv.lock") }`，僅在完全沒有 `renv.lock` 時寫入備援版本。
- **修正版本、重新測試與結果**：2026-12-08 於 macOS 14.7.6 以 `Rscript --vanilla analysis/02_statistics.R` 重跑後，`renv.lock` 完整保留 `renv 1.3.1` 鎖定結構，所有統計結果不變。

---

## 紀錄三（資料品質與邊界審查迭代）：強化 `validate_stations()` 異常防呆與擴充測試

- **錯誤編號／日期／發現人**：`AUDIT-01` ／ 2026-12-08 ／ 資料品質邊界審查迭代（對應 Vibe Coding 需求：「聚焦資料品質與邊界審查，為 `check_quality.py` 擴充異常情境測試」；審查簽核人：李宇澤，確認日期：2026-12-15，Commit SHA：`[待提交 Git 後補填]`）
- **重現輸入、預期結果與依據**：依指引第 11 頁「邊界測試」要求，對 `src/01_prepare.py` 的 `validate_stations()` 輸入（1）僅含空白字元的 `stop_name="   "`、（2）非數值字串 `capacity="abc"`、（3）超出北臺灣範圍座標 `latitude=35.0`、（4）未知供需等級 `category="極低"`，預期皆應回傳明確 `ValueError` 並由 `check_quality.py` 以 exit code `2` 拒絕進入合併。
- **實際結果、影響與根本原因**：審查原碼發現 `validate_stations()` 僅檢查 `isna()` 而未檢查純空白站名；且直接比較 `df.capacity <= 0` 在欄位混入非數值字串時會拋出不具說明性的 `TypeError`，而非標準資料品質錯誤；同時 `tests/test_core.py` 缺少座標越界、未知等級與 `check_quality.py` CLI 實測。
- **修改前後**：
  - `src/01_prepare.py`：新增 `df.stop_name.astype(str).str.strip().eq("").any()` 檢查，並改以 `pd.to_numeric(..., errors="coerce")` 驗證 `capacity`、`longitude`、`latitude`。
  - `tests/test_core.py`：由 11 項擴充至 **15 項單元測試**（新增 `test_unknown_category_rejected`、`test_out_of_bounds_coordinates_rejected`、`test_blank_name_and_nonnumeric_capacity_rejected`、`test_skill_checker_cli_normal_and_rejected`）。
  - `docs/skill_runs/`：新增第 3 組異常實測 `invalid_capacity_input.csv`（`capacity="abc"`）並於本機 Python 3.12.16 重跑全部 3 組 Skill 案例。
- **修正版本、重新測試與結果**：2026-12-08 執行 `.venv/bin/python -m unittest discover -s tests -v` **15/15 通過**（`docs/test_results.txt`）；`check_quality.py` 3 組案例（正常 exit `0`、重複 ID exit `2`、非數值容量 exit `2`）全數通過（`docs/skill_runs/execution_log.json`）。

---

## 紀錄四（學生真人發現與修正）：`BUG-03` — 每車柱日均強度分母一律除以 30 天未保留 `active_days`

- **錯誤編號／日期／發現人**：`BUG-03` ／ `2026-12-17` ／ `李宇澤`（學生真人審查發現並要求修正）
- **重現輸入、預期結果與依據**：檢視 `data/processed/station_daily_observed.csv` 與 `src/01_prepare.py` 第 137、141 行計算 `average_per_calendar_day = rent_count / len(daily)` 與 `rentals_per_capacity_day = average_per_calendar_day / capacity`。預期若存在月中新啟用或暫停營運之站點，應保留實際有交易天數（`active_days`），揭露未滿 30 天站點並驗證分母選擇是否改變統計結論。
- **實際結果、影響與根本原因**：實測 1,747 個配對站點中，共有 **39 站**當月有交易天數未滿 30 天、**17 站**甚至少於 20 天：
  - `林安泰古厝`（高見車）：`active_days = 9` 天，30 天分母強度 `0.847` vs. 實際營運日均 `2.824` 次／車柱／日
  - `臺北當代藝術館`（高見車）：`active_days = 9` 天，30 天分母強度 `1.139` vs. 實際營運日均 `3.796` 次／車柱／日
  - `通安區民活動中心`（高見車）：`active_days = 11` 天，30 天分母強度 `1.988` vs. 實際營運日均 `5.420` 次／車柱／日
  - `樹德公園`（**中見車組**）：`active_days = 14` 天，30 天分母強度 `1.574` 被腰斬（實際營運日均為 `3.372` 次／車柱／日）
  原版未在 `station_summary.csv` 保留 `active_days` 欄位，亦未於報告限制或 R 統計中執行分母敏感度檢定。
- **人工判斷與修改前後**：
  - `src/01_prepare.py`：由 `station_daily_observed` 計算各站 `active_days` 並保留於 `station_summary.csv`，同時新增 `average_per_active_day` 與 `rentals_per_capacity_active_day`；於 `quality_report.json` 記錄 `matched_stations_under_30_active_days`（`39`）與 `matched_stations_under_20_active_days`（`17`）。
  - `analysis/02_statistics.R`：保留原 `station_test.csv`，另以 `rentals_per_capacity_active_day` 新增 R 敏感度檢定輸出 `results/station_test_active_days.csv`。
  - `src/dashboard_template.html` & `src/05_build_report.py`：網頁站點表新增「有交易天數」欄並加註 39/17 站限制；報告第 5.3、6.1、7 節與附錄 B 完整揭露實例與敏感度結果。
  - `tests/test_core.py`：新增第 16 項測試 `test_active_days_column_and_sensitivity_match`。
- **修正版本、重新測試與結果**：2026-12-17 重跑全流程後，`results/station_test_active_days.csv` 顯示高／中見車營運日強度中位數分別為 `3.482` vs. `6.429`（`W = 20,150`, `p = 1.25e-06`, `rank_biserial = -0.437`），探索性結論方向維持一致；`unittest` **16/16 全部通過**（見 `docs/test_results.txt`）。

---

## 資料高風險查核：15 個未配對租借站名與 5 個供需未配對站點核對

針對 `data/processed/unmatched_stations.csv`（15 站、14,775 筆，佔全月 0.234%）與 `data/processed/supply_without_rental_match.csv`（5 站）逐一人工核對結果如下：

| 類別 | 站點數 | 租借筆數 | 佔未配對筆數比例 | 具體站名與成因查核 | 處理原則 |
|---|---:|---:|---:|---|---|
| 罕見字編碼損毀（`?` 取代） | 5 | 14,041 | 95.03% | `?公公園`（6,602）↔ `瑠公公園`、`糖?文化園區`（3,478）↔ `糖廍文化園區`、`公?承德路口`（2,008）↔ `公舘承德路口`、`公?西安街二段口`（1,416）↔ `公舘西安街二段口`、`崇仰公園(公?路255巷)`（537）↔ `崇仰公園(公舘路255巷)`。此 5 站**完全對應**供需表未配對的 5 站，成因為交通局原始租借檔匯出時罕見字（瑠、廍、舘）失真為 `?`。 | 嚴守不猜測修補原則：保留於全市總量，供需分組比較排除並公開清單揭露。 |
| 供需快照未收錄之一般站點 | 6 | 699 | 4.73% | `幼華中學(大業路)`（314）、`景勤二號公園`（136）、`洲子二號公園`（120）、`六張犁社會住宅B基地`（106）、`地熱谷(光明路)`（22）、`永春高中`（1）。可能為月中新設、調整或跨區站點。 | 保留於全市總量，不憑空填補容量或等級。 |
| 維修／服務／放置場站點 | 4 | 35 | 0.24% | `濱江第二放置場`（14）、`蘆洲維修中心`（14）、`3樓客服中心`（4）、`內湖服務中心`（3）。屬系統營運或測試場站。 | 保留於原始總量稽核，不納入公開站點供需比較。 |

### 其他已確認之高風險限制
1. 公開租借時間分鐘值全為 `00`（6,309,401 筆），不可將同站同時同車種多列誤判為重複交易而刪除。
2. 見車與見位公開檔僅含 `高／中／低` 有序等級，不轉換為假造百分比或推估未來缺車機率。
