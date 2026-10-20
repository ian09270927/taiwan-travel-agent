# 資料契約

此文件是欄位規格，不是已查證旅遊資訊。所有 ID 應穩定且唯一。

## 研究資料 research/travel-data.json

根欄位：schema_version、status、mode、data_as_of、items。初始化 mode 與 data_as_of 為 null；開始研究後才填入實際模式與資料基準日。data_as_of 不取代逐筆查詢日期。

每筆 items 必填：

| 欄位 | 型別／規則 |
|---|---|
| id、name、region | 字串；穩定 ID、景點／活動名稱、地區 |
| is_mock | 布林值；真實資料 false，模擬 true |
| facts | 陣列；每項含 field、value、source_ids、checked_at、conditions；日期 YYYY-MM-DD |
| audience_assessment | 陣列；含 audience（親子／情侶／熟齡）、reason、limitations、basis_fact_fields；明示為企劃判斷 |
| event_start、event_end | YYYY-MM-DD 或 null；null 需列待確認，不推論每天開放 |
| price、opening_hours、transport | 已確認值或 null；已確認值須在 facts 有對應證據與條件 |
| pending_confirmation | 字串陣列；未知及衝突，不可省略不利限制 |

來源索引 research/sources.md 每個來源保留 source_id、機關、標題、原始 URL、實際查詢日期、發布／更新日期（未知則待確認）、支持的資料 ID 與欄位、原文定位或簡短摘錄、限制。URL 存在不代表查證完成。

模擬資料不得虛構官方來源；source_ids 可空，但必須 is_mock=true、標模擬，並與真實研究分開存檔。source-only 沿用原查詢日期，不以今天冒充重查。

## 模擬方案 site/data/mock-plans.json

根欄位：schema_version、status、notice、plans。每個方案包含 id、title、is_mock=true、audience、days、budget_per_person_twd、price_basis、styles、activity_level、research_ids、itinerary、pending_confirmation。

budget_per_person_twd 為數字或 null；price_basis 說明「每人整趟模擬估算」及包含／不包含項目。itinerary 每日列 day_index、地點、移動與休息假設；有活動時另附 event_requirements（research_id、day_index），依實際活動日檢查有效期。未核實交通時間、供應與價格不得寫成承諾。

## 下游引用

### 網站方案V1.1實作擴充

依PRD，site/data/mock-plans.json目前為schema_version=1.1，新增price_unit（固定TWD/person/trip）、price_includes、price_excludes、pricing_assumptions、reviewed_on及event_requirements。price_basis仍保留字串，budget_per_person_twd仍為每人整趟數字或null；這些均屬模擬方案，不把價格或reviewed_on寫回官方研究事實。每日日程另列research_ids及description；活動要求若有則列research_id、day_index、confirmed_occurrence_dates、source_ids、checked_at，不能自行編場次。

site/data/research.json是原始研究副本；snapshot.js只供file模式離線使用。更新資料後執行site/sync-data.py，同步副本、快照及根入口；不改來源查詢日期。網站依逐欄證據日期與本機台北日期檢查時效，未知價格不判預算內。

週報段落、簡報頁、影片段與網站方案均記錄 research_id、source_id、checked_at；交接表列位置對照。推薦原因屬推論時明示，不能只在總表放來源後讓正文無法對應。

## 狀態

未執行 → 草稿 → 待驗收 → 通過／退回。上游變更後，受影響下游改為待更新。真實發布、寄送及收件結果另存證據，不能沿用「通過」表示已上線。
