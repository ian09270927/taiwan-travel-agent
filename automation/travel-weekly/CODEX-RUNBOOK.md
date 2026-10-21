# Codex 每週旅遊情報操作手冊

2026-10-21起：排程主控為Codex App，本對話排程「旅行社每週情報與 GitHub 同步」，每週一09:00 Asia/Taipei。GitHub沒有週期觸發，只保留workflow_dispatch測試及Codex同步後的待審核資料。

## 每次執行

1. 在專案根目錄讀AGENTS.md、此檔與Git狀態。保留所有未提交修改與目前分支，不將其他人的修改一併提交。不要把「排程已建立」當成本次工作成功。
2. 確認台北日期、網路與Python。此機器已驗證Python為 `C:/Users/ian09/AppData/Local/Programs/Python/Python312/python.exe`；缺失時找可用Python3.12，不自行安裝付費工具或填補假資料。
3. 取全新隔離輸出 `content-runs/YYYY-MM-DD-codex-01/`，已存在則增加序號。只有真正由排程觸發的回合才設定TRAVEL_TRIGGER=codex_scheduled；手動試跑用codex_manual。

```powershell
$env:PYTHONUTF8='1'
$env:TRAVEL_SCHEDULER='codex'
$env:TRAVEL_TRIGGER='codex_scheduled'
& 'C:/Users/ian09/AppData/Local/Programs/Python/Python312/python.exe' automation/travel-weekly/collect_weekly.py --mode live --out content-runs/YYYY-MM-DD-codex-01
```

4. 檢查退出碼與run.json。確認來源查詢日是真實執行日、來源成功數／原始筆數／重複／無效／衝突／排除／錯誤均記錄；價格、開放及班次未知值仍null。任何擷取失敗，不降級fixture、不產假成功週報，留存錯誤並停止GitHub資料同步。
5. 核對週報與來源，客群與行銷內容為建議；無確實證據不得改稱已查證或可售。先保留pending_review。不要改正式research、docs/weekly-report.md、site/或其他正式成品。
6. 同步GitHub（使用者已授權每週跟隨Codex更新）：

```powershell
& 'C:/Users/ian09/AppData/Local/Programs/Python/Python312/python.exe' automation/travel-weekly/sync_review.py --run-dir content-runs/YYYY-MM-DD-codex-01
```

同步器限定現有儲存庫與codex-review分支，僅加入review-queue/當日/weekly-report.md與run-summary.json，不上傳完整records、秘密、本機紀錄或其他修改。使用獨立暫存Git index，不切換目前分支、不碰使用者暫存區、不強推、不開PR。保留遠端分支原有歷史，競爭／權限失敗停止，不自動合併。先掃描明顯秘密與個資，但不是完整語意／授權驗收；Agent仍需檢查本次兩檔。

7. 檢查github-sync.json與遠端commit。無變更標no_changes，推送失敗標failed並保留本機產物。更新待審核分支不等於合併main或發布網站；Git整合可能重建分支預覽，但草稿不在site/，不可宣稱正式內容已更新。
8. 回報本期來源／去重／錯誤、草稿位置、GitHub審核連結與各階段實際狀態。正式發布固定not_attempted，除非後續使用者另行審核及授權。來源、工具、登入或網路受限就明確回報，不冒充完成。沒有新結果時不重複通知。

## 操作限制與恢復

- 需電腦開機、Codex App執行且專案存在；網路與GitHub登入仍有效。無人值守執行受預設sandbox／授權政策影響，若需互動授權不能完成，回報阻擋項，不繞過規則。
- 不需要AI API金鑰；Codex本身仍受帳戶用量限制。未購買額外額度。
- Codex到點觸發、擷取成功、待審核稿成功、GitHub同步成功、正式發布是不同驗收。手動執行不能驗證下一週的排程觸發。
- 不將codex-review合併到main；需人工審核後另行授權。要改為直接更新正式網站，必須另定審核與發布規則。
