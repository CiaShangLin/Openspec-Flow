---
name: flow-init
description: 在專案導入或重新檢查 flow 系列時使用。當用戶說「初始化 flow」、「導入 flow」、「設定 openspec」、「新專案要用 flow」、「檢查 flow 依賴」或使用 /flow-init 時觸發。依序檢查 openspec CLI 與必要 skills、必要時執行 openspec init，草擬 config.yaml 的 context／rules／operations 與 flow.commit，列出現況與建議的差異後才寫入；可重複執行，不覆蓋使用者手改的設定。
effort: high
---

# 導入與重新檢查
先載入同套件 flow-conventions（含適用的 plugin 前綴，無 Skill 工具讀 ../flow-conventions/SKILL.md），依共用提問、錯誤與提交規則。
先確認 Python 3.10+ 與 PyYAML。只補差異，不覆蓋手改設定。

### 1. 依賴檢查（遇到第一個缺少的必要項目就停下）

依序檢查，缺少時顯示安裝方式並停止，使用者處理後重新執行 `/flow-init`：

1. `git rev-parse --show-toplevel` 成功——flow 依賴 git 分支與 commit；不在 git repo
   時停下，不自行 `git init`。
2. `openspec --version` 可執行。缺少時提示
   `npm install -g @fission-ai/openspec@latest`。
3. 其餘必要 skill（openspec-* 與 Matt 的 skills）在第 2 步完成後才檢查，因為
   `openspec init` 會安裝 openspec-* skills。

### 2. OpenSpec 初始化

執行 `openspec list --json` 讀取 `root`：

- `root` 不為 `null` → 已初始化，略過初始化，仍要查必要技能。
- `root` 為 `null`，且錯誤訊息以 `Declared in` 或 `Invalid store declaration in` 開頭
  → 專案透過 store 使用 OpenSpec：顯示 `message` 與 `fix` 後停止，不得執行 init。
- `root` 為 `null` → 依提問協定確認是否初始化，並一併確認要設定的 AI 工具
  （依 repo 內既有的 `.claude/`、`.codex/`、`.cursor/` 等目錄與目前環境推斷預設，
  多選）。確認後執行：

  ```bash
  openspec init --tools <工具清單> --language zh-TW
  ```

  `--language` 只在新建 `config.yaml` 時生效，會在 `context` 開頭寫入語言要求。
  init 失敗時保留現場並停止。
依共用「依賴」檢查當前環境全部必要 skills，缺第一項即提示安裝並停，不依賴固定安裝位置。

## 3. 草擬 config.yaml
context 上限 50KB。觀察專案概覽、技術棧與版本、模組及各自編譯測試指令、架構與測試慣例、環境限制、語言、commit、文件位置。缺少才補，觀察不到自由詢問。缺語言規定時建議 All artifacts must be written in zh-TW.
依實際工具建議 rules：proposal 列非目標與影響模組；design 列遷移策略和依賴理由；specs 用 SHALL/MUST 且至少一個 Scenario；tasks 約兩小時內、邏輯含測試、最後 lint 與編譯。operations 只接受 apply.guidance（先受影響再完整測試，未要求不安裝啟動 App）及 archive.guidance（簡短摘要），值為清單。

### 4. 偵測 commit 格式（`flow.commit`）

已有 `flow.commit` 就沿用，只在偵測結果明顯不同時列為差異。缺少時依序偵測：

1. 專案說明指定的 commit 方式：CLAUDE.md／AGENTS.md，或 `config.yaml` 的
   `context` 中提到的 commit skill 或規範 → 取為 `skill` 或 `format`。
2. 目前環境中名稱或描述與 commit 相關的 skill → 列出讓使用者選，選定後寫入 `skill`。
3. 都沒有 → 用 `git rev-parse --path-format=absolute --git-path hooks/commit-msg` 找實際 Hook，讀取它及 husky、commitlint 等設定與
   `git log -20 --format=%s`，歸納出格式規則與一個範例，寫入 `format`。

偵測結果須讓使用者確認；推斷不出格式時，以自由對話請使用者描述。

## 5. 套用
表列現況、建議與來源，無差異簡列。問全部套用（預設）／逐項／都不套用。只動選中區塊，保留其他 key、註解及順序；flow 只動 commit，不預寫工作區、驗收或整合偏好。
- 寫入後以 `openspec list --json` 確認設定仍可被正確解析；失敗時回報錯誤並還原
  本次寫入。

### 6. 選用項目（各詢問一次）

- **commit-msg Hook**：內建範本 `assets/commit-msg` 檢查「`[Type] YYYY/M/D` 標題加 `1.描述` 條列」格式。先讀範本，再對照 `flow.commit`（format 內容，或所選 skill 的格式規則），僅在已確認格式一致時推薦，不一致或無法確認就略過。僅偵測到本機安裝某個 commit skill 不算。此項獨立詢問，「全部套用」不含安裝 Hook。
  在目標專案根目錄執行 `python "<本技能目錄>/scripts/commit_hook.py" status`。以下沿用該命令，替換最後的動作。先告知實際位置與範圍（shared-git 與其他 worktree 共用，worktree 可能納入版本控制）。external、路徑異常或權限不足只回報，不改設定，不阻擋其他初始化。
  - current：已安裝且一致，略過不問。inactive：問是否加執行權限（enable），預設保留。
  - missing：說明將在本機提交時檢查標題、日期與條列格式，單選「安裝（推薦）／查看範例／暫不安裝（預設）」。
  - different：單選「查看差異／備份後更新／保留現有版本（預設）」。更新會取代原有驗證，先提醒可能失去自訂規則。
  - 查看時執行 `diff`，展示範例或差異後回到選單，不執行既有 Hook。明確同意才用 `install`、`update` 或 `enable` 加 `--token <剛確認的 token>`；失敗不自動重試。回報結果及備份路徑。不得自動 stage Hook 或備份。
- 已安裝 Matt 的 `setup-matt-pocock-skills`，且專案沒有 `docs/agents/` →
  詢問是否現在執行（`/code-review` 會讀取它產生的 issue tracker 設定）。預設：不執行。
- 環境中沒有可建立 skill 的工具 → 只告知一行：之後 flow-verify 找不到驗收工具時，
  只能以文字說明應急。不詢問、不阻擋。

### 7. 提交與回報

有寫入檔案時，依提問協定詢問是否提交（預設：暫不提交，讓使用者先檢視 diff）。
同意時依 flow-conventions 的「commit 規則」，只 stage `openspec/` 下本次新增或修改的檔案與 init
產生的工具設定檔。**不得 push。**

最後回報：依賴檢查結果、寫入了哪些區塊、尚待使用者補充的 `context` 問題，以及
下一步提示：「準備規劃需求時，執行 `/flow-discuss`」。
