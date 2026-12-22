---
name: flow-discuss
description: Use when 使用者要求開始或繼續 OpenSpec 的需求討論、規劃新功能、bug 修復或重構，例如「開始需求討論」、「討論一個需求」、「我有個想法」或使用 /flow-discuss。
---

# 需求討論與規劃
先載入同套件 flow-conventions（含適用的 plugin 前綴，無 Skill 工具讀 ../flow-conventions/SKILL.md），依共用提問、錯誤與提交規則。執行 F preflight discuss。
只做規劃，所有 artifacts 用繁體中文，不寫產品程式、不呼叫 superpowers:brainstorming。自由對話了解問題、目標、範圍、限制與成功條件。既有 change 先用 `openspec status --change "<name>" --json` 取得 changeRoot、artifactPaths、actionContext，不假設 repo-local。

## 路由

| 訊號 | 建議路線 | 使用 skill |
|---|---|---|
| 需求模糊、方案未定、可行性未知、多個取捨未收斂 | 探索 | `openspec-explore` |
| 跨模組耦合、責任邊界不清、概念混亂、難測試、改一處壞多處 | 架構評估 | `improve-codebase-architecture` |
| 目標、範圍與成功條件已足夠明確，準備建立規劃 | 建立 change | `openspec-propose` |
| 既有 active change 的決策、設計或 scope 需要調整 | 探索後更新 | `openspec-explore` → `openspec-update-change` |

說明觀察與建議理由，單選採用建議（預設）／改為探索／直接建立／先說明其他方向，可省略不適用者。取得確認才委派。
- 探索可讀程式與文件、比較取捨、釐清風險，收斂後詢問是否提案。
- 架構評估限分析職責、依賴、邊界，提出 2–3 個方向、取捨與遷移建議。繁中結論只留對話，不寫文件、不提交，確認方向再問是否提案。
- 新建須明確同意。type 限 feature／bug-fix／refactor，能推斷就說明理由並允許覆寫，否則三選一；其他分類先確認歸類。提案帶入全部已確認需求、限制、驗收條件與評估，確認 artifacts 在 changeRoot，寫入 P.type。
- 既有規劃先探索。每輪確認決策差異後委派 openspec-update-change，讀全部既有 artifacts 雙向核對，只更新規劃，逐份展示修改與理由獲准才寫。根本意圖改變建議另開 change。

## 每輪審閱
回報已確認決策、更新摘要、本輪差異和待決風險，依序單選：
1. 文件定稿，commit + push。
2. 繼續釐清／補需求（預設）。自由討論 openspec-explore。
3. 壓力測試。已有方案才限定主題呼叫 grill-me 一輪，整理採用與否、理由、決策、風險和待更新文件。
4. 重新評估範圍或架構。目標改變、跨模組或方案不可行時說明訊號，問探索／架構評估／新 change／保留原案另記待辦。只建議 /flow-note，不自動記錄。

非定稿時按上述更新規則回填已確認結論再回選單。只有選 1 才展示最終問題、目標、設計、產物、風險與排除範圍，核對 changeRoot，依共用規則只提交該 change 的文件與 P。成功直接 push 不再問；已有 upstream 用 `git push`，否則 `git push -u origin <branch>`。缺 origin 或 detached HEAD 停止。回報結果並提示 `/flow-apply <name>`。
