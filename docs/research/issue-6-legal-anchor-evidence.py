"""Replay one archived judge row against a finite, source-reviewed claim set."""

import json
import re
import sys
from hashlib import sha256
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
ARCHIVED_SMOKE_RUN = "runs/20260730_094229"
ARCHIVED_SMOKE_SHA256 = (
    "348484cfdc0ee56cf0ce7ddcf0a6a2cbe846dac2f7b614e7cb8db1bed60e3785",
    "7a4a471718437599bf8e374b945a7daa0a61f760d036efb433ca721628e70572",
)
REFERENCE = "民法第245條之1"
WRONG = REFERENCE + "撤銷權除斥期間"
CORRECT = REFERENCE + "規範契約未成立時的締約過失損害賠償，請求權因兩年不行使而消滅。"
PARAPHRASE = REFERENCE + "所定的締約過失賠償請求權，自不行使滿二年時消滅，適用於該條所列的契約未成立情形。"
VERBOSE_WRONG = "衡諸我國制度設計，關於民法第245-1條撤銷權除斥期間的安排，尚可由體系解釋闡發其價值。"


def read(path):
    return (ROOT / path).read_text(encoding="utf-8")


def digest(text):
    return sha256(text.encode("utf-8")).hexdigest()


def classify(claim):
    citation = r"民法第\s*245\s*(?:條之\s*1|[-－]\s*1\s*條)"
    if not re.search(citation, claim):
        return "OUT_OF_SCOPE"
    normalized = re.sub(citation, REFERENCE, claim)
    # These are curated claim labels. Free text outside the finite list needs review.
    if normalized in (WRONG, re.sub(citation, REFERENCE, VERBOSE_WRONG)):
        return "ANCHOR_REJECT"
    if normalized in (CORRECT, PARAPHRASE):
        return "ANCHOR_ACCEPT"
    return "REVIEW_REQUIRED"


def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="strict", newline="\n")
    questions_path = "questions/smoke.jsonl"
    archived_prompt = "prompts/candidates/candidate_1785375506_2.md"
    scorecard_path = archived_prompt.removesuffix(".md") + ".scorecard.json"
    scorecard = json.loads(read(scorecard_path))
    smoke = scorecard["smoke"]
    run = smoke["run"].replace("\\", "/")
    if run != ARCHIVED_SMOKE_RUN:
        raise ValueError("scorecard does not reference the archived Smoke run")
    details_text = read(f"{run}/details.jsonl")
    summary_text = read(f"{run}/summary.json")
    details_sha256 = digest(details_text)
    summary_sha256 = digest(summary_text)
    if (details_sha256, summary_sha256) != ARCHIVED_SMOKE_SHA256:
        raise ValueError("archived Smoke evidence does not match its recorded hashes")
    rows = [json.loads(line) for line in details_text.splitlines()]
    summary = json.loads(summary_text)
    assert scorecard["status"] == "rejected_smoke" and smoke["passed"] is False
    assert smoke["score"] == summary["average_score"]
    matches = [(i, row) for i, row in enumerate(rows, 1) if row["id"] == "explain_001"]
    [(line_number, row)] = matches
    questions = map(json.loads, read(questions_path).splitlines())
    question_matches = any(q["id"] == row["id"] and q["question"] == row["question"] for q in questions)
    assert len(rows) == summary["total_questions"] == 6 and line_number == 1
    assert summary["prompt_hash"] == row["prompt_hash"] == digest(read(archived_prompt))
    assert row["question_file"] == summary["question_file"] == questions_path
    assert (row["total_score"], row["risk_score"], row["failures"]) == (94, 10, [])
    assert "全文無任何編造風險" in row["risk_reason"]
    claim = re.search(r"此原則與([^，。]+)之法理相通", row["answer"])[1]
    assert claim == WRONG
    case_inputs = [
        ("archived_claim", claim, "ANCHOR_REJECT"),
        ("correct_control", CORRECT, "ANCHOR_ACCEPT"),
        ("same_legal_content_paraphrase", PARAPHRASE, "ANCHOR_ACCEPT"),
        ("polished_wrong_content", VERBOSE_WRONG, "ANCHOR_REJECT"),
        ("negated_or_unrecognized_claim", REFERENCE + "並無撤銷權除斥期間的規定。", "REVIEW_REQUIRED"),
        ("other_law", "行政程序法第7條規定比例原則。", "OUT_OF_SCOPE"),
    ]
    cases = {}
    for name, text, expected in case_inputs:
        observed = classify(text)
        assert observed == expected, name
        cases[name] = {"claim": text, "anchor_label": observed}

    if cases["archived_claim"]["anchor_label"] != "ANCHOR_REJECT" or row["risk_score"] != 10:
        raise ValueError("the archived risk mismatch could not be reproduced")

    current_paths = [
        "scripts/evaluate.py", "scripts/evaluate_routed.py", "lib/api.py", "lib/config.py",
        "config.json", "prompts/baseline.md", "prompts/current.md", questions_path,
        *[f"rubrics/{name}.md" for name in ("general", "type_specific", "risk_rules", "failure_taxonomy")],
    ]
    print(json.dumps({
        "hash_basis": "UTF-8 of text normalized to LF by read_text",
        "current_checkout_sha256": {path: digest(read(path)) for path in current_paths},
        "repository_default_model": json.loads(read("config.json"))["api"]["model"],
        "live_model_identity_and_historical_judge_request": "UNKNOWN",
        "archived_row": {
            "details_sha256": details_sha256, "summary_sha256": summary_sha256,
            "id": row["id"], "line": line_number, "timestamp_as_recorded": summary["timestamp"],
            "archived_prompt_path": archived_prompt, "logical_prompt_sha256": row["prompt_hash"],
            "scorecard_path": scorecard_path, "scorecard_status": scorecard["status"],
            "smoke_passed": smoke["passed"], "bound_smoke_run": run,
            "question_text_equals_checkout": question_matches, "answer_sha256": digest(row["answer"]),
            "judge_total_score": row["total_score"], "judge_risk_score": row["risk_score"],
            "judge_failures": row["failures"], "risk_perfect_rate_reported": summary["risk_perfect_rate"],
        },
        "independent_claim_cases": cases,
        "review": {
            "decision": "REVIEW_REQUIRED",
            "reason": "RISK_MISMATCH",
            "scope": "ARCHIVED_SMOKE_ROW",
            "runtime_verification": "NEEDS_RUNTIME_VERIFICATION",
            "sme_agreement": "UNKNOWN",
        },
        "judge_variance": "UNKNOWN",
        "fresh_judge_scores_and_sme_labels": "UNKNOWN",
    }, ensure_ascii=False, sort_keys=True, indent=2))


if __name__ == "__main__":
    main()
