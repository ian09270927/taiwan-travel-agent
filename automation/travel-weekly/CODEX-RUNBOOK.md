# Codex 每週近期活動自動發布

2026-10-21網站擁有者已明確授權：此站用於了解近期活動，通過資料檢查即直接發布，不再等待人工審核。此新指令優先於先前pending_review及codex-review流程。保留原週報草稿作稽核，不將它當發布關卡。

## 執行順序

1. 在本專案根目錄讀AGENTS.md、此檔，確認Git狀態與origin；保留既有未提交修改，不能夾帶進提交。
2. 使用Python3.12；此機器可用 C:/Users/ian09/AppData/Local/Programs/Python/Python312/python.exe。建立新的content-runs/YYYY-MM-DD-codex-NN/，不可覆寫歷史稿。真正排程回合使用codex_scheduled，手動測試用codex_manual。

```powershell
$env:PYTHONUTF8='1'
$env:TRAVEL_SCHEDULER='codex'
$env:TRAVEL_TRIGGER='codex_scheduled'
& 'C:/Users/ian09/AppData/Local/Programs/Python/Python312/python.exe' automation/travel-weekly/collect_weekly.py --mode live --out content-runs/YYYY-MM-DD-codex-NN
```

3. 確認run.json擷取成功、官方來源齊全、錯誤0、無衝突；檢查資料日期、去重與無效計數。不使用fixture替代實際資料、不改寫來源查詢日。失敗時保留紀錄、停止發布，網站保留前版。
4. 執行發布器（使用者已授權，不再詢問人工審核）：

```powershell
& 'C:/Users/ian09/AppData/Local/Programs/Python/Python312/python.exe' automation/travel-weekly/publish_latest.py --run-dir content-runs/YYYY-MM-DD-codex-NN --push
```

它只接受當日live資料，篩選正在進行或未來60天內開始、未取消、日期有效且來源鏈一致的活動；最多60筆，逐筆保留來源與查詢日。不發布價格、營業時間、班次、電話、行銷敘述或模擬商品。若無可用活動，停止並回報，不清空前版。

5. 發布器只推送main上的site/data/latest-events.json與latest-events.js，不改其他檔案、不強推、不切換原分支或更動使用者Git index。無變更不新增commit。Github更新觸發既有Vercel production部署；Git push成功只記git_updated_deployment_unverified，不能稱已上線。
6. 透過Vercel工具確認target=production、state=READY、Git SHA等於本次commit且正式別名taiwan-travel-agent.vercel.app指向該部署。再讀正式/data/latest-events.json，確認data_as_of、generated_at、資料雜湊與筆數符合本期；必要時用瀏覽器驗證/#activities、搜尋與地區篩選。不能確認就回報推送成功、部署未驗證，不冒充發布完成。
7. 更新本期publication.json，分開記錄擷取、Git推送、部署、正式HTTP驗收與真正到點觸發。只有READY且正式網址核對成功才寫published_verified。
8. 有新內容或需處理的失敗時，在本對話提供正式網站連結、活動數、日期、排除與錯誤摘要；無變更保持安靜。不發行銷訊息、不改正式商品、報價或訂位內容。

## 目標與限制

GitHub：ian09270927/taiwan-travel-agent，main。Vercel project=taiwan-travel-agent／prj_dAsIFwI95CnjliICsmPKhYfVWWAO，team=team_ROuPBejutnZRp6TYXPN72th8。正式網址：https://taiwan-travel-agent.vercel.app/#activities。

電腦需開機、Codex App執行，專案與網路／GitHub授權可用；受sandbox及帳戶用量限制。遇權限或網路失敗就回報，不繞過。沒有額外AI API或付費資料服務，不因此取得任何圖片、影音或第三方商標授權。

舊sync_review.py與codex-review保留歷史用途，不是現在的發布路徑。Github維持只有workflow_dispatch，不重建第二套週期排程。回復舊版或改發布範圍另按使用者指令執行。
