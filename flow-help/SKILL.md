---
name: flow-help
description: flow 系列與 openspec 系列 skill 的導覽說明。當用戶說「flow 怎麼用」、「該用哪個 flow」、「flow 系列有哪些」、「openspec 跟 flow 差在哪」、「我現在該做什麼」、「驗收工具怎麼設定」、「怎麼多加一個 code review 工具」或使用 /flow-help 時觸發。簡短說明每個 skill 的用途與使用時機，搭配情境案例協助用戶挑對 skill，並附驗收工具設定（verify_tools）速查。
effort: low
---

# Flow 導覽
依問題只答相關段落，未指明時給全貌與情境。不代執行流程，不確定階段時列情境或查 openspec list。Flow 負責決策、工作區和驗收，OpenSpec 管理文件與 tasks。日常順序為 discuss → apply → verify → finish，透過 change 的 .flow.yaml 跨 session 交接。flow-conventions 是內部共用規範與唯讀檢查工具。

## openspec 系列（引擎層，通常不直接呼叫）

| Skill | 做什麼 | 被誰委派 |
|---|---|---|
| `openspec-explore` | 思考夥伴模式：探索想法、釐清問題，不產 code | flow-discuss（模糊路線） |
| `openspec-propose` | 一次產出 proposal.md／design.md／specs／tasks.md | flow-discuss（明確路線） |
| `openspec-apply-change` | 照 tasks.md 逐項實作並勾選進度 | flow-apply |
| `openspec-update-change` | 確認後同步規劃，不改 code | discuss、apply、verify |
| `openspec-archive-change` | 歸檔相關技能 | finish 直接用 openspec archive 同步與歸檔 |

## 情境對照

| 你的狀況 | 用這個 |
|---|---|
| 「新專案要開始用 flow」／flow 提示要先初始化 | `/flow-init` |
| 「我有個模糊的想法，還不確定要做什麼」 | `/flow-discuss` → 選探索 |
| 「需求很明確，幫我規劃怎麼做」 | `/flow-discuss` → 確認建立 change |
| 「有個 bug 要修」／「這段想重構」 | `/flow-discuss` → 選 bug 修復／重構 |
| 「討論完了，開工吧」 | `/flow-apply <change-name>`（加 `-b` 用 branch、`-w` 用 worktree，免問工作區） |
| 「上次做到一半，繼續實作」 | `/flow-apply <change-name>`（會接續未勾選的 tasks） |
| 「code 寫完了，幫我驗收」 | `/flow-verify <change-name>` |
| 「驗收做到一半中斷了」 | `/flow-verify <change-name>`（程式碼沒變會提議只跑剩下的項目） |
| 「驗收過了，要合併／發 PR」 | `/flow-finish <change-name>` |
| 「現在有哪些 change？做到哪了？」 | `openspec list`；細節看 `openspec/changes/<name>/.flow.yaml` |
| 「實作到一半發現別的缺陷，之後再修」 | `/flow-note` 記下來，繼續原本的 Task |
| 「這裡要等另一個功能做完才能改」 | `/flow-note` 記下來並註明前置依賴 |
| 「討論到一半想寫 code」 | 先完成 flow-discuss 收尾，再 `/flow-apply`——討論階段不寫實作碼 |
| 「實作中發現 bug 或跟原規劃不符，討論調整後改了 code，文件要跟著改嗎」 | `/flow-apply` 會主動詢問是否委派 `Skill(openspec-update-change)` 同步文件 |
| 「只想聊聊想法，不打算開發」 | 直接 `Skill(openspec-explore)` |

## 驗收工具設定（速查）

**大多數時候你不用碰這個檔**——flow-verify 在已有有效快取時直接跑；首次使用
或快取失效時會掃描環境、依提問協定問你選，然後自動寫回 `openspec/config.yaml`。

要手改時的結構：

```yaml
flow:
  verify_tools:
    code_review:
      - name: team-code-review
        kind: skill             # skill | command，決定怎麼呼叫
        platforms: [android]    # 省略 = 適用所有偵測到的平台
        default: true           # 開場提問時是否預先勾選
      - name: /code-review
        kind: command
        hosts: [claude-code]    # 省略 = 任何環境可用
        internal_parallelism: true   # 自己會 spawn 子代理，由主 agent 直接執行
        default: true
      - name: codex:rescue
        kind: skill
        hosts: [claude-code]
        default: false          # 是候選，但不預勾
```

`unit_test`、`doc_comment` 用同一種結構，只是通常每個平台各一筆。

| 問題 | 做法 |
|---|---|
| 想多加一個 review 工具 | `code_review` 底下多一筆，填 `name` 與 `kind` |
| 這次只想跑其中一個 | **不用改檔**——開場提問時直接說「3 只跑 team-code-review」 |
| 某個工具只有我的環境有 | 加 `hosts:`，其他環境會自動跳過並重新掃描補位 |
| 完整欄位定義 | `flow-verify/references/verify-tools.md` 的「逐平台缺口與設定」 |
