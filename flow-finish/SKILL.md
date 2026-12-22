---
name: flow-finish
description: 使用者手動完成 OpenSpec change、歸檔，並在最後決定本地合併、建立 PR 或保留分支時使用。觸發語句包含「完成這個 change」、「收尾」、「finish」、「準備合併」、「歸檔」或 /flow-finish。
effort: medium
---

# 完成 change
先載入同套件 flow-conventions（含適用的 plugin 前綴，無 Skill 工具讀 ../flow-conventions/SKILL.md），依共用提問、錯誤與提交規則。執行 F preflight finish。

## 1. 續跑
先找 active，沒有則找同名 archive，多個列完整路徑供選，沒有就停。選 archive 時 P 指向其 .flow.yaml，直接第 5 步，不重複 archive。所有工作區及分支資料跟著 P。缺 base_branch 時略過相應檢查和 PR 校正，合併前推測來源並請確認。

## 2. 驗收
`F check P` 依 verify_selected 比對 verified，缺選單回退標準三項，兼容 junit、kdoc。列 missing，缺項問繼續／停止補驗（預設），僅明確繼續才放行。手動 finish 不以進度做判斷或比較 verified_at，不因 hash 提醒或阻擋。

## 3. 工作區
`git status --porcelain -uall` 除 P 外含 staged、unstaged、untracked，依 apply checkpoint 辨識歸屬。不明逐檔問納入／排除保留（預設），有排除列出並停，不 stash 或丟棄。全納入列檔問提交後繼續（預設）／停止自己處理。確認才依共用規則提交驗收修正，不 push。

## 4. 同步與歸檔
先取得 `openspec status --change <name> --json`，並讀 tasks 檔案。從 status 的
`artifactPaths.specs.existingOutputPaths` 取得本 change 的 delta spec，依 capability 映射出
主 spec 路徑 `openspec/specs/<capability>/spec.md`，記為 `SYNCED_SPECS`；任何路徑無法安全
映射時停止，不猜測。

- 任一 artifact 未完成、或 tasks 有 `- [ ]` → 依提問協定單選顯示未完成項目（tasks 逐條列出）：
  1. 剩餘 tasks 已完成（例如已實機測試），幫我勾選並 commit 後繼續收尾（預設）
  2. 仍然同步並歸檔
  3. 停止收尾
  只有明確選 1 或 2 才繼續。
  - 選項 1 只在**未完成項目全是 tasks** 時列出；有 artifact 未完成時不提供（artifact
    缺漏無法靠勾選補上），此時只列「仍然同步並歸檔」與「停止收尾（預設）」。
  - 選 1 → 只把上方列出的 `- [ ]` 改成 `- [x]`，不改動其他內容；精確 `git add`
    該 tasks 檔案，依 flow-conventions 的「commit 規則」 commit（意圖：標記 `<name>`
    剩餘 tasks 已完成）。本步不 push，push 在第 5 步。commit 失敗就停止。
    完成後重新讀 tasks 確認已無 `- [ ]`，再往下執行 archive。
- 全部完成 → 不提問。

沒有停止時，先讀取一次專案的歸檔設定：

```bash
openspec instructions archive --change "<name>" --json
```
- 指令失敗或輸出不是 JSON（例如舊版 CLI）→ 告知已略過歸檔設定，照常歸檔。
- `context`、`operationGuidance` → 套用適用的項目；與使用者的選擇或本流程的路徑、指令、提問、push 授權衝突時，以後者為準並說明。
- `lifecycleError` → 顯示 `issues` 與 `fix` 後停止，不歸檔。
- `lifecycle` → 依其 `handling` 處理：`before` 在歸檔前、`completed` 在下方寫入 P 之後，各一次；動作要求暫停就停。

再執行：

```bash
openspec archive <name> --yes --json
```
從 JSON 取得 archive.path，立即將 P 改指 archive 內 .flow.yaml，寫入 finish.archive_path 及 finish.synced_specs（本次實際同步的主 spec 路徑清單）。失敗即停，不進入提交或整合。

## 5. 續跑、提交與推送
讀 P 的 branch、base_branch，執行 `F archive P` 取得核對過的 archive_path、active_path 和 synced_specs，若舊 archive 缺精確路徑，列出位置並停，不猜。核對目標分支已提交歸檔且工作區乾淨才判斷整合續跑：
- source 已是本地 base 祖先，確認合併後測試已通過或可沿用（無證據切回乾淨的 base 依 6.1 重驗，不再 merge），只重試 `git push origin <base_branch>`，成功進第 8 步，不重複合併。
- 依遠端判斷，能用主機 CLI 時查以 branch 為來源的開啟 PR／MR，多個請選；無開啟才查已合併，忽略關閉未合併。找到保存編號和網址進第 7 步。其他主機以 fetch 加祖先判斷，遠端已合併走第 7 步同步 base。

其餘必須在 P.branch，否則停並提示正確工作區。只允許核實的 finish.archive_path、finish.synced_specs 和仍在 index 的原 active 路徑。狀態有集合外檔案即停。精確 `git add -A -- <paths>`，依共用規則核對逐檔再提交歸檔與 spec，無差異回報仍檢查 push。detached HEAD 或無 origin 停止。已有 upstream 用 git push，否則 `git push -u origin <branch>`。保留輸出供 PR 用。任何失敗保留現場，下次續跑。

## 6. 整合
push 成功每次單選，固定順序 1 本地合併回 base、2 建 PR、3 保留分支（預設，回報位置後結束）。不保存選擇。不列丟棄，僅明確要求才走 6.3。

### 6.1 本地合併
worktree 先回主 repo（`git -C "$(git rev-parse --git-common-dir)/.." rev-parse --show-toplevel`）。確認乾淨，checkout base，有 upstream 先 `git pull --ff-only`。更新後才 `git merge-base --is-ancestor <base_branch> <branch>`（0 是、1 否、其他錯誤停）。`git merge <branch>` 衝突列檔停，保留衝突不 abort 或選邊。
執行 `F tree <branch>`，只有上述為祖先且 same_tree=true 才回報沿用驗收。否則執行 flow.verify_commands.test 的平台指令；未快取先依 ../flow-verify/references/verify-tools.md 內省，問執行實際指令／跳過，選執行後快取。失敗保留本地合併與工作區，禁止推送和清理。通過或明確同意跳過後 `git push origin <base_branch>`，成功才進第 8 步。

#### 6.2 建立 PR

分支已在第 5 步推送。依 「遠端主機判斷」一節：

- **可使用主機 CLI** → 以 CLI 建立 PR／MR，目標為 `<base_branch>`。標題與內文一律用
  繁體中文（zh-TW），沿用 repo PR 樣板的結構。保存 `PR_NUMBER` 與 `PR_URL`。
- **其他主機** → 不呼叫任何 CLI。顯示第 5 步 push 輸出中的建立 PR 網址；沒有網址
  （例如本次沒有新提交需要推送）時，請使用者到遠端網頁建立。

接著進入第 7 步。

#### 6.3 丟棄（僅在使用者明確要求時）

列出將被刪除的本地分支、`git log <base_branch>..<branch> --oneline` 的提交與 worktree
路徑，並說明遠端分支不會被刪除。要求使用者輸入 `discard` 確認；收到確認後依第 8 步的
方式移除 worktree，再以 `git branch -D <branch>` 刪除分支。

### 7. PR 後處理

從續跑進入時，使用第 5 步保存的 `PR_NUMBER`。

- **可使用主機 CLI** 且 `P` 有 `base_branch` → 確認 PR 的目標分支，不同就以 CLI
  校正（例如 `gh pr edit <PR_NUMBER> --base <base_branch>`）。其他主機略過校正。

依提問協定單選：

> PR 已合併了嗎？要切回 <base_branch> 並 pull 嗎？
> 1. 已合併，切回並 pull
> 2. 尚未合併，留在目前分支（預設）

- 選尚未合併 → 保留 branch/worktree，進入第 9 步。
- 選已合併 → 先驗證：可使用主機 CLI 時確認 PR 狀態為已合併（例如
  `gh pr view <PR_NUMBER> --json state` 為 `MERGED`）；其他主機以 「遠端主機判斷」一節的
  `git fetch` ＋ `merge-base --is-ancestor` 驗證。驗證不通過時警告，再讓使用者確認是否
  繼續；預設停止。
- 驗證後更新 base branch：branch workspace 在目前目錄 `git checkout <base_branch>` 後
  `git pull`；worktree workspace 則在主 repo 目錄 `git pull`，並提示使用者回到主 repo。
  再進入第 8 步。

### 8. 清理已整合的工作區
只在本地合併已推送或 PR 已驗證合併並更新 base 後，固定順序問 1 刪除、2 保留（預設）。保留時回報位置。刪除時：
- `workspace: branch` → `git branch -d <branch>`。
- `workspace: worktree` → 先以 `git worktree list --porcelain` 尋找
  `branch refs/heads/<branch>` 對應的唯一 `WORKTREE_PATH`；找不到或有多個時停止，不猜測。
  離開該 worktree 後，在主 repo 依序執行
  `git worktree remove <WORKTREE_PATH>`、`git worktree prune`、`git branch -d <branch>`。

flow-apply 建立的 worktree 一律由本步清理。若 Git 拒絕移除（有未提交或 untracked
檔案），列出 `git -C <WORKTREE_PATH> status --porcelain -uall`，保留現場並停止；不得
自行 `--force`。

### 9. 收尾回報

回報 archive 路徑、commit/push 結果、整合方式、合併後是否重跑測試（或沿用驗收結果）、
PR URL（如有），以及 branch/worktree 是否已清理或保留。

## 遠端主機判斷

flow 不假設遠端是 GitHub。需要和遠端主機互動時，先以
`git remote get-url origin` 判斷主機：

| 主機 | 條件 | PR 相關操作 |
|---|---|---|
| GitHub | URL 含 `github.com` 且 `gh` 可用 | 可用 `gh pr list/create/view/edit` |
| GitLab | URL 含 `gitlab` 且 `glab` 可用 | 可用 `glab mr list/create/view` |
| 其他（Bitbucket、自架等），或上述 CLI 不可用 | — | **不呼叫任何主機 CLI**。建立 PR ＝ push 分支後顯示 `git push` 輸出中的建立 PR 網址；沒有網址時請使用者到遠端網頁建立 |

判斷分支是否已合併時，不依賴主機 CLI：先 `git fetch <remote> <base_branch>`，
再以 `git merge-base --is-ancestor <branch> <remote>/<base_branch>` 判斷。
