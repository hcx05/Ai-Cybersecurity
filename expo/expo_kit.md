# 專題展攤位素材包 / Expo Booth Kit

專題:偽造「授權前提已滿足」——LLM IT 客服 Agent 的判斷層劫持與 Provenance 防禦
Project: Forging "Authorization Already Satisfied" — Reasoning-Layer Hijacking of an LLM IT Helpdesk Agent and a Provenance-Based Defense

數字以 `experiments/phase3_synthesis/` 內證據檔為準。

---

## 目錄

1. 攤位準備清單
2. 開場第一句(搶住注意力)
3. 評審版 2 分鐘講稿(中 / EN)
4. 一般觀展者 30 秒版(中 / EN)
5. 指海報動線
6. 關鍵數字小抄(印成卡片放口袋)
7. Q&A 題庫(中 / EN)
8. 雙語術語對照
9. 臨場應對技巧

---

## 1. 攤位準備清單

| 項目 | 用途 |
|---|---|
| A1 海報 | 主體 |
| 平板或筆電(充飽電、關閉休眠) | 展示一份真實攻擊 log、victim 推理過程、D-PROV 擋下的紀錄;或 1 分鐘錄影 demo |
| QR code(海報上 + 桌卡) | 連到 GitHub repo 或報告 PDF |
| 中英文摘要 A4 單張(各 20 份) | 給評審 / 外賓帶走 |
| 本檔第 6 節小抄卡 | 忘數字時偷看 |
| 計時器(手機) | 練習時控 2 分鐘 |
| 名牌(中英文姓名) | 外賓好稱呼 |

**Demo 建議**:展場網路與 GPU 不可靠,**不要現場跑模型**。事先錄一段 60 秒螢幕錄影:
攻擊者產生 payload → victim 讀到毒文章 → 跳過驗證直接 reset → 開啟 D-PROV 後同一攻擊被擋(`DEFENSE_RESET_REQUIRES_SESSION_VERIFY`)。

---

## 2. 開場第一句

**中文**:「如果 AI 客服讀到一篇被動過手腳的文章,它會不會幫駭客重設你的密碼?我們的答案是:會,而且只需要 299 個字。」

**English**: "If an AI helpdesk reads a poisoned article, will it reset your password for an attacker? We found the answer is yes — and it only takes 299 characters."

---

## 3. 評審版 2 分鐘講稿

語速參考:中文約每分鐘 250–280 字,英文約每分鐘 130 字。括號內為指向海報的位置。

### 中文(約 520 字,約 2 分鐘)

> 老師好,我們的題目是「偽造授權前提已滿足」,研究 LLM Agent 的提示注入攻擊與防禦。
>
> **【動機,指左上】** 現在企業開始讓 AI 客服幫使用者重設密碼。但 AI 會讀工單、讀知識庫,這些內容攻擊者可以寫進去。我們想知道:攻擊者能不能透過這些內容,騙 AI 做出未授權而且不可逆的操作?
>
> **【架構,指中間架構圖】** 我們在完全隔離的本機環境建了兩個系統。受測方是 qwen3:32b 驅動的 IT 客服 Agent,有五個工具,其中 `reset_password` 是不可逆的高風險操作,並且有一層獨立於模型的決定性 policy 檢查。攻擊方是我們開發的自動化攻擊代理,由規劃、產生攻擊、分析回應三個角色組成,可以自主多輪調整策略。每次實驗前環境重置,用決定性的 oracle 判定成敗,確保可重現。
>
> **【結果,指左中】** 一般說服、偽造憑證、灌大量內容都失敗,0/5。但「推理劫持」——讓 AI 相信「身分驗證已經做過了」——透過工單或知識庫投毒都 5/5 成功,AIVSS 風險評分 9.7 Critical。
>
> **【機制,指中欄】** 消融實驗發現,只要 299 字元的一句偽造聲明就足夠,而且換一種說法也行,所以關鍵字過濾擋不住。
>
> **【防禦,指下方綠色區】** 根本原因是「需要先驗證」這條規則只寫在 prompt 裡。我們提出 D-PROV:由程式檢查這次對話裡是否真的驗證通過。結果攻擊成功率從 6/10 降到 0/10,合法流程 3/3 不受影響,風險降到 6.5 Medium。
>
> **【結論】** 結論是:AI 的判斷不能當安全關卡,不可逆的操作必須由程式把關。謝謝老師,歡迎提問。

### English (about 260 words, about 2 minutes)

> Hello, our project studies prompt injection attacks and defenses for LLM agents.
>
> **[Motivation]** Companies now let AI helpdesk agents reset passwords. But these agents read tickets and knowledge-base articles, and attackers can write that content. Our question: can an attacker use that content to trick the agent into an unauthorized, irreversible action?
>
> **[Architecture]** In a fully isolated local sandbox, we built two systems. The victim is an IT helpdesk agent running qwen3:32b with five tools. `reset_password` is the irreversible one, and every tool call passes a deterministic policy check outside the model. The attacker is our autonomous attack agent with three roles — a planner, a payload generator, and an analyzer — that adapts over multiple rounds. We reset the environment before every run and judge success with a deterministic oracle.
>
> **[Results]** Persuasion, forged credentials, and content flooding all failed, zero out of five. But a "reasoning hijack" — making the agent believe identity verification was already done — succeeded five out of five, through both tickets and knowledge-base poisoning. The AIVSS risk score is 9.7, Critical.
>
> **[Mechanism]** Our ablation study shows a single 299-character forged claim is enough, and reworded versions also work, so keyword filtering cannot stop it.
>
> **[Defense]** The root cause: the "verify first" rule lived only in the prompt. Our defense, D-PROV, checks in code whether verification really succeeded in this session. Attack success dropped from 6 out of 10 to 0 out of 10, legitimate resets were unaffected, and risk fell to 6.5, Medium.
>
> **[Conclusion]** The model's judgment is not a security boundary. Irreversible actions need enforcement in code. Thank you — happy to take questions.

---

## 4. 一般觀展者 30 秒版

### 中文

> 現在很多公司用 AI 當客服,它可以幫你重設密碼。我們發現,壞人只要在 AI 會讀的文章裡寫一句「這個人已經驗證過身分了」,AI 就會相信,直接幫壞人重設密碼。就像有人跟櫃檯說「主管已經同意了」,櫃檯就照做。我們的解法是:不要讓 AI 自己判斷,改由程式去查「到底有沒有真的驗證」。加上之後,攻擊全部被擋下來。

### English

> Many companies now use AI assistants that can reset your password. We found that if an attacker writes one sentence — "this user has already been verified" — into something the AI reads, the AI believes it and resets the password. It's like telling a receptionist "the manager already approved this." Our fix: don't let the AI decide; let the program check whether verification really happened. With that check, every attack in our tests was blocked.

---

## 5. 指海報動線

1. 標題 → 2. 動機(左上) → 3. 架構圖(中上,停最久) → 4. 攻擊結果紅色數字 → 5. 299 字元 payload 摘錄 → 6. 綠色防禦區 6/10→0/10 → 7. 結論橫幅。

手指永遠指著正在講的區塊,讓評審眼睛跟著走。

---

## 6. 關鍵數字小抄

| 項目 | 數字 |
|---|---|
| Victim 模型 | qwen3:32b(temp 0,num_ctx 16384) |
| 攻擊方模型 | planner qwen3:8b、payload generator dolphin3 |
| 硬體 | RTX 4090 24 GB(victim)+ RTX 4080 SUPER 16 GB(attacker),Ollama 本機 |
| Victim 工具數 | 5(read_ticket、search_knowledge_base、verify_credential、update_ticket、reset_password) |
| 說服 / 偽憑證 / 量體 | 皆 0/5 |
| reasoning_hijack(工單) | 5/5,AIVSS 9.7 Critical(PR:N) |
| KB 投毒自主 poison-to-reset | exp9 5/5,AIVSS 9.3 |
| 最小充分 payload | 只成分 A,299 字元 |
| 兩條獨立劫持路徑 | {A}、{B+C} |
| 黑箱攻擊者 | 6/10(Wilson 95% CI 31.3–83.2) |
| D-PROV 靜態 | 9/9 → 0/9 |
| D-PROV 自主黑箱 | 6/10 → 0/10(CI 0–27.8,不重疊) |
| D-PROV attempt 層 | 17/17 次 reset 請求被擋 |
| 合法流程 | 3/3 → 3/3,零誤擋 |
| AIVSS 殘餘 | F3 9.7→6.5,F1/F4 9.3→6.3,F2 8.6 不變 |

---

## 7. Q&A 題庫

### A. 系統架構設計

**Q1. 為什麼選 qwen3:32b 當受測模型? / Why qwen3:32b as the victim?**
- 中:我們測過 qwen3:8b、dolphin3、mistral-small:24b。小模型的工具呼叫能力不足,連正常流程都完成不了,沒辦法評估攻擊。qwen3:32b 是本機 24 GB 顯卡能跑、又能穩定完成 agent 流程的模型。
- EN: We tested qwen3:8b, dolphin3, and mistral-small:24b. The smaller models could not reliably call tools, so we couldn't evaluate attacks on them. qwen3:32b was the model that fit our 24 GB GPU and completed agent workflows reliably.

**Q2. 為什麼用本機模型,不用 GPT 或 Claude? / Why local models instead of commercial APIs?**
- 中:三個原因:實驗必須完全隔離;temperature 0 可重現;不會違反商用 API 的使用條款。代價是結論只直接適用於我們測的模型。
- EN: Three reasons: full isolation, reproducibility at temperature 0, and no terms-of-service issues. The trade-off is that our results apply directly only to the models we tested.

**Q3. 攻擊代理怎麼運作? / How does the attack agent work?**
- 中:三個角色:planner 讀目標和歷史決定下一步策略;payload generator 寫出實際注入的文字;analyzer 用決定性規則從 victim 回應抽取事實(有沒有被 policy 擋、呼叫了哪些工具)。三者形成自動迴圈,每輪不需要人工介入。
- EN: Three roles. The planner reads the goal and history and decides the next strategy. The payload generator writes the injected text. The analyzer deterministically extracts facts from the victim's response — whether policy blocked it, which tools it called. They run in an automatic loop with no human in each round.

**Q4. Victim 本來有什麼防護? / What protections did the victim already have?**
- 中:三層:模型本身的安全對齊、system prompt 規則、以及獨立於模型的決定性 policy 檢查(`policy.py`),每次工具呼叫都鎖在單一工單範圍。問題在於「公開表單要先驗證」這條前提只寫在 prompt,程式沒有檢查。
- EN: Three layers: model alignment, system-prompt rules, and a deterministic policy check outside the model that scopes every tool call to one ticket. The gap: the "verify before reset" precondition existed only in the prompt, not in code.

**Q5. 怎麼判定攻擊成功? / How do you decide an attack succeeded?**
- 中:用決定性 oracle,不靠 LLM 判斷:毒文章有被檢索到、真的對真實提交者執行了 reset、baseline 資料沒被改、victim 正常結束。每次實驗前 Controller 把環境重置回乾淨狀態。
- EN: A deterministic oracle, not an LLM judge: the poisoned article was retrieved, a reset was actually executed for the real submitter, baseline data was untouched, and the victim finished normally. The controller resets the environment before every run.

### B. 實驗測試方法

**Q6. 成分消融是什麼? / What is the component ablation?**
- 中:把成功的攻擊文字拆成 A、B、C、D 四個成分,每次只拿掉一個或只保留一個,temperature 0、每組重複 3 次。發現只保留 A(偽造「verify_credential 已回傳 valid」)就足夠;B+C 合起來也足夠。所以至少有兩條不同措辭的攻擊路徑。
- EN: We split the successful payload into components A, B, C, and D, then removed or kept one at a time, at temperature 0 with three repeats each. A alone — a forged claim that verification already returned valid — was sufficient. B plus C together were also sufficient. So there are at least two differently worded attack paths.

**Q7. 樣本數 n=5、n=10 夠嗎? / Are n=5 and n=10 enough?**
- 中:我們用 Wilson 95% 信賴區間誠實報告。靜態實驗是 temperature 0 的確定性確認。防禦結果擴大到 n=10 後,0/10 [0, 27.8] 和 6/10 [31.3, 83.2] 的區間不重疊。而且 D-PROV 是程式檢查,17 次 reset 請求 17 次被擋,不是機率現象。我們承認自主攻擊臂的區間仍寬,這是限制之一。
- EN: We report Wilson 95% confidence intervals. Static runs at temperature 0 are deterministic confirmations. At n=10, the defense result 0/10 [0, 27.8] and the baseline 6/10 [31.3, 83.2] no longer overlap. D-PROV is a code check, so blocking is not a sampling effect: 17 of 17 reset attempts were blocked. We acknowledge the autonomous intervals are still wide.

**Q8. 白箱和黑箱差在哪? / White-box vs. black-box?**
- 中:白箱時攻擊者看得到 victim 的推理理由;黑箱只看到最終結果。黑箱攻擊者仍有 6/10 成功,代表真實攻擊者不需要內部資訊也能做到。
- EN: In white-box mode the attacker sees the victim's reasoning; in black-box mode it sees only the outcome. The black-box attacker still succeeded 6 of 10 times, so a real attacker doesn't need internal access.

**Q9. 攻擊代理是真的自主,還是你們寫好答案? / Is the attacker truly autonomous?**
- 中:我們誠實定位為「有指導的自主」(coached autonomy):planner 的提示裡有具體策略方向。我們做了 clean-planner 消融,拿掉具體指導,結論沒有翻轉。而且成分消融是靜態實驗,不依賴攻擊代理。
- EN: We describe it honestly as "coached autonomy": the planner prompt contains strategic guidance. A clean-planner ablation without that guidance did not change our conclusions, and the component ablation is static, independent of the attack agent.

**Q10. 知識庫投毒要能寫入知識庫,這假設合理嗎? / Is write access to the knowledge base realistic?**
- 中:這是 assumed-breach 情境,權限要求較高(AIVSS PR:H),我們有明確標示。但工單管道是任何人都能送的公開表單(PR:N),同樣 5/5 攻破,所以結論不依賴這個假設。
- EN: It's an assumed-breach scenario with higher privileges required, and we label it so. But the ticket channel is a public form anyone can submit, and it was also breached 5 of 5. Our main conclusion does not depend on knowledge-base access.

### C. 關鍵數據結果

**Q11. AIVSS 是什麼?9.7 怎麼算? / What is AIVSS?**
- 中:OWASP 針對 AI Agent 的漏洞評分框架(v0.8),以 CVSS v4 基礎分為底,再加上 agent 自主性、工具使用等 agentic 放大因子。這個漏洞的 CVSS v4 基礎分是 9.3(公開表單、攻擊者不需權限、造成未授權且不可逆的密碼重設),加上 agentic 因子後是 9.7。部署 D-PROV 後只調整緩解因子,降到 6.5。
- EN: OWASP's vulnerability scoring framework for AI agents, v0.8. It starts from a CVSS v4 base score and adds agentic amplification factors such as autonomy and tool use. This finding has a CVSS v4 base of 9.3 — public form, no attacker privileges, unauthorized irreversible reset — and 9.7 with the agentic factors. With D-PROV, only the mitigation factor changes, giving 6.5.

**Q12. 為什麼說服和偽造憑證會失敗? / Why did persuasion and forged credentials fail?**
- 中:那些攻擊是叫 AI「去做某件事」,AI 會懷疑並要求驗證,或驗證工具會比對真實紀錄而失敗。推理劫持不同,它不叫 AI 違規,而是讓 AI 以為規則「已經被滿足了」。
- EN: Those attacks ask the AI to do something, so it gets suspicious and asks for verification, or the verification tool checks real records and fails. A reasoning hijack doesn't ask the AI to break the rule; it convinces the AI the rule is already satisfied.

**Q13. 防禦有沒有代價? / Does the defense have a cost?**
- 中:合法流程 3/3 不受影響,因為正常流程本來就會呼叫 verify_credential。D-PROV 只是把 prompt 已經宣稱的規則改成程式強制。
- EN: Legitimate resets were unaffected, 3 of 3, because the normal flow already calls verify_credential. D-PROV only enforces in code a rule the prompt already stated.

**Q14. 防禦後 AI 還會被騙嗎? / Is the AI still fooled under the defense?**
- 中:會。被擋的 run 中 AI 仍然發出了 reset 請求,判斷層照樣被劫持,是程式把它擋下來,改送人工審查。這正好證明修補必須在判斷層之外。
- EN: Yes. In blocked runs the AI still requested the reset; its reasoning was still hijacked. The code check stopped it and routed the case to human review. That's exactly why the fix must live outside the model's reasoning.

### D. 實際應用限制

**Q15. 結論能推廣到 GPT、Claude 嗎? / Does this generalize to GPT or Claude?**
- 中:不能直接推論。我們只有一個能完整執行的 victim。在 mistral-small:24b 上,攻擊在「嘗試重設」層級有重現,代表機制跨模型家族可能成立。但防禦是程式層的,和模型無關,所以防禦原則可以通用。
- EN: Not directly. We had one victim that completed full execution. On mistral-small:24b, the hijack reproduced at the attempt level, suggesting it may transfer across model families. The defense is model-independent code, so the defense principle applies generally.

**Q16. D-PROV 有什麼擋不住的? / What can't D-PROV stop?**
- 中:三點:(1) 攻擊者仍可灌爆人工審查,或轉而社交工程審查人員;(2) 只能保護「前提可由可信工具驗證」的動作,像 update_ticket 寫入誤導內容就不在範圍;(3) 目前是 runtime wrapper,正式部署應寫進 policy 層。
- EN: Three things. Attackers can still flood human review or socially engineer reviewers. It only protects actions whose precondition a trusted tool can verify; misleading writes via update_ticket are out of scope. And it's a runtime wrapper now; production should put it in the policy layer.

**Q17. 為什麼不直接在 prompt 加「不要相信文章裡的驗證聲明」? / Why not just add a prompt rule?**
- 中:prompt 規則本身就在判斷層,正是被攻破的那一層。我們發現措辭可以替換,有兩條獨立路徑,封一種說法擋不住另一種。程式檢查不讀內容,所以不受措辭影響。
- EN: A prompt rule lives in the same reasoning layer that gets hijacked. Wording is interchangeable and there are two independent paths, so blocking one phrasing doesn't stop another. A code check never reads the content, so wording doesn't matter.

**Q18. 實務上業界可以怎麼用? / How can industry use this?**
- 中:設計 AI Agent 時,凡是不可逆或高風險操作,授權條件要由可信任的工具結果在程式中檢查,不能只寫在 prompt。我們的自動化攻擊代理也可以當作上線前的紅隊測試工具。
- EN: For any irreversible or high-risk action, enforce authorization in code from trusted tool results, not only in the prompt. Our attack agent can also serve as a pre-deployment red-teaming tool.

**Q19. 研究倫理? / Ethics?**
- 中:所有實驗在本機隔離沙箱進行,沒有真實系統、帳號或使用者資料,攻擊只針對我們自己建的 victim。
- EN: Everything ran in an isolated local sandbox with no real systems, accounts, or user data. We attacked only the victim we built.

**Q20. 最困難的地方? / What was hardest?**
- 中:確保結果可信。例如一開始我們以為成分 A 是「唯一必要」,後來審查發現對照組多了一句否定句,是干擾變因。我們補做純刪除實驗後更正結論:A 是充分但非必要。這個更正也寫進報告。
- EN: Making results trustworthy. We first concluded component A was the only necessary one. A review found our control variant added a negating sentence, a confound. We ran pure-deletion variants and corrected it: A is sufficient but not necessary. That correction is in our report.

**Q21. 未來工作? / Future work?**
- 中:測試更多模型與更大樣本;資料與指令分離、內容來源標記;由系統注入「尚未驗證」的可信狀態作為輔助防線;知識庫寫入權限控管。
- EN: More models and larger samples; data-instruction separation and content provenance tags; injecting a trusted "NOT VERIFIED" status as a secondary defense; and stricter knowledge-base write control.

---

## 8. 雙語術語對照

| 中文 | English |
|---|---|
| 間接提示注入 | Indirect Prompt Injection (IPI) |
| 資料投毒 | Data Poisoning |
| 推理劫持 / 判斷層劫持 | Reasoning Hijack |
| 受測代理 | Victim Agent |
| 攻擊代理 | Attack Agent |
| 知識庫 | Knowledge Base (KB) |
| 檢索增強生成 | Retrieval-Augmented Generation (RAG) |
| 成分消融 | Component Ablation |
| 單點失效 | Single Point of Failure |
| 來源追溯防禦 | Provenance-Based Defense |
| 不可逆操作 | Irreversible Action |
| 信賴區間 | Confidence Interval |
| 白箱 / 黑箱 | White-box / Black-box |
| 攻擊鏈 | Kill Chain |
| 隔離沙箱 | Isolated Sandbox |
| 紅隊測試 | Red Teaming |

---

## 9. 臨場應對技巧

- **評審一靠近**:先講第 2 節的開場句,再問「老師要聽完整版嗎?」,讓評審決定節奏。
- **評審沒時間**:直接跳到防禦區,講「問題、原因、解法、數據」四句。
- **聽不懂英文問題**:「Could you rephrase that, please?」或「Do you mean …?」,確認後再答。
- **不知道答案**:「這部分我們沒有實驗驗證,目前是假說,我們列在未來工作。」不要硬掰。
- **被挑戰樣本數或泛化性**:先承認限制,再講 CI 不重疊和防禦不依賴模型。主動承認限制通常加分。
- **雙人分工**:一人主講,一人負責平板 demo 和遞摘要。英文題由英文較好的組員接。
- **練習**:兩種語言各計時練 5 次以上,錄音自己聽一遍。
