---
name: flow-note
description: 開發備忘錄。當用戶說「記一下」、「這個之後再做」、「先記到備忘錄」、「等 XX 做完再改這裡」、「看一下備忘錄」、「備忘錄有哪些」或使用 /flow-note 時觸發。把開發途中發現的缺陷或被其他功能卡住的待辦記錄到 openspec/backlog.md，供之後建立新 change 時翻閱；也支援查看清單與更新條目狀態。
effort: low
---

# 開發備忘錄
先載入同套件 flow-conventions（含適用的 plugin 前綴，無 Skill 工具讀 ../flow-conventions/SKILL.md），依共用提問、錯誤與提交規則。執行 F preflight note。
只處理 openspec/backlog.md。不中斷原任務，不延伸討論、修復、建 change 或 commit。discuss、finish 不自動讀取。

## 記錄檔

- 位置固定為目標專案的 `openspec/backlog.md`。
- 檔案不存在時自動建立，表頭如下：

```markdown
# 開發備忘錄（Backlog）

開發途中發現、留待之後建立新 change 處理的項目，由 /flow-note 維護。
```

## 記錄
萃取簡短動詞標題與關鍵情境，類型不明問 feature／bug-fix／refactor。來源自動用 `git branch --show-current` 比對 active .flow.yaml 的 branch，匹配填「<change-name>（實作中發現）」，否則填分支，失敗填無。僅明示依賴才填前置。依範例以當日日期附加在末尾，只答已記錄到 openspec/backlog.md。
```markdown

## 補上 Ktlint 自動修復功能
- 類型: bug-fix
- 記錄日期: 2026-07-17
- 來源: cloud-record-page（實作中發現）
- 前置依賴: 無
- 狀態: 待處理

Ktlint 在 XXX 情境下會誤報，需要補上自動修復邏輯。
```

### 2. 查看（無內容，或說「看一下備忘錄」）

- 讀 `openspec/backlog.md`，以精簡列表列出**待處理**項目
  （標題、類型、記錄日期、前置依賴）；用戶指明要看全部時才連同
  已轉 change／已完成一起列。
- 檔案不存在或沒有待處理項目 → 告知備忘錄是空的。
- 只列出，不主動建議建立 change——要不要處理由用戶決定。

### 3. 更新狀態（用戶說某條做完了／已經開 change 了）

- 依用戶描述比對條目標題，把該條「狀態」改為 `已完成` 或 `已轉 change`；
  已轉 change 時若知道 change 名稱，順手在狀態後標注
  （例：`已轉 change（fix-ktlint-autofix）`）。
- 比對不到或有多條相似 → 列出候選讓用戶挑，不猜。
