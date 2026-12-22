---
name: flow-verify
description: 驗收已完成實作的 OpenSpec change。驗收、開始驗收、verify 或 /flow-verify 時使用。依固定順序執行單元測試、文件註解與 code-review，支援中斷續跑與修正後重驗。
---

# 驗收
先載入同套件 flow-conventions（含適用的 plugin 前綴，無 Skill 工具讀 ../flow-conventions/SKILL.md），依共用提問、錯誤與提交規則。執行 F preflight verify。
選 change 後讀 P。主 session 獨佔狀態寫入，將下列 start／done／invalidate／record 回傳的欄位合併到 P，其他欄位與註解保留。每次 verified 改變須同時寫 verify_progress，不手算、不累積舊結果。

## 1. 選擇與接續
- `F resume P`。只有 resume=true（非空真子集且 HEAD 與含未追蹤檔、排除 P 的快照一致）才列已完成與剩餘，詢問只接續剩餘（預設）或重選。接續保留 P、只解析 missing，跳過開場勾選。部分完成但失效時說明重開原因。
- `F detect <base_branch>` 取得檔案與平台提示。依專案確認歸屬，含 commonMain、純資源與其他語言；舊資料缺 base 時依實際變更確認範圍，不猜。單平台不觸發別的平台。
- `F tools <host> <平台...> [--config <實際路徑>] [--steps <剩餘代號...>]`。核對當前可用工具、kind、預勾及逐平台缺口；缺工具、需設定、環境限制或 lint 時按需讀同目錄 [verify-tools](references/verify-tools.md) 對應章節。
- 新輪一次多選列單元測試 unit-test、文件註解 doc-comment、code-review（三項預設勾選），各附工具預勾與候選。允許如「3 只跑 team-code-review」，本次覆寫不改設定。依選擇立即合併 `F start P <勾選代號...>`，再開始執行。

## 2. 只依序執行本輪勾選且尚未完成的項目
每項獨立 general-purpose subagent，明確傳 effort；無此能力由主 session 同序執行。不得同時派寫檔工具。傳 change、工作區絕對路徑、base_branch 為 fixed point、檔案清單、spec artifacts、工具與該項完整規則。禁止自行提問、setup 或寫 P。回報 done／needs_decision／failed／skipped_env、修改檔案、實際指令與結果（通過失敗數或原錯誤）、待決問題選項、review findings。
1. 單元測試 medium。依平台逐一委派，傳修改類別並註明由 flow-verify 委派。依工具範圍可補測試及必要修正，要求執行、驗證與列未覆蓋。專案預設免測層如 UI 先回 needs_decision。任一平台失敗未修到通過不能完成。
2. 文件註解 medium。依平台逐一委派，只在新增或修改的正式碼依工具判斷補繁體中文文件型註解，單元及 UI 測試跳過且不列摘要。
3. code-review。主 session 先依 verify-tools 內省查詢執行 lint/format。一般 review 唯讀 high，可依可用名額平行或分批。internal_parallelism=true 的工具獨立批次由主 session 直接執行，保留原樣輸出；其餘合併去重保留全部來源。告知 code-review 已提供 fixed point 與 spec，缺 docs/agents/issue-tracker.md 時略過 issue 查詢，不要求 setup。每批 review 前後執行 `F review`，fingerprint 變動立即停下回報，不還原。審查者只報 findings。

needs_decision 由主 session 詢問後帶答案重派剩餘部分；failed 立即停，不記完成。skipped_env 依參考文件警告。done 缺實際證據重新派工。整項完成（review 須先完成下節）且檔案變更已落地，才合併 `F done P <代號>`，回報一行進度並自動接續。

## 3. Findings 與重驗
展示工具結果，逐條查證，含不成立者連續編號列嚴重度、檔案行號、來源、建議與理由。嚴重度一律轉成【高】【中】【低】，不沿用工具原文（如 important、pre_existing、nit、critical）：高為 crash、資料錯誤、安全或違反 spec；中為邊界情況、既有缺陷或可維護性風險；低為命名、風格與 nit。依嚴重度排序，多來源命中不提升等級。格式如 `1.【高】DownloadRepo.kt:88 未處理的 !! ← team-code-review, codex:rescue`，下一行接建議與理由。無 finding 直接完成。其餘逐條讓用戶決定，0 全部照建議或自然語言覆寫，決定前不改任何 code 或 artifacts。

| 建議 | 適用情況 | 處理方式 |
|---|---|---|
| 改 code | bug 或品質問題，行為不變（spec 已正確，或屬於 spec 不描述的實作細節，例如命名、`!!`） | 只改 code |
| 改 spec+code | 行為要改 | 先委派 `openspec-update-change` 更新 artifacts，再改 code |
| 改 spec | code 是對的，spec 寫錯或漏寫 | 只委派 `openspec-update-change`，不改 code |
| 不處理 | 判定不成立，或刻意保留（例如沿用既有模組慣例） | 不改，理由記入摘要 |

先將需改 spec 者連同決定一次委派 openspec-update-change，以繁中逐份確認。只有 spec 或不處理就完成。要改 code 時，改前先合併 `F invalidate P code-review <本輪已選且受影響的其他代號...>`。修改後依第 2 節順序與 effort 只重跑受影響已選項、lint 及最終 diff 的 review，再列待決。第三輪仍有新需修改項停下請用戶決定。最終通過才標記 review。

## 4. 交接
全部完成合併 `F record` 的 verified_at 供追查。只在回覆列最後實際結果：各平台新增測試數、結果及未覆蓋、註解成員、lint/format、審查工具與 finding 數、逐項決定與理由、重跑項目、未選及環境略過原因與補跑路徑。提示人工驗收通過後手動 `/flow-finish <name>`。此階段不歸檔、不 commit、不整合或清理。
