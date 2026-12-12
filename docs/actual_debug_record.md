# 實際錯誤修正紀錄

## R 讀取 Python 布林欄的型態不一致

觸發：執行 `analysis/run_r_webr.mjs`，R 程式讀取 Python 輸出的 station_summary.csv。

原始程式：`subset(station, matched_supply & is.finite(rentals_per_capacity_day))`。

實際錯誤：`operations are possible only for numeric, logical or complex types`。

原因：Python CSV 的 True／False 在此 R 讀檔環境中成為字串，直接作邏輯相與會失敗。

修正：讀檔後明確執行 `station$matched_supply <- tolower(as.character(station$matched_supply)) %in% c('true','1')`。

重測：同一份 R 原始碼實際執行完畢，輸出九份結果／環境檔；11 項 Python 核心測試包含獨立核對 R 結果。

本次修正由 AI 執行，學生人工審查尚待完成。本紀錄不宣稱組員已經發現或修正此問題。

## 資料高風險查核

公開租借時間的分鐘全為 0，故不能用整列相同判定重複交易。沒有去重，並以人工可計算的小例子驗證兩筆同站同時的紀錄仍計為兩次。

見車與見位公開檔只有 category，故使用群組比較，不計算假造的精確見車率相關或未來缺車機率。

來源站名含問號，未進行猜測替換；未配對 14,775 筆保留於總量，供需比較排除並揭露。
