# 驗收工具設定

## 逐平台缺口與設定
flow.verify_tools 下 unit_test、doc_comment、code_review 各為工具物件清單。name、kind（skill 或 command）必填，platforms 省略或 null 涵蓋所有偵測平台，空陣列為錯誤；hosts 省略不限。default 預設 false，internal_parallelism 表示內部派工。範例見 flow-help。F tools 處理舊平台字串映射與 kdoc，優先 doc_comment；只在設定更新時轉清單及移除對應舊鍵。

逐 (step, platform) 檢查缺口，含工具實際不可用。只對缺口掃描環境可用 skill／command，依提問協定讓用戶選，寫回該項清單（含 kind、platforms、hosts），保留其他工具。找不到時問：
- 現建正式 skill（有建立工具才列，標出實際名稱）。委派建立後快取。
- 先寫內嵌說明到 flow.verify_notes.<step>.<platform>，按用戶文字執行，不快取為正式工具，下次仍掃描。

## 內省查詢
不寫死建置指令，遵守專案 AGENTS.md／CLAUDE.md；測試與文件委派對應工具，lint 和合併後測試使用 flow.verify_commands 下 lint.<platform>、test.<platform>。只快取單一可重跑指令，禁串清理或無關動作。非 task 或用戶要求不安裝、啟動 App。
- lint 有快取先執行；否則查建置設定與可用 tasks，找到後執行並快取，未設定則略過並列入摘要。合併後測試首次依 flow-finish 詢問。
- 快取指令失效重新內省更新後只重試一次，仍失敗報錯停止。真實測試失敗不得當作未設定或環境限制。

## 環境能力限制
確定工具鏈缺失（例如無 Xcode）時不反覆查詢，明示平台、原因、需在哪裡補跑，其他平台照常。部分平台受限時可在其餘通過後記整項 verified，摘要必列警告。全部無法執行時不可宣稱通過。
