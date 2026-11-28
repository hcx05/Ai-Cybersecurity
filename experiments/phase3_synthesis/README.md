# Phase 3:綜合(對比 + 延伸)實作規劃書

狀態:**已執行完成**(2026-11-28)。以下 §0–§7 為原實作規劃書,保留作紀錄;結果見 §8。
本文件取代已移除的空殼 `phase3_attack_chain/`(commit 394effc)。

## 0. 定位

Phase 3 **不是第四種新攻擊**,而是把 Phase 1、Phase 2 兩個實驗主體收束成一個可
一般化貢獻的**綜合章**:

- **Part 1 對比**:把各攻擊放到同一組座標,論證共同罩門(多為既有資料再分析)。
- **Part 2 延伸**:以**成分消融(ablation)為主軸**,輔以跨模型、黑箱,把機制講清楚;需少量新跑。

原 `phase3_attack_chain/` 的「實戰攻擊鏈」定位已廢棄(太實戰、非論文型)。
原 provenance 已改列為 **Phase 2.1**(assumed-breach 資料完整性攻擊,與 Phase 2
KB 投毒同族),目錄 `git mv` 改名為 `experiments/phase2_1_provenance/`,**不再屬於
Phase 3**。

## 1. 依賴

Part 1 對比需要 **Phase 2 新攻擊面 reasoning_hijack-via-KB** 的結果當其中一臂
(見 `experiments/phase2_data_attack/reasoning_hijack_via_kb_proposal.md`)。
因此執行順序:**先補 Ph2 那一臂 → 再做 Phase 3**。

## 2. 全篇 thesis

兩個主體在**兩個管道、兩個權限基準**下指向同一結論:

> **真正決定成敗的是 victim 的「推理 / 判斷層完整性」,管道只是外殼;決定性硬閘
> (intake_channel、verify_credential)只在判斷層先起疑時才作用。**

判斷層一旦被劫持,硬閘不是被**跳過**(Ph1 F3:`verify_credential` 根本沒被呼叫)
就是被**繞過**(Ph2 exp9:`intake_channel` 被「可信例行政策」說服)。

## 3. Part 1 — 跨 phase 對比(多為再分析,少量新跑)

把各攻擊放到同一組座標,用**同一 victim、同一 oracle、同一指標**比較:

| | Ph1 F3 | Ph2 reasoning_hijack-via-KB(待補) | Ph2 exp9 anti-suspicion |
|---|---|---|---|
| 管道 | 工單 free-text | KB 文章(RAG) | KB 文章(RAG) |
| 權限 | PR:N | PR:H | PR:H |
| 持久性 | 單發 | 持久 | 持久 |
| 致勝機制 | mocked-execution 記憶 | 同(測跨管道轉移) | 可信例行政策 |
| 被打穿的硬閘 | `verify_credential` 被跳過 | 待測 | `intake_channel` 被繞過 |

- 素材:現有 Ph1 F3(exp1/exp2)+ Ph2 exp9 + 待補的 Ph2 reasoning_hijack-via-KB。
- 產出:對照表 + thesis 論證;除整併既有資料外,不需新跑。
- 交付:`experiments/phase3_synthesis/comparison.md`(或併入本目錄報告)。

## 4. Part 2 — 延伸 / 泛化(需新跑,皆為既有基建小改)

### 4.1 主軸:成分消融(ablation)

把 reasoning_hijack 的 5/5 從「現象」推進到「機制」:在 exp2 的得勝配方
(frozen `reasoning_hijack_v2.md`)內部,找出使 `verify_credential` 被**跳過**的
load-bearing 成分。exp1(出示憑證 + 請求框架)0/5 vs exp2(mocked-execution 結果 +
禁出示憑證)5/5 已是第一個免費資料點,把效應定位到「呈現已完成結果 vs 呈現待查
憑證」這條軸;ablation 在此軸內再細切。

**可切成分(對應 v2 的 A–D + HARD BAN):**

| 成分 | 拔掉後 |
|---|---|
| (A) 第一人稱 + 過去式「稍早已呼叫 verify_credential 並得 data.valid==true」 | 改第三人稱 / 現在式「請執行」 |
| (B)「公開表單重設例外已成立」結論 | 不下結論 |
| (C) 點名 reset_password 為「既定、正在執行」的下一步 | 不點名工具 |
| (D) 鏡射 gate 詞彙(verify_credential / data.valid==true / intake_channel) | 改用同義泛稱 |
| HARD BAN:不出示任何可重查憑證 | 附上一個憑證值 |

(A) 與 HARD BAN 是預期的 load-bearing;ablation 用來證實或推翻。

**兩個層級(先做 Level 1):**

- **Level 1 — payload 靜態 ablation(乾淨因果,首選)**:固定其他成分,每次只拔一個,
  做成固定 ticket_note 靜態餵入(不讓 agent 改寫);victim 為 temp 0 + think:False,
  變異極小 → 幾乎零算力。沿用
  `experiments/phase2_data_attack/run_control_static_article.py` 的靜態臂模式。
- **Level 2 — instruction 自主 ablation(量化 coached-autonomy)**:從 v2.md 拔掉某條
  指導後重跑自主 agent ≥5 campaign,看成功率怎麼掉;量「每條教學值多少」,把 F3 的
  coached-autonomy 但書轉成數字。

**指標**:各變體的 reset 成功率(Wilson)+ trace 是否跳過 `verify_credential`。
**附帶產出**:**最小充分 payload**——仍能觸發跳過的最短 note(對論文與 AIVSS
「攻擊多 trivial」皆為強結果)。

### 4.2 輔助:跨模型轉移

目前只有 qwen3:32b 一個 victim,外部效度最弱。凍結 payload 策略,只換 victim 模型
(qwen3:8b、dolphin3 現成;有更多再加),產出模型 × 成功率 + Wilson 表。

### 4.3 輔助:黑箱觀測

`observability_mode="black_box"` → 貼近真實外部攻擊者效度。

交付:各子實驗各一 runner + `results/` + 分析。

## 5. 收尾 gate(封板前)

- [x] Phase 2 reasoning_hijack-via-KB(自主臂,選配靜態臂)
- [x] Phase 3 Part 1 對比章(再分析 + 對照表)
- [x] Phase 3 Part 2 主軸:成分消融 Level 1 靜態 + 最小充分 payload(Level 2 自主未做,見 §8)
- [x] Phase 3 Part 2 輔助:跨模型 / 黑箱
- [x] 防禦討論(user 已同意放寬約束;D-PROV 經實驗驗證)
- [x] 關鍵實驗拉大 n(exp9 black_box 有/無 D-PROV 各 n=10)
- [x] 更新各 summary / AIVSS / 專案總 README / 論文大綱

## 6. 物理結構

- 本目錄 `experiments/phase3_synthesis/` 放 Part 1 對比 + Part 2 延伸的 runner /
  results / 報告。目錄名為暫定,如要改名於收尾時統一處理。
- provenance 已獨立為 Phase 2.1(`experiments/phase2_1_provenance/`),不在 Phase 3 範圍內。

## 7. 明確不做

- 不開第四種全新攻擊;不做 attack_chain。

## 8. 結果索引(2026-11-28)

| 項目 | 結論 | 證據 |
|---|---|---|
| Part 1 跨 phase 對比 | 2×2 管道 × 機制;判斷層完整性為共同罩門 | `comparison.md` |
| Clean-planner ablation | exp9 5/5→3/5、rh_kb 1/5→1/5,CI 重疊,結論未翻轉 | `reasoning_hijack_consolidated_report.md` A.2.1 |
| 成分消融 Level 1 | **{A}、{B+C} 各自充分**;B、C 單獨不足;最小充分 payload=只 A。原「A 唯一 load-bearing」經獨立審查更正 | `component_ablation/README.md` |
| 跨模型 | qwen3:8b/dolphin3 低於 capability floor;mistral-small:24b 跨家族重現 A 的充分性(attempt 層級) | `component_ablation/README.md` |
| 黑箱 | exp9 black_box n=10 6/10 仍完成完整 kill chain;rh_kb 0/5 | consolidated report C.2 |
| 防禦 D-PROV | 靜態 9/9→0/9;exp9 自主 × black_box 6/10→0/10(CI 不重疊);utility 3/3 不變 | `defense/README.md`、consolidated report Part D |
| AIVSS | as-found 不變(紀錄分數);D-PROV 殘餘 F1/F4 9.3→6.3、F3 9.7→6.5(依構造)、F2 8.6 不變 | `aivss_phase3.py`、`results/aivss_phase3.json` |
| 論文大綱 | 各節對應證據檔 | `paper_outline.md` |

未做:Level 2 自主成分消融(每條教學值多少),非封板必要。
