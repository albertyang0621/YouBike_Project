# YouBike 使用熱度與歷史供需分析

本專案使用真實官方公開資料，完成 2026 年 6 月的使用熱度、日別比較與站點供需分析。這是 AI 協助完成的課程研究草稿，學生須核對理解、分工與交叉審查後定稿。

## 最快看成果

解壓縮後，以 Chrome、Edge 或 Firefox 開啟 `GXX/index.htm`。資料、Plotly.js 與行政區界都在本地，無須登入、API 金鑰或網路即可篩選。GXX 是尚待填入的組別代號，不是虛構的正式組別。

主要結果：6,309,401 筆紀錄，30 天，1,762 個租借站名；1,747 個站名可配對供需表，按交易筆數的配對率 99.7658%。見車與見位檔只有高／中／低等級，沒有精確百分比。未來庫存預測不在本版範圍。

## 檔案入口

| 位置 | 內容 |
|---|---|
| `GXX/index.htm` | 完整離線互動儀表板 |
| `app.py` | 同資料的 Streamlit 版 |
| `GXX/report/` | 可編輯 Word 與同版 PDF 報告草稿 |
| `GXX/slides/` | 簡報入口與匯出說明 |
| `GXX/media/` | 約六分鐘影片講稿、字幕與錄影安排 |
| `docs/操作教學.md` | 從零安裝與逐步執行、結果解讀 |
| `data/raw/` | 官方原始快照，保留不覆寫 |
| `data/processed/` | 整理後 CSV、品質紀錄與地理資料 |
| `results/` | 實際 R 計算結果與執行環境 |
| `docs/` | 資料字典、AI 協作、測試、交件清單與待填紀錄 |

## Python 環境

測試環境為 Linux、Python 3.12；套件版本見 `requirements.txt`，完整平台資訊見 `docs/python_environment.txt`。Windows／macOS 須在本機重跑驗收。先於終端機切換到本專案根目錄：

```bash
python -m venv .venv
# Windows PowerShell：.venv\Scripts\Activate.ps1
# Windows cmd：.venv\Scripts\activate.bat
# macOS / Linux：source .venv/bin/activate
python -m pip install -r requirements.txt
```

## 完整重跑順序

```bash
python src/00_download.py
python src/01_prepare.py
python src/03_geography.py
Rscript analysis/02_statistics.R
python src/04_build_dashboard.py
python -m unittest discover -s tests -v
python -m streamlit run app.py
```

第一步驗證已附的原始檔；只有檔案缺失時才從記錄的官方網址下載，SHA-256 不同會停止，避免把更新後的供需資料混入本版。全月 CSV 在 ZIP 中約 735 MB，原始 ZIP 約 111 MB；Python 採分塊讀取。彙總約數十秒到數分鐘，依電腦而異；其餘分析通常在數十秒內完成。首次安裝套件、缺檔下載需要網路，已附結果及離線 HTML 不需要網路。

若本機沒有桌面 R，可用 Node.js 和同一份 R 原始碼：

```bash
npm install
node analysis/run_r_webr.mjs
```

本次確實以 WebR 0.6.1 所附 R 4.6.0 執行；不是用 Python 假裝產生 R 結果。`results/sessionInfo.txt` 為實際輸出。分析僅用 base R 與 stats，`renv.lock` 記錄 R 版本，外部分析套件為空。若課堂要求使用 renv，在本機 R 安裝 `renv` 後執行 `renv::restore()`，並保存本機的 `sessionInfo()` 及更新後鎖定檔。請不要把 WebR 平台的驗收當作另一位同學已在桌面 R 驗收。

## 小型例子與預期答案

`data/processed/rental_example_1000.csv` 是來源順序中前 1,000 筆合法紀錄，僅供讀檔與計算練習，不能用來代表整月。

獨立計算例子：A 站 12 時兩筆、A 站 13 時一筆、B 站 12 時一筆，總數應為 4，A 站 12 時應為 2；即使兩筆公開資料欄位相同，也不可直接當作重複交易刪除。測試程式包含此已知答案。

R／Python 檢定核對採 p 值絕對容差 1e-10、t 值 1e-9、區間端點 1e-5。區塊重抽樣 seed=1150601、block=7、repetitions=5000；不同 R 版本可能產生不同亂數序列，不以逐筆 bootstrap 值完全一致作跨平台驗收。

## 方法與限制

日別分析以日期為單位，Welch 只作探索，另提供 7 天區塊重抽樣與 HAC 趨勢模型。站點檢定以同月站點指標為單位，沒有把六百萬筆交易當成獨立樣本。容量標準化熱度並不等於缺車機率。資料只含成功租借，不涵蓋未滿足需求。原始整點時間不能用於分鐘級排程或精確騎乘時長重建。供需未配對及來源站名中的問號保留於品質紀錄。

## AI、版本與交件

主要決策與真實錯誤見 `docs/AI_WORKFLOW.md`、`docs/actual_debug_record.md`。技能規格位於 `docs/skills/youbike-data-quality-check/SKILL.md`，僅作課程文件，沒有安裝或改動個人技能。兩次技能執行結果見 `docs/skill_runs/`。

GitHub repo：https://github.com/albertyang0621/YouBike_Project
本機重跑：macOS arm64、Python 3.12.16、R 4.6.1；pyproj 無法安裝，未重跑地理轉換步驟（使用附帶的 data/processed）。紀錄見 docs/my_run/。；學生填好真實作者資訊並持續管理版本，最後建立 `final-v1.0` 標籤，記錄 commit SHA，交同版 ZIP。勿把 `.venv`、`node_modules`、私人紀錄或金鑰上傳。大型原始 ZIP 可依 README 和 manifest 重取，或改由合法資料位置提供。

每位組員須完成實際產出、審查另一項成果、錄製講解、撰寫本人反思與填寫公開確認。非主要作者重跑、使用者試用、會議、同意和互評目前都未發生，不應把表格範本當作已完成證據。

## 來源與權利

全部資料來源、下載日、雜湊及授權見 `data/source_manifest.json`。主要提供者為臺北市政府交通局、資訊局、民政局與行政院人事行政總處。公開資料採政府資料開放授權條款第 1 版；Plotly.js 採 MIT 授權，完整授權文字見 `GXX/assets/plotly_LICENSE.txt`。本專案無 API 費用或付費素材依賴。
