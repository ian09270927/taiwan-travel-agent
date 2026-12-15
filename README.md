# AI 台灣旅遊情報員 × 智慧行程推薦網站

台灣旅行社獲客流程的教學專案：以有來源的旅遊情報吸引關注，再依旅伴、預算、天數與風格，產生可解釋的示範提案及諮詢草稿。網站品牌「島嶼慢提案」為虛構示範，沒有正式商品、訂位或收件服務。

## 快速開啟

線上網站：[https://taiwan-travel-agent.vercel.app/](https://taiwan-travel-agent.vercel.app/)。已部署至Vercel正式環境，網站可公開瀏覽。GitHub 公開版收錄程式與專案文件。設定與驗證見 [部署紀錄](docs/DEPLOYMENT.md)。

用瀏覽器直接開啟 [index.html](index.html)，或 [site/index.html](site/index.html)。不需安裝、帳號、API Key或資料庫。

1. 選親子／情侶／熟齡，填入**新台幣／每人／整趟**預算上限、天數及1～3項風格。
2. 按「看看適合的提案」，閱讀推薦理由、費用假設、行程及來源；最多比較3案。
3. 按「整理我的諮詢需求」，一鍵複製或下載TXT；瀏覽器拒絕剪貼簿權限時改手動複製。

例如親子、預算3000、1天、自然觀景可測試示範匹配；超過資料檢核期限後可能顯示空結果，這是預期行為，不能只改查詢日期繞過。操作與資料同步見 [網站說明](site/README.md)。

## 功能與技術

- 原生HTML、CSS、JavaScript，手機／平板／電腦響應式版型。
- 本地規則篩選，依風格命中比例、示範估算及ID排序，最多5案；無外部AI API或Supabase。
- 空結果說明原因，不自動放寬預算；未知價格不當0元或免費。
- 日期、資料時效、個別活動場次及來源衝突檢查；TW-006保留情報但不推薦。
- 偏好只在頁面記憶體中，重新整理清除；無Cookie、追蹤碼、雲端儲存或自動寄送。

## 資料基準與界線

[真實研究](research/travel-data.json)沿用2026-10-20查詢快照，共9筆（6景點、3活動），8筆核心事實已驗證、1筆待確認；票價、開放時間及交通仍未知。官方網址與限制見 [來源索引](research/sources.md)。週報期間為2026-10-19～10-25，後續編輯及網站實作未重新連網。

[11個模擬方案](site/data/mock-plans.json)獨立存放，逐案`is_mock=true`。價格、活動強度、行程配置與服務占位均為虛構教學設定，**非正式商品／報價**。熟齡適合度是企劃判斷，非無障礙保證；未核價、未確認供應、未完成訂位或名單收件。

景點超過7天、活動超過1天須重新查核，是本案編輯政策，非官方有效期限。更新資料後在專案根目錄執行：

```powershell
python site/sync-data.py
```

此工具同步研究副本、離線快照及根入口，不生成價格或修改來源查詢日期。檔案模式使用離線快照，HTTP模式讀JSON並在失敗時提示重試。

## 專案入口

| 位置 | 用途 |
|---|---|
| [AGENTS.md](AGENTS.md) | 六角色、交接、來源及安全規範 |
| [CCI](docs/CCI.md)／[SIPOC](docs/SIPOC.md)／[PRD](docs/PRD.md) | 課程定義、流程及實作規格 |
| [週報](docs/weekly-report.md)／[資料契約](docs/data-contract.md) | 旅遊情報、教學與資料欄位 |
| [slides.html](slides.html)／[簡報大綱](slides/outline.md) | 8張HTML簡報，左右鍵、F全螢幕、N筆記 |
| [分鏡](video/storyboard.md)／[提示詞](video/prompts.md) | 原始真人風設計，未生成連續真人動態 |
| [影片交付說明](video/DELIVERY.md) | 本機30秒動態插畫有聲版與限制 |
| [網站驗收](docs/website-acceptance.md) | 23項規則／Edge檢查及未驗證項目 |
| [Git檔案清單](docs/GIT-FILES.md)／[安全檢查](docs/security-review.md) | 提交範圍、排除與檢查界線 |

`site/`包含完整靜態網站、資料及必要圖片；`slides/assets/`與`video/assets/`為GPT示意圖，非景點實拍。正式商用前仍須確認素材使用範圍。

## 本機成品與版本管理

網站、研究、文件、HTML簡報、腳本與必要圖片納入Git。`outputs/`的PPTX／MP4與`content-runs/`歷次快照、截圖、測試下載及環境紀錄保留本機，不提交；只保留 [outputs/README.md](outputs/README.md)。因此新複製的儲存庫不含這些成品或詳細本機證據，舊文件提及的相關路徑可能不存在；不可據此宣稱已重新生成或驗證。

未來分享成品前另行檢查素材、輸出中繼資料與分享清單。本次未啟用自動排程、Notion同步或部署。

## 安全與Git操作

`.gitignore`排除環境檔、憑證、Token／帳戶設定、客戶名單／試算表、依賴、快取、私人Notion交接及本機稽核紀錄。不把密碼、API Key或真實個資寫進前端、文件或Git；排除規則不會清除已追蹤內容。

```powershell
git status --short --branch
python scripts/audit-repository.py
git diff --cached --stat
git log -1 --oneline
```

掃描只回報規則、相對位置及摘要，不輸出匹配值；詳細清單留在已排除的`security-local/`。未做圖片OCR或影音轉錄，不將規則掃描當作絕對無敏感資訊的保證。

已依使用者確認，於2026-10-21推送至私人儲存庫 [ian09270927/taiwan-travel-agent](https://github.com/ian09270927/taiwan-travel-agent)，分支`main`追蹤`origin/main`；首次Commit為`33b52dd`，推送後已比對遠端與本機雜湊。後續狀態可用`git status`與`git log`查核。手動流程見 [推送說明](docs/GIT-PUBLISH.md)。Vercel以此儲存庫的site/目錄部署網站，未部署整個專案根目錄。

## 已驗證與未驗證

已完成本機規則／瀏覽器測試、複製／下載、錯誤替代流程及360／768／1440px排版；套用後以瀏覽當日台北日期再檢查根入口與手機畫面。

尚未驗證手機／平板實機、Safari／Firefox、完整螢幕閱讀器及實際瀏覽器200%縮放；未完成正式核價、當日官方異動查核、供應或收件。首次 GitHub 推送與 Vercel 正式環境部署已完成。
