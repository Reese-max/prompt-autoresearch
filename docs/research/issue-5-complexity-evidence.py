"""Audit PR #16's replay and the existing R01 boundary without provider calls."""

import json
import sys
from hashlib import sha256
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from research.complexity_pareto import GATES, experiment
from scripts.gatekeeper import run_gatekeeper


def read_json(path):
    return json.loads((ROOT / path).read_text(encoding="utf-8"))


def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="strict", newline="\n")
    replay = experiment(ROOT)
    assert replay == read_json("docs/research/complexity-pareto-report-v1.json")
    assert replay["active"] is False and replay["promotion_allowed"] is False
    manifest = read_json("research/fixtures/complexity-history-v1.json")
    historical_inputs = {entry["role"]: entry["content"] for entry in manifest["artifacts"]}
    prompt = historical_inputs["current_baseline"]
    assert len(prompt) == 438

    def gate(target):
        text = prompt + "字" * (target - len(prompt))
        passed, violations = run_gatekeeper(text)
        return {
            "chars": len(text),
            "passed": passed,
            "r01": [v["rule"] for v in violations if v["rule"].startswith("R01_")],
        }

    boundaries = [gate(n) for n in (550, 551, 700, 701)]
    assert [(row["passed"], row["r01"]) for row in boundaries] == [
        (True, []),
        (True, ["R01_LENGTH_WARNING"]),
        (True, ["R01_LENGTH_WARNING"]),
        (False, ["R01_LENGTH_REJECT"]),
    ]
    ratchet = [gate(len(prompt))]
    while ratchet[-1]["passed"]:
        ratchet.append(gate(ratchet[-1]["chars"] * 109 // 100))

    compaction = replay["synthetic_duplicate_compaction_patch"]
    candidate_text = compaction["candidate_text"]
    candidate_sha256 = sha256(candidate_text.encode("utf-8")).hexdigest()
    if candidate_sha256 != compaction["candidate_sha256"]:
        raise ValueError("generated compaction does not match its receipt")
    passed, violations = run_gatekeeper(candidate_text)
    gates = dict.fromkeys(GATES, "UNVERIFIED")
    gates["Gatekeeper"] = "PASS" if passed else "FAIL"

    historical = replay["historical"]
    failure_counts = json.loads(historical_inputs["dev_summary"])["failure_counts"]
    assert (failure_counts["F04"], failure_counts["F03"], failure_counts["F12"]) == (10, 9, 1)
    print(json.dumps({
        "golden_json_match": True,
        "baseline_logical_sha256": sha256(prompt.encode("utf-8")).hexdigest(),
        "actual_gatekeeper_boundaries": boundaries,
        "synthetic_character_growth_9_percent_floor": ratchet,
        "generated_compaction_gate_evidence": {
            "scope": "SYNTHETIC_DUPLICATE_CONTROL",
            "baseline_sha256": compaction["baseline_sha256"],
            "candidate_sha256": candidate_sha256,
            "gates": gates,
            "gatekeeper_rules": [v["rule"] for v in violations],
            "promotion_allowed": False,
        },
        "synthetic_token_ratchet_endpoints": [
            replay["ratchet"][0]["before_tokens"], replay["ratchet"][-1]["after_tokens"],
        ],
        "historical_decision": historical["decision"],
        "historical_character_delta": historical["characters_delta"],
        "historical_utf8_byte_delta": historical["utf8_bytes_delta"],
        "unbound_promotions_excluded": historical["unbound_promoted_rows_excluded"],
        "historical_dev_failure_counts": failure_counts,
        "controls": {field: replay[field]["decision"] for field in (
            "known_equivalent", "quality_cost_tradeoff", "safety_regression",
            "tokenizer_drift", "unknown_operational_cost",
        )},
    }, ensure_ascii=False, sort_keys=True, indent=2))


if __name__ == "__main__":
    main()
