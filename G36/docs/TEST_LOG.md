# 測試、跨語言核對與重跑驗收紀錄（依指引第 10–11 頁）

最後更新日期：2026-12-17（含 12-08 本機實測、12-15 U01/U02 與 12-17 BUG-03 修正重跑）。

## 1. 核心程式、邊界與統計測試表（`T01`–`T16`）

完整執行指令：`.venv/bin/python -m unittest discover -s tests -v`（原始輸出存於 `docs/test_results.txt`）。

| 測試編號 | 測試層次 | 對應測試函式 | 輸入與預期／容差 | 實際結果與證據 | 判定 |
|---|---|---|---|---|---|
| T01 | 資料 | `test_normal_data` | 官方 `bike_availability.csv`（1,752 站），預期無例外通過 | 通過（`docs/test_results.txt`） | 通過 |
| T02 | 資料／邊界 | `test_duplicate_id_stops_analysis` | 插入重複 `stop_id`，預期拋出 `ValueError("duplicate")` 中止合併 | 通過 | 通過 |
| T03 | 邊界 | `test_empty_table_rejected` | 0 列空表，預期拋出 `ValueError("empty")` | 通過 | 通過 |
| T04 | 邊界 | `test_illegal_capacity_rejected` | `capacity=0`，預期拋出 `ValueError("positive")` | 通過 | 通過 |
| T05 | 資料 | `test_many_to_one_merge_guard` | 右表鍵重複時呼叫 `safe_merge`，預期拋出 `ValueError("nonunique")` | 通過 | 通過 |
| T06 | 資料 | `test_station_suffix_preserved` | NFKC 與空白清理後保留 `_1`/`_2` 差異 | `"  Ａ站_1  " -> "A站_1"`，`_1 != _2` | 通過 |
| T07 | 計算 | `test_known_count_and_rounded_times` | 手算小例子（A 站 12 時 2 筆、13 時 1 筆、B 站 12 時 1 筆），預期總數 4、`(A,12)=2` | 實際計數與手算完全一致 | 通過 |
| T08 | 資料／計算 | `test_full_data_conservation` | 全月 `daily_city.csv` 與 `station_summary.csv` 加總均須等於 `quality_report.json` 之 `6,309,401` 筆、30 天 | 完全守恆（6,309,401 筆、30 天） | 通過 |
| T09 | 資料 | `test_calendar_is_actual_second_source` | 驗證 2026-06-19（端午節）為放假日、全月共 9 天放假日 | `is_holiday=1`、合計 9 天 | 通過 |
| T10 | 計算／統計 | `test_R_welch_matches_independent_python` | R 4.6.1 `welch_test.csv` vs Python `scipy.stats.ttest_ind`，容差 t `1e-9`、p `1e-10`、區間 `1e-5` | 誤差小於容差，完全一致 | 通過 |
| T11 | 計算／統計 | `test_R_station_test_matches_independent_python` | R 4.6.1 `station_test.csv` vs Python `scipy.stats.mannwhitneyu`，容差 W `1e-6`、p `1e-10` | 誤差小於容差，完全一致 | 通過 |
| T12 | 邊界（新增） | `test_unknown_category_rejected` | 未知見車等級 `"極低"`，預期拋出 `ValueError("unknown category")` | 2026-12-08 新增並通過 | 通過 |
| T13 | 邊界（新增） | `test_out_of_bounds_coordinates_rejected` | 越界緯度 `35.0`，預期拋出 `ValueError("coordinates outside")` | 2026-12-08 新增並通過 | 通過 |
| T14 | 邊界（新增） | `test_blank_name_and_nonnumeric_capacity_rejected` | 純空白站名 `"   "` 與非數值容量 `"N/A"`，預期分別拋出對應 `ValueError` | 2026-12-08 新增並通過 | 通過 |
| T15 | 系統（新增） | `test_skill_checker_cli_normal_and_rejected` | 實跑 `src/check_quality.py` CLI 正常檔與重複鍵檔，預期 exit code `0`／`2` 與 JSON `pass`／`rejected` | 2026-12-08 新增並通過 | 通過 |
| T16 | 資料／統計（`BUG-03`） | `test_active_days_column_and_sensitivity_match` | 驗證 `active_days` 欄位（1–30 天）、`樹德公園` 14 天數值（`1.5738` vs `3.3724`）及 `station_test_active_days.csv` 與 Python SciPy 一致 | 2026-12-17 依李宇澤審查修正新增並通過 | 通過 |

## 2. 可重用 Skill 實測紀錄（`S01`–`S03`）

詳見 `docs/skill_runs/execution_log.json`（2026-12-08 於本機 `.venv/bin/python` 3.12.16 重跑）。

| 編號 | 情境 | 輸入檔案 | 預期 Exit Code / 狀態 | 實際結果檔 | 判定 |
|---|---|---|---|---|---|
| S01 | 正常官方檔 | `data/raw/bike_availability.csv` | `0` / `pass`（1,752 站） | `docs/skill_runs/normal_result.json` | 通過 |
| S02 | 異常：重複 ID | `docs/skill_runs/duplicate_id_input.csv` | `2` / `rejected`（中止合併） | `docs/skill_runs/duplicate_id_result.json` | 通過 |
| S03 | 異常：非數值容量 | `docs/skill_runs/invalid_capacity_input.csv` | `2` / `rejected`（`capacity="abc"`） | `docs/skill_runs/invalid_capacity_result.json` | 通過 |

## 3. 系統、重跑與使用者驗收紀錄（`R01`、`B01`、`U01`、`U02`）

| 編號 | 測試層次 | 測試環境與執行內容 | 結果與證據 | 狀態 |
|---|---|---|---|---|
| B01 | 系統（介面） | Chrome Headless 測試搜尋、無結果篩選、手機版無橫向捲軸 | `docs/browser_test_results.json`（0 JS 錯誤） | 已通過（待套用教師樣版後再測） |
| R01 | 重現（本機） | 2026-12-08 於 macOS 14.7.6（arm64）、Python 3.12.16、本機桌面 R 4.6.1 + `renv 1.3.1` 完整重跑 `00`→`01`→`03`→`02_statistics.R`→`04`→15 項測試 | `docs/preparation_run.log`、`results/sessionInfo.txt`、`renv.lock`、`docs/python_environment.txt`；與原 WebR 結果完全一致 | 通過 |
| U01 | 獨立重跑（非主要作者） | 2026-12-15 於全新獨立資料夾 `U01_clean_rerun`（macOS 14.7.6、Python 3.12.16、R 4.6.1）從零建立 `.venv` 並依序重跑 `00`→`01`→`03`→`02`→`04`→`05`→15 項測試→Skill 2 案例 | 詳見 `docs/U01_INDEPENDENT_RERUN.md`；5 份統計結果 `max_abs_diff = 0.000e+00`、15/15 測試通過 | **通過（測試者：李宇澤）** |
| U02 | 使用者測試 | 2026-12-15 邀請 1 位同意試用者 `P1` 以 Mac Chrome 實測 `G36/index.htm`：4/4 任務完成、Q1/Q2 圖表判讀全對，並依回饋修補步驟 3 空結果與橫軸四捨五入（見 `docs/U02_USER_TEST_FORM.md`） | `src/dashboard_template.html` 已更新並重建 `G36/index.htm` | **通過（1 位試用者 P1，已依回饋修正介面）** |
