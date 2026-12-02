import json
import runpy
from pathlib import Path

import pytest


ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "docs/research/issue-6-legal-anchor-evidence.py"


def test_legal_anchor_replays_fixed_smoke_run_and_reports_risk_mismatch(capsys, monkeypatch):
    main = runpy.run_path(str(SCRIPT))["main"]
    read = main.__globals__["read"]

    def read_fixed_artifact(path):
        if Path(path).parts[:2] == ("runs", "latest"):
            raise AssertionError("the live alias may point to an unrelated evaluation")
        return read(path)

    monkeypatch.setitem(main.__globals__, "read", read_fixed_artifact)
    main()
    result = json.loads(capsys.readouterr().out)

    assert result["archived_row"]["bound_smoke_run"] == "runs/20260730_094229"
    assert result["archived_row"]["scorecard_status"] == "rejected_smoke"
    assert result["independent_claim_cases"]["archived_claim"]["anchor_label"] == "ANCHOR_REJECT"
    assert result["review"] == {
        "decision": "REVIEW_REQUIRED",
        "reason": "RISK_MISMATCH",
        "scope": "ARCHIVED_SMOKE_ROW",
        "runtime_verification": "NEEDS_RUNTIME_VERIFICATION",
        "sme_agreement": "UNKNOWN",
    }
    assert result["judge_variance"] == "UNKNOWN"


def test_legal_anchor_rejects_changed_smoke_artifacts(monkeypatch):
    main = runpy.run_path(str(SCRIPT))["main"]
    read = main.__globals__["read"]

    def read_modified_details(path):
        text = read(path)
        if path == "runs/20260730_094229/details.jsonl":
            return text + "\n"
        return text

    monkeypatch.setitem(main.__globals__, "read", read_modified_details)
    with pytest.raises(ValueError, match="archived Smoke evidence does not match"):
        main()
