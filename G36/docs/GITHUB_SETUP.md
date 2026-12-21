# 將已完成草稿放入你們的 GitHub

這份專案尚未上傳到 GitHub，沒有虛構 repo 網址、學生 commit 或 final release。

先由組員確認公開範圍與授權，在 GitHub 建立空白 repository，然後在解壓縮後的專案根目錄執行：

```bash
git init -b main
git add .
git commit -m "Add reviewed YouBike analysis draft"
git remote add origin 你們建立的repository網址
git push -u origin main
```

請先設定本人 Git 署名，並由實際作者提交自己的修改。原始租借 ZIP 約 111 MB，已列入忽略規則；不要直接推上 GitHub。來源清單、固定雜湊、下載程式與可公開示例保留在專案中。若 GitHub 顯示大檔限制，檢查是否誤把原始 ZIP 或影片加入版本，不要把移除檔案當成刪除了歷史內的副本。

每人至少一項實際產出，並以 issue、review 或討論紀錄交叉審查另一項成果。不要用增加無意義 commit 數取代實質工作。

正式完成、核對數字和獨立重跑後再建立 `final-v1.0` 標籤／release，保存 `git rev-parse HEAD` 的 commit SHA，重新產生同版 ZIP 與清單。更新首頁、報告及簡報的 repo 連結，重測影片觀看權限。
