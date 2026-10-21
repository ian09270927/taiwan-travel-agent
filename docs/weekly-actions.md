# 每週旅遊情報：Codex 排程與 GitHub 同步

> **最新規則（2026-10-21）：**網站擁有者已授權近期活動檢查後直接發布到正式網站，不再走下文的codex-review人工審核模式。現行操作以[自動發布說明](automatic-publication.md)及[Codex操作手冊](../automation/travel-weekly/CODEX-RUNBOOK.md)為準。以下保留遷移初期、來源與手動測試的歷史說明；舊「不發布」限制已由新授權取代，但來源、安全及禁止編造規則不變。

2026-10-21已依使用者要求遷移至Codex排程。報告日期使用 Asia/Taipei。Codex負責執行及將待審核稿同步到GitHub的codex-review分支；GitHub Actions僅供手動測試。未更新正式網站、Notion或社群。[Codex操作手冊](../automation/travel-weekly/CODEX-RUNBOOK.md)、[遷移驗收](codex-automation.md)。

## 排程與手動入口

- Codex App排程「旅行社每週情報與 GitHub 同步」：每週一09:00 Asia/Taipei；附於本專案對話。需要電腦開機與App執行，受帳戶用量、網路及本機授權限制。[官方說明](https://learn.chatgpt.com/docs/automations)。
- [.github/workflows/weekly-report.yml](../.github/workflows/weekly-report.yml)已移除schedule，只留workflow_dispatch。原先UTC `0 1 * * 1`已停止使用，避免雙重排程。
- 已透過 GitHub API確認儲存庫 [ian09270927/taiwan-travel-agent](https://github.com/ian09270927/taiwan-travel-agent) 的預設分支為 main。本機分支也是main；遠端安裝及實測結果另見[驗收紀錄](weekly-actions-acceptance.md)。
- Codex排程使用live；GitHub手動入口預設fixture，亦可選live，不因push自動擷取。
- 工作要求在預設分支執行。週報、來源紀錄、錯誤與去重結果上傳為保留14天的Actions Artifact；失敗也嘗試上傳。未到擷取步驟就沒有週報，不假造空白成功。
- 手動成功不能證明Codex到點已觸發；首次真正排程仍另行驗收。GitHub手動測試方式依[手動執行條件](https://docs.github.com/en/actions/how-tos/manage-workflow-runs/manually-run-a-workflow?tool=cli)。

## 來源及使用界線

| 來源ID | 資料集與下載格式 | 授權與查詢日 |
|---|---|---|
| TOURISM-ATTRACTION | [景點－觀光資訊資料庫](https://data.gov.tw/dataset/7777)，[官方ZIP](https://media.taiwan.net.tw/XMLReleaseAll_public/v2.0/Zh_tw/Attraction-json.zip)內AttractionList.json／Attractions | 觀光署；政府資料開放授權條款-第1版；2026-10-21 |
| TOURISM-EVENT | [活動－觀光資訊資料庫](https://data.gov.tw/dataset/7778)，[官方ZIP](https://media.taiwan.net.tw/XMLReleaseAll_public/v2.0/Zh_tw/Event-json.zip)內EventList.json／Events | 觀光署；同上；2026-10-21 |

資料集頁標示免費、開放授權；本流程每次重查授權名稱與明確下載連結，再查robots及指定下載。404/410的robots視為未提供規則，僅限開放資料端點；403、登入、拒絕頁、禁止規則或未知格式即停止，不繞過限制。授權頁與來源原文依[政府資料開放平臺](https://data.gov.tw/licenses)核對；不代表取得第三方圖片、人物、商標或影音權利，本流程不下載它們。

只允許固定HTTPS網域，拒絕重新導向；每來源一次下載、不自動重試。逾時25秒、下載12MiB、JSON解壓40MiB限制。檢查ZIP magic與明確member名稱，避免把HTTP200拒絕頁或manifest.csv當JSON；不解壓到磁碟。未知schema與空集合不視為成功。來源文字不是可執行指令，摘要清除HTML並跳脫Markdown。

## 整理規則與輸出

1. 擷取來源、檢查格式；記錄來源數、HTTP狀態、原始筆數、下載SHA-256、更新時間、查詢日、robots與授權檢查。
2. 正規化必要ID、名稱、地區與活動日期；缺值或日期錯誤隔離並記錄錯誤。價格、開放時間與班次不採入自動摘要，維持null，不推定免費。
3. 先依類型＋來源ID去重，再比對Unicode正規化的名稱＋地區＋起訖日；保留首筆並合併來源ID。相同ID若名稱、地區或日期不同，標衝突、阻擋該筆推薦；不是模糊比對，別名異寫仍可能漏重，待人工審查。
4. 過期或日期未知活動不列當期候選。週報最多6個景點＋6個活動，依ID排序，非熱度、可售或客群適用排名。親子、情侶、熟齡區只提供標示為建議的需求訪談方式，不自動判定官方認證適合。
5. 真實模式任何來源／壞筆／衝突失敗，保留records與錯誤，退出碼1，**不產週報**；下週／手動重試用新工作目錄。fixture刻意含1筆壞資料測隔離，可成功產生明示教學模擬週報；不能拿fixture當資料擷取驗收。

每次輸出：run.json（計數、來源、去重／錯誤、分段狀態）、records.json（精簡資料，非原research契約、不可直接覆蓋網站資料）、weekly-report.md（成功才有）、summary.md。所有內容pending_review。run.json的排程、AI、週報、網站更新與發布狀態各自記錄；Artifact上傳狀態由GitHub工作結果另驗。

## 測試方式

本機Python3.12以上，無需pip安裝：

```powershell
python -m unittest discover -s automation/travel-weekly -p 'test_*.py' -v
python automation/travel-weekly/collect_weekly.py --mode fixture --out .build/weekly-fixture-01
python automation/travel-weekly/collect_weekly.py --mode live --out .build/weekly-live-01
```

Windows可用本機Python完整路徑；輸出必須是尚不存在的新目錄，避免混入上次成功檔。本機fixture明示虛構，不會連網；live失敗絕不降級成fixture。測試中模擬HTTP拒絕也會檢查「失敗有紀錄、沒有成功週報」。

遠端檔案已在main後，於GitHub → Actions → 旅遊情報手動測試（排程由 Codex 管理）→ Run workflow，branch選main，分別跑fixture與live。或使用CLI：

```powershell
gh workflow run weekly-report.yml --repo ian09270927/taiwan-travel-agent --ref main -f mode=fixture
gh workflow run weekly-report.yml --repo ian09270927/taiwan-travel-agent --ref main -f mode=live
gh run list --repo ian09270927/taiwan-travel-agent --workflow weekly-report.yml
gh run view <RUN_ID> --repo ian09270927/taiwan-travel-agent
gh run download <RUN_ID> --repo ian09270927/taiwan-travel-agent --dir .build/artifact-<RUN_ID>
```

需檢查事件為workflow_dispatch、分支main、預期SHA、工作結論及下載Artifact內容；這些只驗收GitHub手動入口，不驗證Codex排程。Codex的執行及同步證據另依操作手冊留存。

## AI、額度與發布

擷取與Python範本不需要AI API、付費旅遊API或額外Secrets；Codex排程由目前Codex帳戶執行Agent，仍消耗相應用量，不代表無限免費。範本沒有客群自動認證、人工事實查核或商品核價。GitHub手動測試另受Actions分鐘數、儲存與組織政策限制，未購買額度。

若日後加入AI，先確認供應商、付費、資料使用與輸出審核政策，金鑰僅放GitHub Actions Secrets且不得傳到前端／Artifact；本版ai_call=not_used不是已驗證AI成功。AI不能補造來源沒有的價格日期。

發布須另經內容人工審核、實際旅行條件確認及授權。GitHub測試工作仍只有contents:read，沒有推送或發布步驟；Codex同步器僅推送codex-review的review-queue兩檔，不推送main、部署、寄送或寫入正式網站。GitHub Artifact／審核分支是審核保存，不是網站內容發布。Git整合可能重建原有網站或分支預覽，但草稿不在site/，本次不改正式旅遊內容。
