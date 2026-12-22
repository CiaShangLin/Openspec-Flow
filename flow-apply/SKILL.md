---
name: flow-apply
description: Use when 使用者要求開始或繼續實作 OpenSpec change，例如「開始實作」、「實作這個 change」、「apply」或使用 /flow-apply。
argument-hint: "[change-name] [-b | -w]"
---

# 建立工作區並實作
先載入同套件 flow-conventions（含適用的 plugin 前綴，無 Skill 工具讀 ../flow-conventions/SKILL.md），依共用提問、錯誤與提交規則。執行 F preflight apply。

## 1. 選擇 change
`/flow-apply [change-name] [-b | -w]`，名稱與旗標順序不限。宣告 Using change: <name>。讀 P.type，缺少先問 feature／bug-fix／refactor，其他分類需確認歸類才回填。先記答案，避免自己的寫入觸發髒工作區檢查。
執行 `F branch <name> <type> [原旗標]` 取得預設分支與 workspace。-b／--branch、-w／--worktree 只免問工作區，宣告採用結果。衝突問一次再重跑，未知旗標列出支援項並停止。

## 2. 工作區
- 已在目標分支直接續跑第 3 步。否則先查現有分支、worktree、git status。分支存在問沿用或換名；已有匹配 worktree 可直接進入。目錄殘留或位置衝突先問，不刪除、不覆蓋。未提交變更先停下問 commit／stash／放棄／保留（預設），不可帶入新分支。
- P 已有 workspace、branch、base_branch 就沿用，旗標不符先問沿用（預設）或中止。確認在來源分支，`git log origin/<base_branch>..<base_branch>` 非空確認為上次 metadata 後重試 push；空則直接建立工作區。不得重複 commit。
- 首次未指定旗標問 branch（預設）／worktree。後者讀 flow.worktree_base，未設定建議 `../<專案目錄名>-worktrees`，確認或自訂後寫回。目標路徑為其下 <name>。
- 首次取得 `git branch --show-current` 為 base_branch，空值停。將 type、workspace、branch、base_branch 寫入 P，依共用規則提交 P 和本次有改的 config，執行 `git push`。失敗保留 commit、顯示錯誤與修復後重跑指示，禁止建立工作區。
- 成功才 `git checkout -b <branch>` 或 `git worktree add <path> -b <branch>`。確認沿用既有分支時 checkout 該分支或 worktree add 不帶 -b。以 `git worktree list` 核對現有路徑與分支，已匹配不重建。
- worktree 必問同 session（預設）或新 session。前者 EnterWorktree(path) 或 cd 後以 pwd 和分支核對，之後所有命令在該目錄。失敗、cwd 鎖定或選新 session 時回報路徑、分支及在該處執行 `/flow-apply <name>`，立即結束，不在來源目錄實作。

## 3. 實作
委派 openspec-apply-change 依 tasks 逐項實作、驗證、勾選。模糊、偏差、未知失敗立即暫停，不跳題或提前勾選。

## 4. 偏差與診斷
設計衝突先說明影響，問探索同步（預設）或暫不。確認後 openspec-explore 讀 artifacts 與 code 自由討論，不寫產品碼。確認方向再問是否委派 openspec-update-change，逐份展示差異與理由、確認後修改。重跑 `openspec status --change "<name>" --json`，重讀 apply instructions、artifacts 和 tasks 再續跑。拒絕同步時僅無礙正確性才能繼續，否則停下讓用戶選同步、另開 change 或 /flow-note 後結束。

明確局部語法、編譯錯誤直接修。flake、效能退化、未知根因、一次合理修正仍失敗或無對應 task 的 bug，說明訊號並問診斷（預設）或暫停，同意才委派 diagnosing-bugs。
委派 `diagnosing-bugs` 時，要求它建立可重現的 feedback loop、確認實際症狀、
提出可證偽假設、驗證根因，並在適用的 seam 補上 regression test；所有指令輸出
與 captured artifacts 都必須先遮蔽敏感資訊。

若無法建立 red-capable feedback loop，或診斷需要使用者提供環境、遮蔽後的 trace／log
或 production instrumentation 授權，明確回報所需項目後暫停本次實作。不得修改產品 code、
勾選 task，或在沒有 feedback loop 的情況下猜測根因。

診斷完成後依根因分流：

- **程式碼仍符合既有規劃** → 修正 code、通過 regression test 與原始 feedback loop，
  再回到 `openspec-apply-change`。
- **規劃錯誤或缺漏** → 依本節開頭的設計衝突流程，探索並更新 artifacts 後續跑。
- **超出目前 change 範圍的架構債或後續工作** → 建議 `/flow-note` 或另開 change；
  不得靜默混入目前 task。

根因確認前不得做投機性的產品 code 修改或勾選 task；可加入有唯一標籤的暫時診斷
instrumentation，但修正後必須清除。必要修正完成且原始 feedback loop 驗證前，不得將
目前 task 標記完成，也不得以偶然一次通過的 flaky 結果宣稱問題已解決。

## 5. 收尾
全部 tasks 或調整完成且檢查通過，固定單選：
1. 調整。接受自然語言，完成後重回選單。
2. 依語意分批 commit。只有選此項才授權提交實作，不另問每批。
3. 等待人工 review 後結束（預設）。回報 change、tasks、checkpoint 提交／推送及工作區位置，提示另行手動 `/flow-verify <name>`。即使用戶口頭說可以驗收也只提示並結束，不自動驗收或引導 archive。

### Checkpoint
檢查 staged、unstaged、untracked，歸屬不明逐檔問納入／排除保持原狀（預設）。按可獨立理解與還原的語意分批，task／模組僅供參考。先展示各批檔案、訊息及理由，依共用 commit 規則逐批提交。失敗報進度與錯誤並停，保留已成功提交，不 amend 或 rebase。後續修改另建 commit。無新變更也回報，有待推送仍詢問，否則回選單。
詢問 push 前先取得目前 branch、remote/upstream 與將推送的 commit 範圍，並把它們
顯示給用戶：

- 已有 upstream → 以 `<upstream>..HEAD` 取得待推送範圍。
- 沒有 upstream → 以 `.flow.yaml` 的 `base_branch` 為基準取得
  `<base_branch>..HEAD`；缺少 `base_branch` 或該 ref 不存在時停止詢問，不猜測範圍。
- 將推送的範圍混有無法確認歸屬的舊 commits → 停止並詢問，不自行 push。
- 已有 upstream → 依提問協定（單選）詢問「push／暫時不 push」（預設：暫時不 push）。
- 沒有 upstream → 顯示 remote 與 branch，依提問協定（單選）詢問是否執行
  `git push -u <remote> <branch>`（預設：暫時不 push）；remote 或目標 branch
  不明時先停下詢問，不得猜測。
- 用戶同意才執行 push。push 失敗時保留本地 commits，附上原始錯誤並停止；
  不得宣稱遠端 checkpoint 已建立。
- 用戶選擇暫時不 push → 保留本地 commits 並回到同一個收尾選單。
- push 成功後說明「checkpoint 只代表保存目前實作，不代表已通過驗收」，再回到
  同一個收尾選單。
