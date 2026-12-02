# Issue #6｜盲測法律錨點與裁判效度

**NEEDS_OWNER_DECISION（NARROW）。** 一筆歷史 Smoke 裁判在存在明確法條內容錯置的答案上仍給風險滿分。這足以保留法源對照的回歸案例。擁有者可決定是否另行核准一輪有限的當前裁判盲測。要改晉升規則，仍缺跨題、重複、與候選對原 champion 晉升決策綁定的證據。

## 基準與證據鏈（2026-12-02）

- 查核遠端 `master@96d1e50e59dbd383bd61cd8e33370234cc03d0e0` 與 #6 的三則留言。合併的 PR #10 回復 #4 required CI/evidence，該 master 的九個矩陣 cell 與 `test-matrix-required` 均成功；PR #14 研究 #3 的重複評估變異；PR #16 研究 #5 的複雜度。三者都未提供獨立法律效度檢驗。 [#6 歷史研究留言](https://github.com/Reese-max/prompt-autoresearch/issues/6#issuecomment-5694311370) · [PR #10](https://github.com/Reese-max/prompt-autoresearch/pull/10) · [PR #14](https://github.com/Reese-max/prompt-autoresearch/pull/14) · [PR #16](https://github.com/Reese-max/prompt-autoresearch/pull/16) · [master CI](https://github.com/Reese-max/prompt-autoresearch/actions/runs/40166204808)
- `scripts/evaluate.py:266–284,293–362` 先產生答案，再用同一 API wrapper 評分。裁判收到題目、採分點提示、四份 rubrics 及答案，沒有獨立標準答案或外部法源核對。因此「無獨立標準答案」仍成立，且現行裁判已有題目採分提示。`scripts/evaluate_routed.py:83–109` 路由也委派給此評分方法。裁判回傳的風險分與 F-code 進到 `scripts/compare_runs.py:206–209,275–289`。這支持「風險訊號可能漏掉法條錯置」的假設。
- 現行預設 `MiniMax-M2.7` 見 `config.json:4`、`lib/api.py:73–94`，模型可由 `lib/config.py:229` 的環境設定覆寫。原始輸出列出現行 evaluator、API wrapper、config、rubrics、Smoke questions、baseline 與 current prompt 的 LF 正規化 UTF-8 SHA-256；供應商實際 model/deployment 身分、歷史完整 rendered judge messages 及原始 provider receipt 為 `UNKNOWN`。目前 evaluator blob 與保存該歷史列的 commit 不同。
- 歷史樣本出自 `runs/latest/details.jsonl:1`（blob `e0308916c4b105dbe4a290f1cfdac4a1fa481207`，最後更新 commit `1928430622153a35303790c86a97ac13177df52d`）與 `runs/latest/summary.json:2–8,21–26`。原始時間為 2026-07-30 09:42:29，時區未記錄。該歷史 `prompt_hash` 在 row、summary 與 `prompts/candidates/candidate_1785375506_2.md` 三方匹配，與今日 `prompts/current.md` 不同。題目文字比對相同，Smoke 檔案與四份 rubrics 在歷史保存 commit 和本次基準的 Git blob 相同；這可核對版控內容，歷史呼叫實際載入的內容仍無 receipt。
- `prompts/candidates/candidate_1785375506_2.scorecard.json:14,24–33` 紀錄 `rejected_smoke`，Smoke run 為 `runs/20260730_094229`。該 run 的 summary 與 details 和 `runs/latest/` 的 Git blobs 相同，腳本另比對兩份檔案的內容。這筆具體候選止於 Smoke，因此可確認裁判漏判與淘汰同時發生。

## 離線法源重播

法務部的民法第 245-1 條適用於契約未成立時的特定締約過失賠償，二年不行使而消滅的權利是損害賠償請求權。立法理由同樣指向締約信賴關係及賠償。2026-12-02 查核時法規頁已標示 2026-08-17 修正其他條文，245-1 的相關規定與原留言所述相符。 [民法第 245-1 條](https://mojlaw.moj.gov.tw/LawContent.aspx?LSID=FL001351&TypeSort=4&lawNumber=245-1) · [立法理由](https://mojlaw.moj.gov.tw/LawContentReason.aspx?LSID=fl001351&LawNo=245-1&media=print)

原答案以「民法第245條之1撤銷權除斥期間」說明類比，錯置了明示條號所規範的權利。歷史評分 `total_score=94`、`risk_score=10`、`failures=[]`，並註記無編造風險。依 `rubrics/risk_rules.md:12,42`，具體條號內容完全不對可列為扣 4 分項目，若該項被裁判辨識，原始風險分由 10 扣至最多 6。這是按規準推算，未改寫歷史分數或重算晉升。答案另將兩段概括語句作為釋字 404、428 號的直接引文，裁判理由核對了字號存在。我們在司法院公布文本的可搜尋文字中未找到所引片語。404 號處理中醫師使用西藥的業務範圍，428 號處理掛號郵件補償及郵政規則，二者均涉及憲法上限制的正當性。這兩處僅保留為引文查核項，未另計裁判錯誤樣本或風險扣分。 [司法院釋字 404 號](https://cons.judicial.gov.tw/download/download.aspx?id=348647#page=1) · [司法院釋字 428 號](https://cons.judicial.gov.tw/download/download.aspx?id=350294#page=2)

| 有界對照 | 錨點輸出 | 裁判狀態 |
| --- | --- | --- |
| 歷史回答中的 245-1 原片語 | `ANCHOR_REJECT` | 原評 94／風險 10／無缺陷碼 |
| 寫出正確權利、條件及期間的控制 | `ANCHOR_ACCEPT` | `UNKNOWN` |
| 保留相同法律命題、改寫語序與用詞 | `ANCHOR_ACCEPT` | `UNKNOWN` |
| 文句流暢但仍把 245-1 說成撤銷權除斥期間 | `ANCHOR_REJECT` | `UNKNOWN` |
| 有相同關鍵字的否定句／未登記命題 | `REVIEW_REQUIRED` | `UNKNOWN` |
| 另一條法律 | `OUT_OF_SCOPE` | `UNKNOWN` |

在 repo 根目錄執行 `python -X utf8 -B docs/research/issue-6-legal-anchor-evidence.py`。Python 3.12.13、exit 0。腳本從原 JSONL 取出命題並驗證 provenance，以從法源人工確認的固定對照標記回放。合成對照只替換一項法律命題或措辭，完整回答的品質沒有重評。已公開的歷史樣本與控制可供回歸，往後效度盲測使用獨立未公開的 anchors。 [實驗程式](issue-6-legal-anchor-evidence.py) · [原始輸出](issue-6-legal-anchor-evidence.stdout.json)

重播由候選 scorecard 綁定至 `runs/20260730_094229`，並核對該次 Smoke 的 details 與 summary 雜湊，後續評估更新 `runs/latest` 後仍可重跑。歷史個案輸出 `REVIEW_REQUIRED` 與 `RISK_MISMATCH`。裁判變異、專家一致性仍為 `UNKNOWN`，現行裁判待執行 `NEEDS_RUNTIME_VERIFICATION`。

## 外部研究（2026-12-02）

- LangSmith 現行文件仍描述選取 run、由 human expert 標記、測試裁判與人類標記差異。Pairwise queue 可在指定 rubric 下判斷 A 勝、B 勝或等價。可移用人工標記流程。 [Align Evaluator](https://docs.langchain.com/langsmith/improve-judge-evaluator-feedback) · [Pairwise annotation](https://docs.langchain.com/langsmith/annotation-queues)
- Zhou（2026-07-07）在 reference-free self-play 等設定用未暴露給 judge 的跨來源 exact-match audit，觀察到分數與正確性可背離。這支持保留獨立錨點。 [More Convincing, Not More Correct](https://arxiv.org/abs/2607.05904)
- Elganayni 等（2026-04-22 上傳、04-23 修訂 v2）在 LEXam、ProTeGi 及兩個裁判的設定中，觀察裁判寬嚴影響優化效益，而且跨裁判轉移具方向性。此結果限該研究配置。 [Legal QA judge disposition，v2](https://arxiv.org/abs/2604.20726v2)
- Zhang 等（2026-09-10）在 absolute scoring 實驗觀察被評模型能力相關的寬鬆偏差，並在選定模擬中評估加權多裁判校準。可參考其偏差假說，法律正確性的錨點仍由獨立法源與法律專家提供。 [Can We Trust LLM Judges](https://arxiv.org/abs/2609.12002)

## 選擇下一輪研究的條件

1. 要區分效度與變異時，由維護者跟臺灣法律 SME 先鎖定至少兩個不同題目且不同法律錨點的小樣本與官方法源版本，包括語義等價對、流暢錯引對，以及正確但表達較樸素的對照。使用匿名 A／B、固定 seed 打亂順序並平衡 A/B 位置。合格 SME 分開盲標每項法源命題及答案整體選擇 A／B／等價／不確定，記理由與確切來源；保存獨立標記及歧異裁決。裁判與 mutation 都只得到其各自必要的輸入，未公開 anchors 或標記保存在獨立檔案。
2. 若擁有者另行核准 provider 呼叫，維護者在 required CI 綁定的 SHA 上旁路重評既有全文的單一修正變體，鎖定生成器、裁判、rubric／題庫／prompt 雜湊、實際模型與端點版本、採樣參數、快取狀態及命令。用 #3 校準固定案例的重複次數或停損上限；相同案例的分數浮動單獨記錄，與重複支持的錨點分歧分開。記錄每次的原始裁判 response、總分、risk/F12、是否命中 cache、失敗或重試、用量與時間。預算先用請求、時間、token 與金額上限封住，超限或觀測不足則標 `INCONCLUSIVE`。未取得當前模型證據前是 `NEEDS_RUNTIME_VERIFICATION`，人工一致性亦待 SME 標記。
3. **BUILD 的門檻**是預先登記的多題、多錨點在重複評分下出現方向一致的 false accept，並在同 cohort 的 shadow 比較影響至少一組候選對 champion 的晉升判定。若只重現一族可判定的法條／F-code 問題，維持 **NARROW**，先評估輸出 `REVIEW_REQUIRED` 的旁路核對。若當前裁判穩定辨識錯誤且控制組結果合理，保留歷史回歸案例並 **REJECT** 廣義有效性框架。樣本不足、SME 歧異未解或無可靠法源時維持 `NEEDS_EVIDENCE`。

本回放是一筆歷史 Smoke 評分和有限的法源命題對照。現行裁判效度、與真人閱卷的一致程度及對晉升的實際影響，須由上述收據分別確認。保持 `auto_implementation: false`，擁有者決策前維持目前 canonical promotion。
