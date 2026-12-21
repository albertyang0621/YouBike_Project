---
name: youbike-data-quality-check
description: 檢查 YouBike 站點資料的欄位、唯一鍵、容量、座標與供需等級，適用於下載新快照或合併前的資料審查。
---

# YouBike 資料品質檢查

本檔是可隨課程專案使用的技能規格，不是已安裝的個人技能。

輸入：CSV，必含 stop_id、stop_name、capacity、longitude、latitude、category。站點ID以字串處理。

執行：從專案根目錄執行 `python src/check_quality.py 輸入.csv --output 結果.json`。

步驟：確認必要欄、非空表、必填值、非空白站名、唯一ID、數值型正容量、合理地理範圍（東經 120–123、北緯 24–26）及高／中／低等級。合併時另以 many_to_one 或 one_to_one 驗證關係，列數及未配對比例須留存。

輸出：JSON，status 為 pass 或 rejected；成功給列數與唯一ID數；失敗指出原因與停止合併的處理。Exit code：成功0，異常2。

禁止事項：不猜測受損站名，不將 category 轉造成百分比，不以站點ID單獨判斷時序資料重複，不以AI文字宣告統計結論有效。

驗證（實際執行案例，詳見 `docs/skill_runs/execution_log.json`）：
1. **正常案例**：輸入 `data/raw/bike_availability.csv`（1,752 站），實測 exit code `0`，輸出 `docs/skill_runs/normal_result.json`（`status: "pass"`, `unique_station_ids: 1752`）。
2. **邊界／異常案例 A（重複鍵）**：輸入 `docs/skill_runs/duplicate_id_input.csv`（含重複 `stop_id`），實測 exit code `2`，輸出 `docs/skill_runs/duplicate_id_result.json`（`status: "rejected"`, `"stations: duplicate station ID; stop before merging"`），成功阻擋合併膨脹。
3. **邊界／異常案例 B（非數值容量）**：輸入 `docs/skill_runs/invalid_capacity_input.csv`（`capacity="abc"`），實測 exit code `2`，輸出 `docs/skill_runs/invalid_capacity_result.json`（`status: "rejected"`, `"stations: capacity must be positive"`）。

限制：只能查核形式與定義，不保證來源真實、期間一致或統計假設成立；新增資料來源須另外確認期間、授權及欄位說明。出錯時停止後續分析，保留來源，請負責人審查後再重跑。
