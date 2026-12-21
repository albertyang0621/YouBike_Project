# 可重現分析入口（G36/repro/）

本目錄依課程指引 v1.1 第 16 頁提交結構整理，提供評閱者快速檢視第 36 組（`G36`）專案重現方式、公開最小示例資料與版本資訊。

## 1. GitHub 與固定版本資訊
- **組別與公開署名**：`G36`（`吳家旭`、`陽浩鈞`、`李宇澤`、`林晉全`）
- **GitHub Repository**：<https://github.com/albertyang0621/YouBike_Project>
- **固定交件標籤（Release）**：`final-v1.0`（PR #1 合併基準：`db2ec94e`；定稿同步後建立 `final-v1.0` 並填入最終 SHA）
- **完整技術說明與評分證據對照**：請見專案根目錄 [../../README.md](../../README.md)

## 2. 本機實測重跑環境
- **作業系統**：macOS 14.7.6（arm64）
- **Python**：3.12.16（套件鎖定見 `../../requirements.txt`，平台紀錄見 `../../docs/python_environment.txt`）
- **R**：4.6.1（正式鎖定檔見 `../../renv.lock` 與 `../../renv/activate.R`，完整環境見 `../../results/sessionInfo.txt`）

## 3. 公開最小示例資料
- 檔案：`rental_example_1000.csv`（來源順序前 1,000 筆合法租借紀錄，僅供讀檔與程式練習，不代表整月推論）。
- 快速驗證指令（於專案根目錄執行，約 1 秒內完成）：
  ```bash
  .venv/bin/python -m unittest discover -s tests -v
  .venv/bin/python src/check_quality.py data/raw/bike_availability.csv --output docs/skill_runs/normal_result.json
  ```

## 4. 完整重跑順序（於專案根目錄執行）
```bash
.venv/bin/python src/00_download.py
.venv/bin/python src/01_prepare.py
.venv/bin/python src/03_geography.py
Rscript --vanilla analysis/02_statistics.R
.venv/bin/python src/04_build_dashboard.py
.venv/bin/python src/05_build_report.py
.venv/bin/python -m unittest discover -s tests -v
```
- 原始 111 MB 租借壓縮檔（`data/raw/rentals_202606.zip`）因超過 GitHub 單檔限制不推入 Git，執行 `src/00_download.py` 可依 `data/source_manifest.json` 記錄之官方網址與 SHA-256 自動驗證下載。
