# Vercel部署紀錄

日期：2026-10-21（Asia/Taipei）。使用者已明確授權部署至Vercel；未購買網域、未添加API Key、資料庫、付款或名單收件。

- 正式網址：[https://taiwan-travel-agent.vercel.app/](https://taiwan-travel-agent.vercel.app/)
- 團隊：ian0927's projects（ian0927s-projects）
- Vercel專案：taiwan-travel-agent
- GitHub：ian09270927/taiwan-travel-agent，保持私人
- 正式分支：main
- 根目錄：site/
- Framework：Other（API framework=null）
- Build Command／Install Command：留空，不需套件
- Output Directory：預設，不指定額外建置目錄
- 環境變數：未新增

第一次正式部署來源為`f2eba26c09e98aa1c0aac14c4e5df6ca40aaf609`；Vercel部署`dpl_HTaDDGrfFHaLdcAXXMaYiKnbvQwG`回報READY，target=production，無aliasError。網站從site/index.html進入，資料及圖片均在site/內，不依賴本機輸出媒體、歷次快照或專案根目錄文件。

未登入HTTP連線檢查首頁、app.js、data/mock-plans.json與assets/lake.png均回傳200，沒有轉向Vercel登入頁。部署URL可能受平台保護，對外請使用上方正式網址，而非帶驗證參數的暫時連結。

線上功能實測與截圖保留本機security-local/，不提交瀏覽器狀態或秘密。手機／平板實機、Safari／Firefox、完整輔助工具及正式業務收件仍未驗證；模擬價格、示範品牌及原查詢日期保持明示。研究快照仍為2026-10-20，部署不等於重新查證資料。

後續維護沿用GitHub main流程：修改→資料同步（需要時）→規則及介面測試→安全掃描→Commit／Push→檢查Vercel部署READY與實際來源SHA，再檢查正式站。若自動部署未觸發或失敗，先查Vercel Git連線／部署紀錄，不假稱已更新；可在授權範圍內明確指定來源SHA重新部署。網站上線不等於正式商品核價、庫存或接通諮詢收件。
