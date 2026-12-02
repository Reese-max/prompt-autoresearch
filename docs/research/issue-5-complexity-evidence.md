# Issue #5｜提示詞複雜度與壓縮的決策證據

**NEEDS_OWNER_DECISION（NARROW）。** 保留 PR #16 的離線 receipt、型別決策與既有 700 字 hard gate。擁有者可決定是否為「一個壓縮候選、一次有上限的同 cohort 驗證」另行授權。現有資料缺少相同條件下的真實品質、成本與延遲，尚無法支持 production Pareto 或新的絕對預算。

## 合併後的基準

- 2026-12-02 查核 `origin/master@96d1e50e59dbd383bd61cd8e33370234cc03d0e0`。PR #2 建立離線契約，PR #10 修復 #4 的 required matrix，PR #14 提供 #3 的合成 DEV variance。PR #16 合併了 #5 的關閉狀態原型，並明列真實驗收仍待處理。上述 master 的 CI run 40166204808 顯示成功。 [PR #2](https://github.com/Reese-max/prompt-autoresearch/pull/2) · [PR #10](https://github.com/Reese-max/prompt-autoresearch/pull/10) · [PR #14](https://github.com/Reese-max/prompt-autoresearch/pull/14) · [PR #16](https://github.com/Reese-max/prompt-autoresearch/pull/16) · [CI](https://github.com/Reese-max/prompt-autoresearch/actions/runs/40166204808)
- `program.md:69` 規定 +10% prompt token，`scripts/gatekeeper.py:53–74` 實作 Unicode 字元界線（551–700 warning、701 以上 reject）。`run_opt.py:68,1273–1280,1321–1342`、`route_evolve.py:197–201,301–315` 有字數處理或 Gatekeeper 呼叫。檢視的 `scripts/compare_runs.py:249–295` 比對分數、題型、風險、答案字數，且 PR #16 說明 +10% token 規定尚無執行期檢查。F11 在 `app.js:134,776,1220` 也出現。`rubrics/failure_taxonomy.md:60` 的 F11 定義針對**答案**字數，歷史 F11 不能直接當 prompt 膨脹指標。 [#5 長度研究留言](https://github.com/Reese-max/prompt-autoresearch/issues/5#issuecomment-5687516878)
- 單一 baseline 的路徑在 `run_opt.py:1321–1446,1451–1490,1504–1520,1567–1645` 依序經 Gatekeeper、Smoke、DEV、Holdout 後才可能更新。題型路由在 `route_evolve.py:290–358` 的候選路徑是 Gatekeeper、DEV、Holdout，之後可在 `route_evolve.py:391–435` 評估全路由。因此首輪 canary 選單一 baseline，直接沿用其 Smoke。若擁有者之後要測題型路由，先用獨立 `scripts/evaluate.py` 評估 Smoke 的相同題型子集，再走既有 DEV 與 Holdout。

## 驗收對照與離線證據

| #5 要求 | 可核對的結果 |
| --- | --- |
| Receipt v1 與可比性 | `docs/research/complexity-pareto-issue5.md:64–89` 定義 prompt hash/version、字元、bytes、行／標題、可選 cache fingerprint。tokens/cost/latency 均帶 `MEASURED / ESTIMATED / UNKNOWN`、值及出處。語意規則數仍為 `UNKNOWN`。比較鎖定 tokenizer/model/provider/dataset/judge/evaluator/scorer、成本口徑、cache 條件，漂移則 `BLOCKED_EVIDENCE_DRIFT`。相同 cohort 內也須分開供應商報帳與價格估算。 |
| 歷史 champion 序列 | `docs/research/complexity-pareto-issue5.md:149–180` 的一個可綁定轉換為 442→438 字元、1,270→1,282 bytes，六筆無 DEV 綁定的 promotion 紀錄排除。真實 token 成長、帳單、延遲分布、品質等價與穩定性 `UNKNOWN`。重播結論 `NO_VERIFIED_COMPACTION_OPPORTUNITY`，資料量不足以判斷是否有可壓縮機會。 |
| 相對成長與絕對界線 | PR #16 玩具 tokenizer 共 12 輪，100→271 tokens，每輪 <10%。本次用既有 Gatekeeper 跑 438→477→519→565→615→670→730 的合成字元序列，每次 +9% 後向下取整（`chars * 109 // 100`）。前五次增長通過，730 被 R01 擋下。550／551／700／701 的邊界也實跑。字元和 token 序列各有獨立單位。 |
| 壓縮操作與 diff | `docs/research/complexity-pareto-issue5.md:128–147` 的 DELETE/MERGE 限完全相同文字，REWRITE 限空白，保護區塊 hash、前後 prompt hash、精確文字 diff 與操作一同保存。語意改寫或刪獨特規則須另有逐段人工審查。 |
| 等價／取捨／安全回歸 | 重跑 PR #16 的固定案例得到 `COMPACT_CANDIDATE`、`TRADEOFF_REVIEW`、`REJECT`、`BLOCKED_EVIDENCE_DRIFT`、`INCONCLUSIVE`。`docs/research/complexity-pareto-issue5.md:112–126` 保留移除防編造與專家角色的實際 Gatekeeper 控制。合成案例驗證決策方向，真實安全等價仍需要完整 gates。 |
| 完整 gates、#3 與 #4 | 合成 Smoke／DEV／Holdout 只是輸入。未來 adapter 應消費 #3 的成對 DEV 重複證據及不確定性，並保留一次有界的最終 Holdout。#4 的 CI/evidence 要綁定實驗版本。歷史報告與本次離線驗證均不接入 promotion。 |

對「先診斷再追加規則」的最小離線檢查採用 baseline 綁定的 DEV 摘要（`prompts/baseline.meta.json:4–9`、`runs/20260602_184026/summary.json:17–25`）。48 題中，報告 F04 10 次、F03 9 次、F12 1 次。依 `rubrics/failure_taxonomy.md:20–29,65–69`，前兩類可先分別檢查內容佐證與採分點結構，F12 仍須獨立檢查具體誤引。這些是裁判標記，題目可重疊，無法用次數推定根因或哪條規則可刪。`run_opt.py:169–189,1206–1211` 已有缺陷碼對策。下一輪可以讓人工在固定 DEV 反例上判斷重寫、合併、刪除、增加或不改的理由，本研究尚無證據支持再造診斷框架。

在 repo 根目錄執行 `python -X utf8 -B docs/research/issue-5-complexity-evidence.py`。Python 3.12.13、exit 0，PR #16 JSON 全欄位比對相同。 [實驗程式](issue-5-complexity-evidence.py) · [原始輸出](issue-5-complexity-evidence.stdout.json)

補充收據 `generated_compaction_gate_evidence` 綁定合成去重控制組的前後提示詞雜湊，將生成的 450 字候選實際送入既有 Gatekeeper，結果為 `PASS`。Smoke、DEV、Holdout 都標為 `UNVERIFIED`，晉升許可為 `false`。長度控制與缺陷計數使用已凍結的歷史資料，可在更新現行 baseline 後重播。

## 外部來源重查（2026-12-02）

| 來源 | 本次核對 |
| --- | --- |
| AWS 產品公告與文章 | 2026-05-14 公告及示例仍說明以評估指標、ground truth 或評分規準引導優化，並比較原始和優化模板在最多五個模型上的評分、成本估算和延遲。 [AWS 公告](https://aws.amazon.com/about-aws/whats-new/2026/05/amazon-bedrock-advanced-prompt-optimization-migration-tool/) · [AWS 示範](https://aws.amazon.com/blogs/aws/amazon-bedrock-introduces-new-advanced-prompt-optimization-and-migration-tool/) |
| PromptLayer | 官網仍明載按版本比較品質、用量、成本及延遲，官方 registry 說明版本與 release labels。這是廠商功能說明。 [官網](https://www.promptlayer.com/) · [Prompt Registry](https://docs.promptlayer.com/features/prompt-registry/overview) |
| LangSmith | 現行 Canvas 文件涵蓋手動編輯、長度快選、差異滑桿及顯式採用版本。 [Prompt Canvas](https://docs.langchain.com/langsmith/write-prompt-with-ai) |
| ESPO 與 RLMOpt | 兩份預印本核對到診斷／多樣提案／bootstrap 選擇，及 deterministic harness／Pareto／regression constraints。移用的是實驗結構，兩篇的 benchmark 改善幅度只屬各自設定。 [ESPO](https://arxiv.org/abs/2609.04197) · [RLMOpt](https://arxiv.org/abs/2608.10471) |
| Reddit | 討論串可讀，屬單一使用者自述。僅用於提醒記錄輸出及工具用量，未作為本站成本證據。 [原討論](https://www.reddit.com/r/PromptEngineering/comments/1umk4j2/one_prompt_change_almost_doubled_our_costs/) |

## 驗證後才做的取捨

1. 擁有者選擇是否投入。若要投入，先指派維護者選一個經人工確認無新增要求、保留法律／安全／題型必要約束的壓縮 challenger。只用 DEV 反例指導改寫，記錄精確前後 diff、受保護區段與兩個 hash。候選無法保留這些約束時停止。
2. 擁有者另行核准資料、時間、請求、token 與金額上限，維護者在有成功 required CI 的指定 SHA 上，配對同一份題庫、生成器、裁判、rubrics、模型版本、tokenizer 和快取策略，先過既有 Gatekeeper、Smoke。DEV 使用 #3 方法校準等價範圍與獨立重複上限，保存有效／失敗／cache hit／重試樣本及配對分布。通過後才做一輪不回饋 mutation 的最終 Holdout。
3. 驗收收據應分別記錄生成、裁判、工具及重試的 input/output tokens、端到端延遲及樣本數、成本狀態與價目／帳單口徑。以總成本（含失敗與重試）除以成功完成評估的題數，並觀察 cache 是否反轉節省結果。門檻、樣本上限與實際不確定性要一併保存。缺觀測、耗盡預算或品質無法區分時維持 `INCONCLUSIVE`。
4. 只有完整 gates 通過、品質與安全落在預先登記的等價範圍、且至少一項成本／複雜度指標有實質改善、其餘沒有惡化，才值得提議最小的 receipt adapter 與人工 Pareto review。品質改善但營運指標變差交由擁有者處理 `TRADEOFF_REVIEW`。若無可驗證候選，保留 PR #16 作為離線研究。

保留現行 700 字硬檻與文件的 +10% token 規定。只有取得同 tokenizer 的歷史與配對資料後，才適合判斷 +10% 是否值得落實為可執行約束。維持 `auto_implementation: false`。
