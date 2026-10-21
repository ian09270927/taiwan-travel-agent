# Codex 排程遷移與驗收

> 本頁記錄初次遷移的待審核模式。其後網站擁有者已明確改為檢查後直接發布，現行規則及最新驗收見[近期活動自動發布](automatic-publication.md)。Codex排程時間維持每週一09:00，GitHub不另排週期工作。

2026-10-21，Asia/Taipei。使用者指定「在Codex完成排程自動化，GitHub跟隨Codex更新」。

## 現行架構

- Codex App原生排程：**旅行社每週情報與 GitHub 同步**，ID=`github`，kind=heartbeat，status=ACTIVE，附於本對話。每週一09:00，台北時間；本機Get-TimeZone確認Taipei Standard Time、UTC+08:00。已使用App工具建立並讀回排程卡，未直接改寫自動化設定檔。
- GitHub main的weekly-report.yml移除schedule，只保留workflow_dispatch供人工測試；Codex是唯一週期主控。
- Codex執行既有live擷取器，保留每期來源、去重、過期處理與錯誤；產出pending_review。GitHub僅接收codex-review分支的review-queue/YYYY-MM-DD/weekly-report.md及run-summary.json，不接受自動合併main或網站內容更新。
- sync_review.py先檢查成功live結果、明確待審核標示、來源／秘密及既有遠端，使用獨立Git index提交本期兩檔，避免夾帶使用者暫存修改。不切換目前分支、不強推、不開PR。完整records和本機設定不提交。

## 每週操作與限制

詳見[操作手冊](../automation/travel-weekly/CODEX-RUNBOOK.md)。電腦需開機、Codex App執行，專案、Python、網路與GitHub授權需仍可用；無人值守受預設sandbox／審批與用量限制。失敗回報，不繞過授權、不冒充成功。[OpenAI官方說明](https://learn.chatgpt.com/docs/automations)（查詢2026-10-21）。

新增排程不代表已到點執行。手動試跑使用codex_manual標記，不能標成codex_scheduled；下次預定2026-10-26（一）09:00 Asia/Taipei，真正觸發仍待當日驗證。

正式研究、週報、簡報、影片與網站原檔不由排程覆寫；待使用者審核後另行授權套用。此次只遷移研究週報排程，不擅自擴為每週生圖、影片或付費工具呼叫。

## 本次驗收狀態

| 項目 | 本次實際結果 |
|---|---|
| Codex原生排程 | App工具建立並view讀回，ID=github、ACTIVE、本對話、每週一09:00；本機時區台北 |
| GitHub週期觸發 | 提交37ff705已推送main；從GitHub讀回YAML確認只有workflow_dispatch，沒有schedule |
| 本機測試 | 21項通過：原擷取17項＋同步輸入拒絕／白名單4項；YAML與秘密規則掃描通過 |
| Codex立即手動試跑 | scheduler=codex、trigger=codex_manual；2/2來源成功、7346原始、284重複、7062唯一、無效0、錯誤0，12筆待審核摘錄 |
| GitHub跟隨同步 | 推送成功；僅新增review-queue/2026-10-21/weekly-report.md與run-summary.json；遠端commit=c4babb576b94686c60c98c14b56c67140411bb89 |
| 原有工作保存 | 同步前後main分支、Git index SHA-256及git status一致；原Skill、README等未提交內容未納入 |
| 重複同步 | 同一輸入第二次回傳no_changes，沒有新增commit |
| Codex真正到點觸發 | not_observed，須待下週一實際回合；不能用手動試跑充當通過 |
| 額外AI API | not_used；Codex Agent執行仍受原帳戶用量限制 |
| 正式網站／Notion／社群發布 | not_attempted；未修改site/或套用正式內容 |

本機證據在content-runs/2026-10-21-codex-manual-01/：run.json、weekly-report.md、git-before.json、migration-checks.json、github-sync.json（最後一次為no_changes）。此資料夾不進Git。遠端草稿可在[GitHub審核資料夾](https://github.com/ian09270927/taiwan-travel-agent/tree/codex-review/review-queue/2026-10-21)查看；私人儲存庫需登入且有權限。

本次遷移與手動驗收均成功；先前GitHub兩次成功run僅為歷史證據，沒有拿來充當Codex排程觸發驗收。沒有新建GitHub PR，也未新增其他週期排程。
