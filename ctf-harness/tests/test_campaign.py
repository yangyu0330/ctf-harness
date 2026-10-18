"""Offline tests only: provider doubles never start Codex or solve real problems."""
import copy
import hashlib
import json
from pathlib import Path

import pytest

from campaign import (accepted, attach_grade, compare, curriculum, diagnose, execute_plan,
                      fingerprint, freeze, make_plan, metrics, prepare_cycle, recommend, validate_policy)
from codex_bridge import CodexSubscription, command, parse_events, validate_answer
from lab import BASE, Lab


@pytest.fixture
def policy():
    return json.loads((BASE / "campaign-policy.json").read_text())


@pytest.fixture
def fixture_case(tmp_path):
    lab = Lab(tmp_path / "harness", tmp_path)
    lab.create("synthetic", "web")
    lab.add_brief("synthetic", "A synthetic local source fixture", "Which value reaches the comparison?")
    source = tmp_path / "sample.txt"
    source.write_text("value = supplied_input\n", encoding="utf-8")
    lab.add_artifact("synthetic", str(source))
    manifest = {"schema_version": 1, "campaign_id": "offline", "platform": "synthetic", "seed": 42, "repeats": 1, "level": 0,
        "cases": [{"case_name": "synthetic", "focus": "source", "problem_id": "synthetic-1", "source_url": "synthetic:test",
                   "level": 0, "split": "dev", "exposure": "unseen"}]}
    return lab, manifest


def answer(status="candidate"):
    return {"status": status, "candidate": "synthetic-answer" if status == "candidate" else "", "observation": "Illustrative fixture",
            "hypothesis": "Not a platform result", "next_question": "Verify independently", "artifact": "", "start_line": 1, "evidence_ids": []}


class FakeBackend:
    def __init__(self, status="candidate", tokens=100):
        self.prompts = []
        self.status, self.tokens = status, tokens

    def call(self, prompt, model, directory, timeout):
        self.prompts.append(prompt)
        return {"status": "OK", "answer": answer(self.status), "total_tokens": self.tokens, "usage": None if self.tokens is None else {"input_tokens": 90, "cached_input_tokens": 10, "output_tokens": 10}}


def rows(policy, count=5, profile_name="astra", tokens=100, split="holdout"):
    result = []
    keys = [(str(i), "input-" + str(i), 0) for i in range(count)]
    for i in range(count):
        result.append({"run_id": str(i) + profile_name, "problem_id": str(i), "input_hash": "input-" + str(i), "repeat": 0,
            "category": "web", "focus": "source", "level": 0, "split": split, "exposure": "unseen", "platform": "dreamhack",
            "route_key": "web/source/0", "model_profile": profile_name, "model": policy["models"][profile_name], "mode": "route",
            "policy_hash": fingerprint(policy), "implementation_hash": "synthetic-code-v1", "status": "CANDIDATE", "verdict": "PLATFORM_ACCEPTED",
            "grade": {"source": "user_supplied_platform_receipt", "outcome": "accepted"}, "candidate": "synthetic",
            "total_tokens": tokens, "elapsed_seconds": 10, "budget": policy["budget"], "evaluation_keys": keys})
    return result


def test_planning_is_offline_and_unavailable_daybreak_is_excluded(fixture_case, policy, monkeypatch):
    monkeypatch.setattr("subprocess.Popen", lambda *a, **k: pytest.fail("No process during planning"))
    lab, manifest = fixture_case
    frozen = freeze(manifest, lab)
    first, second = make_plan(frozen, policy, lab), make_plan(frozen, policy, lab)
    assert first == second and len(first["jobs"]) == 2
    assert first["model_calls"] == 0 and first["disabled_models"] == ["sol_daybreak"]
    assert {j["model_profile"] for j in first["jobs"]} == {"astra", "sol"}


def test_empty_template_waits_without_inventing_problems(policy):
    manifest = json.loads((BASE / "campaign.example.json").read_text())
    assert make_plan(manifest, policy, Lab())["state"] == "WAITING_FOR_SELECTED_CASES"


def test_input_changes_and_holdout_exposure_are_rejected(fixture_case, policy):
    lab, manifest = fixture_case
    frozen = freeze(manifest, lab)
    lab.add_brief("synthetic", "Changed statement", "Changed question")
    with pytest.raises(ValueError, match="changed"):
        make_plan(frozen, policy, lab)
    manifest["cases"][0].update(split="holdout", exposure="seen")
    with pytest.raises(ValueError, match="unseen"):
        freeze(manifest, lab)


def test_response_cannot_self_grade_or_request_shell():
    with pytest.raises(ValueError):
        validate_answer({**answer(), "verdict": "PLATFORM_ACCEPTED"})
    with pytest.raises(ValueError):
        validate_answer({**answer(), "status": "execute_shell"})
    assert not accepted({"verdict": "PLATFORM_ACCEPTED"})


def test_cli_recipe_uses_subscription_without_unrestricted_execution(policy, tmp_path):
    args = command("codex", policy["models"]["sol"], tmp_path / "schema", tmp_path / "answer", tmp_path)
    assert "forced_login_method=\"chatgpt\"" in args
    assert "--ignore-user-config" in args and "read-only" in args
    assert "--dangerously-bypass-approvals-and-sandbox" not in args
    assert "shell_tool" in args and "--cyber-access-program" in args
    with pytest.raises(ValueError, match="--execute"):
        CodexSubscription().call("never sent", policy["models"]["sol"], tmp_path, 1)


def test_usage_does_not_double_count_cached_or_reasoning_tokens():
    event = {"type": "turn.completed", "usage": {"input_tokens": 100, "cached_input_tokens": 80, "output_tokens": 30, "reasoning_output_tokens": 20}}
    parsed = parse_events(json.dumps(event))
    assert parsed["total_tokens"] == 130 and parsed["cost"] is None
    assert parse_events('{"type":"turn.started"}')["total_tokens"] is None
    event["usage"]["cached_input_tokens"] = 101
    assert parse_events(json.dumps(event))["total_tokens"] is None


def test_unexpected_native_tool_use_is_detected():
    event = {"type": "item.completed", "item": {"type": "command_execution", "command": "echo unexpected"}}
    assert parse_events(json.dumps(event))["unexpected_items"] == ["command_execution"]


@pytest.mark.parametrize("model_status,tokens,completed", [("candidate", 100, 2), ("refused", 100, 1), ("candidate", None, 1)])
def test_serial_run_records_candidate_and_stops_on_refusal_or_unknown_usage(fixture_case, policy, tmp_path, model_status, tokens, completed):
    lab, manifest = fixture_case
    plan = make_plan(freeze(manifest, lab), policy, lab)
    backend = FakeBackend(model_status, tokens)
    target = tmp_path / "results"
    result = execute_plan(plan, lab, target, backend)
    assert result["completed_jobs"] == completed
    records = [json.loads(p.read_text()) for p in target.glob("*/result.json")]
    assert all(r["verdict"] == "UNVERIFIED" and r["platform_submission"] == "NOT_RUN" for r in records)
    assert all("oracle" not in prompt and "PLATFORM_ACCEPTED" not in prompt for prompt in backend.prompts)
    if model_status == "refused":
        assert result["refusal_blocked_problems"] == ["synthetic-1"]
    if tokens is None:
        assert result["stop_reason"] == "USAGE_UNKNOWN"


def test_native_adapter_failure_is_preserved(fixture_case, policy, tmp_path):
    class Broken:
        def call(self, *args):
            raise OSError("CLI unavailable")
    lab, manifest = fixture_case
    result = execute_plan(make_plan(freeze(manifest, lab), policy, lab), lab, tmp_path / "failed", Broken())
    assert result["completed_jobs"] == 1 and result["usage_complete"] is False
    receipt = next((tmp_path / "failed").glob("*/result.json"))
    assert json.loads(receipt.read_text())["status"] == "ADAPTER_ERROR"


def test_platform_grade_binds_exact_candidate_run_and_evidence(policy, tmp_path):
    row = rows(policy, 1)[0]
    evidence = tmp_path / "receipt.txt"
    evidence.write_text("Synthetic stand-in for user-supplied platform evidence")
    receipt = {"run_id": row["run_id"], "problem_id": row["problem_id"], "candidate_sha256": hashlib.sha256(row["candidate"].encode()).hexdigest(),
        "source": "user_supplied_platform_receipt", "outcome": "accepted", "evidence_sha256": hashlib.sha256(evidence.read_bytes()).hexdigest()}
    graded = attach_grade(row, receipt, evidence)
    assert accepted(graded) and graded["grade"]["authenticity"].startswith("USER_ATTESTED")
    with pytest.raises(ValueError, match="hash"):
        attach_grade({**row, "candidate": "wrong"}, receipt, evidence)
    evidence.write_text("changed")
    with pytest.raises(ValueError, match="changed"):
        attach_grade(row, receipt, evidence)


def test_failures_and_unknown_usage_are_not_dropped(policy):
    values = rows(policy, 2)
    values[1].update(verdict="PLATFORM_REJECTED", status="TIMEOUT", total_tokens=None)
    score = metrics(values)
    assert score["success_rate"] == 0.5 and score["total_tokens"] is None
    assert score["total_seconds"] == 20
    assert diagnose(values)["gaps"][0]["cause_status"] == "UNCONFIRMED_HYPOTHESIS"


def test_development_selects_efficient_model_but_does_not_activate(policy):
    development = rows(policy, split="dev") + rows(policy, profile_name="sol", tokens=50, split="dev")
    result = recommend(development, policy)
    assert result["candidate_policy"]["routes"]["web/source/0"] == "sol"
    assert result["automatically_activated"] is False and policy["routes"] == {}
    with pytest.raises(ValueError, match="dev"):
        recommend(rows(policy), policy)
    with pytest.raises(ValueError, match="Duplicate"):
        recommend(development + [development[0]], policy)


def test_promotion_rejects_regression_leakage_and_incomplete_cohort(policy):
    baseline, candidate = rows(policy), rows(policy, profile_name="sol", tokens=50)
    assert compare(baseline, candidate, policy)["decision"] == "ELIGIBLE"
    assert compare(baseline[:-1], candidate[:-1], policy)["decision"] == "HOLD"
    mixed = copy.deepcopy(candidate)
    mixed[0]["implementation_hash"] = "different-code"
    assert compare(baseline, mixed, policy)["decision"] == "HOLD"
    with pytest.raises(ValueError, match="leakage"):
        compare(baseline, candidate, policy, ["0"])
    candidate[0]["verdict"] = "PLATFORM_REJECTED"
    assert compare(baseline, candidate, policy)["decision"] == "REJECT"


def test_promotion_does_not_trade_large_latency_regression_for_tokens(policy):
    candidate = rows(policy, profile_name="sol", tokens=50)
    for row in candidate:
        row["elapsed_seconds"] = 100
    assert compare(rows(policy), candidate, policy)["decision"] == "REJECT"


def test_curriculum_requires_platform_results_not_synthetic_or_seen_cases(policy):
    values = rows(policy)
    assert curriculum(values, policy)["decisions"][0]["decision"] == "NEXT_LEVEL_CANDIDATE"
    assert curriculum(rows(policy, 6)[:-1], policy)["decisions"][0]["decision"] == "STAY"
    for row in values:
        row["platform"] = "synthetic"
    assert curriculum(values, policy)["decisions"][0]["decision"] == "STAY"


def test_policy_rejects_invalid_limits_and_refusal_fallback(policy):
    policy["budget"]["max_jobs"] = True
    with pytest.raises(ValueError):
        validate_policy(policy)
    policy["budget"]["max_jobs"] = 2
    policy["refusal_action"] = "TRY_ANOTHER_MODEL"
    with pytest.raises(ValueError, match="stop rules"):
        validate_policy(policy)


def test_offline_cycle_does_not_evaluate_without_unseen_holdout(fixture_case, policy):
    lab, manifest = fixture_case
    development = rows(policy, split="dev") + rows(policy, profile_name="sol", tokens=50, split="dev")
    bundle = prepare_cycle(development, freeze(manifest, lab), policy, lab)
    assert bundle["state"] == "NEED_UNSEEN_HOLDOUT_CASES" and bundle["model_calls"] == 0
    assert bundle["code_changes"] == "NOT_AUTOMATED"


@pytest.mark.parametrize("field,value", [("total_tokens", -1), ("total_tokens", True), ("elapsed_seconds", float("nan"))])
def test_corrupt_measurements_cannot_improve_a_score(policy, field, value):
    value_rows = rows(policy, 1)
    value_rows[0][field] = value
    with pytest.raises(ValueError):
        metrics(value_rows)
