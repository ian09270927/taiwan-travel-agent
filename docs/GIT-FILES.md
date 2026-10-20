# 首次Commit檔案清單

整理日期：2026-10-21。目標為本機獨立儲存庫main分支；沒有origin、沒有選定遠端或推送。GitHub CLI登入有效，但特定遠端寫入權限尚未驗證。

## 納入本機Commit（51個檔案）

網站、研究、課程與規格文件、HTML簡報、影片文字及必要GPT素材。圖片副本保留既有路徑，Git相同內容物件會去重；未進行無關素材重構。

```text
.gitattributes
.gitignore
AGENTS.md
README.md
docs/CCI.md
docs/GIT-FILES.md
docs/GIT-PUBLISH.md
docs/PRD.md
docs/SIPOC.md
docs/acceptance.md
docs/data-contract.md
docs/handoff.md
docs/security-review.md
docs/website-acceptance.md
docs/weekly-report.md
docs/work-plan.md
index.html
outputs/README.md
research/sources.md
research/travel-data.json
scripts/audit-repository.py
site/README.md
site/app.js
site/assets/family.png
site/assets/lake.png
site/assets/slow.png
site/data/mock-plans.json
site/data/research.json
site/data/snapshot.js
site/index.html
site/styles.css
site/sync-data.py
slides.html
slides/assets/gpt-visual-v1/prompts.md
slides/assets/gpt-visual-v1/slide-1.png
slides/assets/gpt-visual-v1/slide-2.png
slides/assets/gpt-visual-v1/slide-3.png
slides/assets/gpt-visual-v1/slide-4.png
slides/assets/gpt-visual-v1/slide-5.png
slides/assets/gpt-visual-v1/slide-6.png
slides/assets/gpt-visual-v1/slide-7.png
slides/assets/gpt-visual-v1/slide-8.png
slides/outline.md
video/DELIVERY.md
video/assets/style-couple.png
video/assets/style-cover.png
video/assets/style-journal.png
video/captions-draft.srt
video/prompts.md
video/storyboard.md
video/voiceover.txt
```

## 排除並保留本機

| 檔案／規則 | 原因 |
|---|---|
| `.env`、`.env.*`、`*.env`與同類環境檔 | 不需要環境金鑰，避免帶入秘密 |
| `*.pem`、`*.key`、`*.pfx`、`*.p12`、密碼庫及憑證／秘密目錄 | 私鑰與登入憑證 |
| Token／credentials／cookies／storage-state等帳戶檔、雲端CLI狀態 | 不提交帳戶、工作階段或登入資訊 |
| 客戶／名單／聯絡人目錄與命名、CSV／Excel／VCF／資料庫、諮詢需求TXT | 避免真實客戶資料與下載需求混入 |
| `docs/NOTION-HANDOFF.md` | 私人Notion頁面與附件交接紀錄 |
| `.build/`、`.cache/`、依賴、虛擬環境、IDE狀態、暫存及日誌 | 可重建、可能含本機路徑與環境狀態 |
| `content-runs/`全部歷史快照、音訊、影片分段、測試下載及截圖 | 大量重複產物與本機證據，不當公開原始碼 |
| `outputs/`內PPTX／MP4等生成成品（README除外） | 不在首次Git保存大型輸出；另行確認分享 |
| `output/`、`security-local/` | 測試與私人稽核／備份清單 |

目前實際排除項可用`git status --ignored --short`查看；每個檔案的相對路徑與雜湊保留於本機security-local/file-inventory.json，分類名單在security-local/scan.json，兩者不提交。上表也包含尚不存在但預先防護的規則；不表示本機曾存在密碼、金鑰或客戶檔。

README已明示輸出媒體、Notion私人交接與content-runs不包含於新複製的儲存庫。排除不刪除檔案，也不改寫原研究、週報、網站或媒體內容。

## 遠端確認

推送前須確認GitHub真正URL、公開／私人、是否有既有歷史、寫入權限及本清單。沒有確認不執行remote add、push或建立雲端儲存庫。操作步驟見 [GIT-PUBLISH.md](GIT-PUBLISH.md)。
