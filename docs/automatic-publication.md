# 近期活動正式自動發布

授權日期：2026-10-21。網站擁有者指定本網站作為個人了解近期活動的入口，授權將「待審核、不發布」改為「資料檢查後直接發布」。不再要求每週逐次確認。

## 現行流程

Codex每週一09:00 Asia/Taipei → 官方公開資料擷取 → 來源與授權／格式／去重／日期檢查 → 近期活動資料產出 → GitHub main → 既有Vercel Git整合 → 正式網站HTTP驗收。GitHub不另排週期工作。

首頁新增「近期活動」：名稱／地區／公告起訖日／資料查詢日／官方資料集連結，提供關鍵字、地區篩選與分批載入；每天由瀏覽器排除已結束活動。資料基準日顯示於頁面，超過7天提示重新確認。活動資訊與舊研究快照、模擬行程價格分開顯示。

來源：觀光署[活動－觀光資訊資料庫](https://data.gov.tw/dataset/7778)，政府資料開放授權條款第1版。下載網址、schema及授權紀錄見automation/travel-weekly/sources.json。官方資料自動整理不是逐筆人工查核；公告期間不保證每天演出、票務或交通，頁面保留限制。

## 自動發布條件

- 當日live擷取、兩個設定來源全部成功、無錯誤或衝突，禁止模擬資料。
- 活動名稱、地區、日期及來源鏈完整，官方狀態為EventScheduled／EventRescheduled；只列未結束、未來60天內開始者，最多60筆。
- 日期不明、已過期、取消、太遠期或不一致活動排除；無可用活動／來源失敗保留正式前版並回報，不以假資料補滿。
- 自動提交範圍限定site/data/latest-events.json與latest-events.js，使用獨立暫存index，不夾帶使用者修改，不強推。價格、電話、班次、圖片與營運保證不發布。
- 檢查後可直接推送main，不使用舊codex-review人工審核關卡。不自動發社群、寄信、收名單、報價或訂位。

## 執行與驗收

[操作手冊](../automation/travel-weekly/CODEX-RUNBOOK.md)定義每週命令。準備本機資料不帶--push；正式更新加--push。發布器先寫git_updated_deployment_unverified，直到Vercel READY及正式網址資料核對後，才在本期publication.json記published_verified。失敗或未驗證狀態分開列出。

## 2026-10-21實際發布結果

- Codex原生排程ID仍為github，已更新名稱為「台灣近期活動｜每週自動更新網站」，ACTIVE，每週一09:00 Asia/Taipei；提示詞已明確允許檢查後推送main並驗證正式部署，不等待人工審核。未新增第二個排程。
- 29項Python測試通過：模擬、來源失敗、舊資料、取消、過期、遠期、來源鏈、輸出白名單及腳本跳脫。秘密規則掃描通過；非絕對無敏感資訊保證。
- Codex實際手動執行新發布流程：2/2來源成功，7346原始、7062唯一、284重複、錯誤0；產出60筆近期活動。原週報草稿仍保留，但沒有阻擋活動發布。
- 本機Edge在1440／768／360px的搜尋、地區篩選、空結果、載入更多與無水平溢出皆通過；日期移至活動結束後的過期排除通過，沒有頁面JavaScript錯誤。已檢視桌機與手機截圖。未實測Safari、Firefox與實體手機。
- 首次版面／資料提交81c84da；自動發布器實際只推送兩個活動資料檔，提交`76a4990bccd5e67f3b620582f59f70fcd64099a1`。本機快轉更新後，原README及Skill未提交修改保留。
- Vercel部署`dpl_54686YDGVhb4YKDQQkHVhiuvxqpn`為production／READY，Git SHA與76a4990一致，正式別名taiwan-travel-agent.vercel.app指向該部署。
- 正式網址HTTP200；讀回/data/latest-events.json確認60筆、data_as_of=2026-10-21、generated_at=2026-10-21T08:42:01.635046+08:00，來源SHA-256與本次輸出一致。正式頁面搜尋、地區、載入更多、360px無溢出均通過；本期publication.json已標published_verified。

正式入口：[近期活動](https://taiwan-travel-agent.vercel.app/#activities)。證據留於本機content-runs/2026-10-21-auto-publish-01/（本機QA）與auto-publish-02/（實際自動發布器與正式驗收），Git排除；本文件後續補記不代表重新擷取。沒有社群、Notion、訂位或名單服務。

**仍待驗證：**下一個真正Codex排程回合（預定2026-10-26 09:00），本次為codex_manual，不能把它當成到點觸發成功。本機排程需要電腦開機、App保持執行、網路與授權可用；未購買額外API服務。
