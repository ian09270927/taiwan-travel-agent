# 首次Commit與遠端推送流程

2026-10-21已取得使用者對私人目標及51檔清單的確認，建立並推送至 [ian09270927/taiwan-travel-agent](https://github.com/ian09270927/taiwan-travel-agent)。已驗證私人可見度、寫入權限、首次推送前無既有歷史，並在推送後比對遠端main與本機Commit。未部署網站。以下保留未來操作指引；帳戶登入與特定儲存庫寫入權限是兩回事。

## 推送前必須確認

使用者提供真正的GitHub儲存庫URL並確認公開／私人、是否為空儲存庫，以及 [檔案清單](GIT-FILES.md) 的提交範圍。沒有明確網址時不猜owner/repository，不使用佔位網址執行。先唯讀檢查儲存庫與寫入權限；若已含歷史，不強制覆寫或直接拉取合併。

## 手動操作（先確認目標，再執行）

在本專案根目錄開啟PowerShell，先檢查：

```powershell
git status --short --branch
git log -1 --oneline
git remote -v
gh auth status
```

若登入失效或尚未授權，執行`gh auth login --hostname github.com --web`，在GitHub官方授權頁完成；不要把密碼或Token貼到聊天、README或命令列。CLI不存在時可使用GitHub Desktop登入並開啟此本機儲存庫，或自行安裝CLI；本次不自動安裝或改登入。

完成網址及清單確認後，可使用以下方式（僅適用於尚無origin，且已確認可推送的目標）：

```powershell
$repositoryUrl = Read-Host '輸入已確認的GitHub儲存庫URL'
# 人工核對owner/repository、可見度、現有分支與寫入權限；URL不得夾帶憑證。
git remote add origin $repositoryUrl
git remote -v
git push -u origin main
```

已有origin時先停下核對，不直接覆寫；目標有不同歷史時，不使用force push。推送成功後，以`git ls-remote --heads origin main`的雜湊對照`git rev-parse HEAD`，一致才記錄成功。失敗時保留本機Commit；設定origin或登入成功不等於已推送。
