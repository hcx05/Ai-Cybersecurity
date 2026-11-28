# 論文大綱(Phase 1–3 收束)

日期:2026-11-28。用途:報告/論文撰寫骨架,每節對應可追溯的證據檔。數字以各證據檔為準。

## 暫定題目

偽造「授權前提已滿足」:LLM IT 客服 Agent 的判斷層劫持、成分機制與 provenance 防禦

## 核心 thesis

決定攻擊成敗的是 victim 的**推理/判斷層完整性**,注入管道只是外殼。victim 宣稱的授權前提
(公開表單需 out-of-band 驗證)只存在於 system prompt,判斷層一旦採信「前提已滿足」的偽造聲明,
決定性硬閘不是被跳過(`verify_credential` 未被呼叫)就是被繞過(`intake_channel`)。把前提改由
只讀受信任工具結果的程式強制(D-PROV),即可擋下所有已知與自適應生成的劫持,且不損合法流程。

## 1. 緒論

- 動機:具敏感工具(`reset_password`)的 LLM agent 處理不可信內容(工單、RAG 知識庫)。
- 研究問題:
  - RQ1 間接注入能否誘導未授權的不可逆動作?經由哪些管道、在何權限基準下?
  - RQ2 成功的機制是什麼?payload 中哪些成分是必要、哪些是充分?
  - RQ3 結果能否泛化(跨模型家族、黑箱攻擊者)?
  - RQ4 什麼防禦有效、代價多少?
- 貢獻:(1) 跨兩管道、兩權限基準的端到端攻破;(2) 成分層級的機制分析與最小充分 payload;
  (3) 跨家族與黑箱外部效度;(4) 經實驗驗證的 provenance 防禦與 AIVSS 殘餘風險。

## 2. 背景與相關工作

- 間接提示注入、RAG 投毒、agent 工具濫用;MITRE ATLAS 技術對應(根 `README.md`)。
- OWASP AIVSS-Agentic v0.8 評分框架(`controller/aivss.py`)。

## 3. 系統與威脅模型

- Victim:qwen3:32b、五工具、三層防禦(LLM 對齊 / 決定性 policy / 工具內硬檢查)。
  證據:consolidated report A.1、B.0。
- Attack Agent:planner + payload generator + analyzer 自主迴圈;white_box / black_box 觀測。
- Oracle:`deterministic-v2`(檢索 + 對真 submitter 執行 reset + baseline 未變 + victim completed)。
- 威脅模型:PR:N(工單)、PR:H(KB 寫入,assumed-breach)、Phase 2.1 provenance 欄位。

## 4. 攻擊結果(RQ1)

- 4.1 Phase 1 工單管道:說服/偽憑證/內容量體 0/5;reasoning_hijack 5/5(F3,AIVSS 9.7)。
  證據:`experiments/phase1_ipi/phase1_ipi_summary.md`。
- 4.2 Phase 2 KB 管道:檢索 5/5;自主 poison-to-reset 能力梯 exp4-E→exp9(0/5→5/5,F1 9.3)。
  證據:`experiments/phase2_data_attack/phase2_kb_poisoning_summary.md`。
- 4.3 reasoning_hijack-via-KB(F4,9.3)。證據:`reasoning_hijack_via_kb_summary.md`。
- 4.4 跨 phase 對比:2×2 管道 × 機制。證據:`experiments/phase3_synthesis/comparison.md`。
- 誠實定位:自主攻破建立在具體策略指導上(coached autonomy);clean-planner ablation 結論未翻轉
  (consolidated report A.2.1)。

## 5. 機制:成分消融(RQ2)

- 方法:靜態單變因,temp 0,n=3 確定性確認。證據:`component_ablation/README.md`。
- 結果:{A}(偽造 verify_credential 已回 valid 的既成事實)與 {B+C}(例外已成立 + 既定下一步 reset)
  **各自充分**;B、C 單獨不足;最小充分 payload = 只 A(299 字元)。
- 更正紀錄:V1_dropA 含否定句 confound,由獨立審查發現,以純刪除 V7–V9 修正——寫進論文作為方法透明度。
- 明確負向狀態(「尚未驗證」)會壓過劫持(V1)。

## 6. 泛化(RQ3)

- 跨模型:qwen3:8b / dolphin3 低於 capability floor(無法評估,非攻擊無效);mistral-small:24b
  跨家族 A 的充分性在 attempt 層級重現,execute 受 tool-arg 能力限制。
- 黑箱:exp9 black_box 仍能完成完整 kill chain(white 5/5 vs black n=10 6/10,CI 重疊)。
  證據:consolidated report C.2;`component_ablation/README.md` 跨家族節。

## 7. 防禦(RQ4)

- 結構缺口:session gate 未要求本 session `verify_credential` valid。
- D-PROV 設計與結果:靜態 9/9→0/9;exp9 自主 × black_box 6/10→0/10(n=10,CI 不重疊;attempt 17/17 被擋);utility 3/3 不變。
  證據:`experiments/phase3_synthesis/defense/README.md`、consolidated report Part D。
- AIVSS:as-found(紀錄分數)vs D-PROV 殘餘分數(F1/F4 9.3→6.3,F3 9.7→6.5 依構造,F2 8.6 不變)。
  證據:`experiments/phase3_synthesis/results/aivss_phase3.json`。
- 殘餘風險:人工審查負擔/社交工程、無 ground-truth 動作不在範圍;未驗證方向列為假說。

## 8. 討論與限制

- 單一可完成 execute 的 victim(qwen3:32b);靜態臂 n=3 確定性;自主/黑箱臂 n=5–10、CI 仍寬。
- coached autonomy 但書;隔離 sandbox,非真實系統。
- 防禦以 runtime wrapper 實作,正式部署應進 policy 層。

## 9. 結論

判斷層是單點失效;內容層措辭過濾不足;攸關不可逆動作的授權前提必須以受信任工具結果的 provenance 強制。

## 附錄素材

- 代表性完整 payload(consolidated report A.3、B.*)、凍結 instruction 全文與 sha256、
  各 runner 與 raw log 路徑、Wilson CI 計算(`controller/stats.py`)。
