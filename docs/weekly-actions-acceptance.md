# 每週Actions示範驗收

> 歷史紀錄：以下為遷移前GitHub週期排程及手動測試。2026-10-21已改由Codex主控，GitHub週期觸發移除；現行狀態以[Codex遷移驗收](codex-automation.md)為準。下文「下次GitHub排程」不再適用，保留原實測證據供追溯。

日期：2026-10-21（Asia/Taipei）。以下是本次專案證據，不沿用其他專案的Actions執行結果。

| 項目 | 已觀察狀態 |
|---|---|
| 排程設定 | 已建立UTC `0 1 * * 1`，對應每週一台北09:00 |
| 預設分支 | GitHub API確認main，weekly-report.yml已在main，workflow state=active |
| 排程觸發 | 未觀察真正schedule事件，不能稱排程實測成功 |
| 本機fixture | 成功：6筆原始、去除2筆重複、隔離1筆壞資料、3筆唯一；整份明示教學模擬 |
| 本機live擷取 | 成功：2/2來源，景點6185筆、活動1161筆，共7346筆；去重284筆，唯一7062筆，無效0筆、錯誤0 |
| 活動過期／日期不明排除 | 本次931筆不列目前候選；剩6131筆候選，不代表可售 |
| 單元測試 | 17項通過，包含拒絕頁、ZIP第一檔非JSON、來源白名單、禁止robots、衝突、過期與不發布 |
| GitHub workflow_dispatch | fixture與live均success；已下載兩份Artifact並核對內容，詳見下表 |
| AI呼叫 | not_used：本版未實作、未呼叫，不需AI金鑰 |
| 待審核週報 | 本機fixture及live草稿成功；均pending_review，仍需人工審核 |
| 網站更新／正式發布 | not_attempted；無網站內容變更或未審核內容上線 |

初次本機證據：content-runs/2026-10-21-actions-fixture-01/、content-runs/2026-10-21-actions-live-01/。這些沿用Git排除規則，僅本機存在。後續程式若修訂，以最新本機／遠端執行紀錄為準。

最終本機live重跑：content-runs/2026-10-21-actions-live-02/，同樣2/2來源成功、7346筆原始、7062筆唯一、284筆重複、0錯誤；草稿選6個景點＋6個活動。YAML結構與cron、只讀權限、無push觸發均檢查通過。儲存庫安全掃描最初命中單元測試的假帳密網址，確認為測試假值後改為明示組合測試，未忽略掃描規則。

## 遠端實際執行與Artifact核對

工作程式提交：`5dc2a216340a719a83d6228437be57cbcd6a66c7`，已推送main並從GitHub讀回比對。兩次事件均為workflow_dispatch，ref=refs/heads/main，非schedule。

| 模式 | GitHub紀錄 | 真實結果 |
|---|---|---|
| fixture | [39519688493](https://github.com/ian09270927/taiwan-travel-agent/actions/runs/39519688493) | success；6原始、3唯一、2重複、1筆刻意無效資料，週報3筆，全部is_mock=true、無官方查詢日 |
| live | [39519692639](https://github.com/ian09270927/taiwan-travel-agent/actions/runs/39519692639) | success；2來源HTTP200並成功解析，7346原始、7062唯一、284重複、0無效／衝突／錯誤；排除931筆過期／日期不明活動，草稿6景點＋6活動 |

已下載並檢查run.json、records.json、weekly-report.md、summary.md：事件／SHA／main一致，計數守恆，筆數一致，來源下載SHA-256存在，未知營運欄位保持null，模擬與真實分離，草稿pending_review，AI／網站／發布均未執行。詳細雜湊記錄位於本機content-runs/2026-10-21-actions-remote-acceptance.json；兩份下載資料夾為actions-remote-fixture-01與actions-remote-live-01。

後續只補本驗收紀錄及修正產稿用語：官方整包ZIP可能含機關聯絡欄位，因此改寫為「輸出不保留原始電話欄位」，不再使用容易誤解的「未下載電話」。此修正不改擷取、去重、權限或排程邏輯；上述遠端結果對應提交5dc2a21，不能宣稱已重跑後續提交。

排程真正觸發仍待首次schedule事件；下個預定時間2026-10-26（一）09:00 Asia/Taipei，不能保證準時。工作啟用、手動成功及排程事件成功是三項不同證據。未設定其他提醒或付費服務。

本機官方擷取曾實際確認：活動ZIP第一個檔案是manifest.csv，已改為指定EventList.json讀取，不把CSV當JSON；robots回傳404，不繞過任何拒絕頁。來源資訊保留於每次run.json。
