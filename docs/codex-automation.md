# Codex 排程遷移與驗收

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

原生排程已建立並確認ACTIVE；GitHub週期觸發移除、同步器與即時試跑的最後結果將補記於此。先前GitHub兩次成功run僅為原模式歷史證據，不充當本次Codex排程驗收。
