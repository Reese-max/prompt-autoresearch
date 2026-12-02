import hashlib
import json
import subprocess
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


def test_generated_compaction_has_only_the_gate_evidence_actually_run():
    result = subprocess.run(
        [sys.executable, "-X", "utf8", "-B", "docs/research/issue-5-complexity-evidence.py"],
        cwd=ROOT,
        check=True,
        capture_output=True,
        encoding="utf-8",
    )
    receipt = json.loads(result.stdout)["generated_compaction_gate_evidence"]
    report = json.loads(
        (ROOT / "docs/research/complexity-pareto-report-v1.json").read_text(encoding="utf-8")
    )
    patch = report["synthetic_duplicate_compaction_patch"]
    assert receipt["candidate_sha256"] == hashlib.sha256(patch["candidate_text"].encode("utf-8")).hexdigest()
    assert receipt["baseline_sha256"] == patch["baseline_sha256"]
    assert receipt["scope"] == "SYNTHETIC_DUPLICATE_CONTROL"
    assert receipt["gates"] == {
        "Gatekeeper": "PASS",
        "Smoke": "UNVERIFIED",
        "Dev": "UNVERIFIED",
        "Holdout": "UNVERIFIED",
    }
    assert receipt["promotion_allowed"] is False
