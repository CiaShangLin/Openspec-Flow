---
name: flow-conventions
description: flow 系列內部共用規範：提問協定、.flow.yaml 狀態格式、config.yaml 的 flow 設定、執行前檢查、commit 規則與錯誤處理。只在 flow-init、flow-discuss、flow-apply、flow-verify、flow-finish、flow-note 指示時載入，不直接回應使用者請求。
user-invocable: false
---

# Flow 共用規範

## 入口
`F` 代表在目標 Git 工作區根目錄執行 `python "<本技能絕對目錄>/scripts/flow.py"`（Python 3.10+、PyYAML，必要時用 python3）。解析技能安裝路徑，勿在 App 專案複製腳本。下文 F 後接子命令，路徑各自加引號。只讀取 JSON，由主流程依確認結果操作。非零退出、缺依賴或 Git／CLI 失敗時保留現場、顯示原錯誤並停止，敏感值遮罩。缺 PyYAML 提示 `python -m pip install PyYAML`。

除 init 和 help，先執行 `F preflight <階段>`（階段不含 flow-），一次取得版本、root、config、changes。同輪未變動時沿用清單；切換工作區或修改後重查。root 或 commit 設定缺失建議 /flow-init，不自動修復。store 錯誤（Declared in／Invalid store declaration in）只顯示 message 與 fix，禁止 init。note、verify 不要求 commit 設定。
選 change：明確指定優先，唯一 active 自選，多個列出請選，沒有時停止（discuss 可新建、finish 可續跑 archive）。以 CLI 實際路徑為準，跨 repo 時先確認操作位置與 Git 歸屬。P 代表選定 change 的 `.flow.yaml` 路徑。專案設定只寫入 `openspec/config.yaml` 的 flow 區塊，不複製到 change。

## 提問協定
決策才列完整選項，標明單／多選、預設與可自然語言覆寫；需求釐清自由對話。單選且未超出當前工具上限用結構化工具，其餘用編號。多選接受逗號、全形逗號、頓號或空白。0／預設／default／d 只套標記預設。破壞性操作預設停止或保留；非法編號或意圖衝突指出原因重問一次，仍不明就停。

## commit 規則
只提交已確認屬於本批的變更。先列出實際檔案（含刪除及改名前後兩端），核對差異與已暫存內容；夾帶其他修改就停，不擅自還原。精確 `git add -- <檔案...>`，禁用 git add .。每次提交前執行 `F staged -- <本批逐檔相對路徑...>`，與 index 不完全相同就停，不能拿整個 index 反推允許清單。
依 flow.commit.skill 委派，傳已 stage 路徑與意圖，禁止另 stage 或 push。無可用 skill 才依 flow.commit.format，皆無則停並建議 /flow-init。hook 拒絕顯示原輸出，只修訊息重試一次，重驗 index，不繞過 hook。只按各階段授權 push，禁止 force-push。

## 依賴
init 查全部，其餘只在即將使用時查當前可用清單。必要項目缺失就停，提示安裝後重跑 /flow-init。
- openspec CLI：`npm install -g @fission-ai/openspec@latest`。
- openspec-explore、openspec-propose、openspec-apply-change、openspec-update-change、openspec-archive-change：初始化後缺失時用 `openspec config profile` 選 core 再 `openspec update`。
- grill-me、improve-codebase-architecture、diagnosing-bugs、code-review：Claude Code 用 `claude plugin install mattpocock-skills@claude-plugins-official`，其他環境用 `npx skills@latest add mattpocock/skills`。setup-matt-pocock-skills 與建 skill 工具選用。
