"""Contract tests for routing, evidence integrity, replay and workflow boundaries."""
import concurrent.futures
import pytest

from lab import Lab
from profiles import PROFILES, profile
from workflow import Workflow


@pytest.fixture
def setup(tmp_path):
    lab = Lab(tmp_path / "harness", tmp_path)
    lab.create("sample", "웹")
    lab.add_brief("sample", "Synthetic source, no challenge execution", "Which input reaches the comparison?")
    path = tmp_path / "fixture.txt"
    path.write_text("local synthetic fixture", encoding="utf-8")
    imported = lab.add_artifact("sample", str(path))
    return lab, Workflow(lab), imported


def step(workflow, session, revision=0, phase="map", outcome="PROGRESS", evidence=None, action=None, tokens=10):
    return workflow.record("sample", session, revision, phase, action or f"check {revision}",
        "Hypothesis A differs from B", "A yields one marker; B yields none", "Synthetic observation",
        outcome, "Which hypothesis remains?", evidence or [], tokens)


@pytest.mark.parametrize("category", PROFILES)
def test_every_domain_prepares_only_selected_guidance(tmp_path, category):
    lab = Lab(tmp_path / "harness", tmp_path)
    lab.create("sample", category)
    lab.add_brief("sample", "synthetic", "one concrete question")
    result = Workflow(lab).prepare("sample", context_chars=4000)
    assert result["category"] == category
    assert result["context"]["chars"] == len(result["context"]["text"]) <= 4000
    paths = [d["path"] for d in result["context"]["documents"]]
    if category != "forensics":
        assert not any("ctf-disk-context" in p for p in paths)
    if category in {"cloud", "blockchain", "ai", "osint"}:
        assert category.upper() in result["context"]["text"].upper()
        assert result["context"]["documents"][0]["included_chars"] > 0


def test_alias_and_explicit_category_are_not_overridden_by_format():
    from toolchain import route
    assert route("PWN", ["image"])["category"] == "binary"
    assert route("리버싱", ["apk"])["domain_harness"]["focus"] == "apk"
    assert route("포렌식", ["pcap"])["domain_harness"]["load_now"] == ["ctf-local-analysis", "ctf-pcap-context"]
    assert route("web", ["elf"], "auth")["domain_harness"]["focus"] == "auth"
    with pytest.raises(ValueError, match="Unknown web focus"):
        profile("web", "../../anything")


def test_full_local_workflow_replays_without_claiming_platform_success(setup):
    lab, workflow, imported = setup
    started = workflow.prepare("sample")
    session = started["session"]
    for revision, phase in enumerate(("map", "hypothesize", "check", "verify")):
        result = step(workflow, session, revision, phase,
                      "VERIFIED_LOCAL" if phase == "verify" else "PROGRESS", [imported["id"]])
    assert result["status"] == "VERIFIED_LOCAL" and result["revision"] == 4
    assert result["reported_tokens"] == 40 and result["usage_complete"] is True
    assert result["platform_submission"] == "NOT_RUN"
    receipt = lab.evidence("sample", result["recorded_evidence_id"])
    assert receipt["verification"] == "ASSERTION_WITH_REFERENCES_NOT_INDEPENDENT_PROOF"
    count = lab.status("sample")["evidence_count"]
    assert workflow.resume("sample", session)["revision"] == 4
    assert lab.status("sample")["evidence_count"] == count


def test_stale_duplicate_and_skipped_phases_do_not_append(setup):
    lab, workflow, imported = setup
    session = workflow.prepare("sample")["session"]
    with pytest.raises(ValueError, match="phase transition"):
        step(workflow, session, phase="verify", outcome="VERIFIED_LOCAL", evidence=[imported["id"]])
    step(workflow, session, outcome="FAILED", action="identical attempt")
    with pytest.raises(ValueError, match="Stale revision"):
        step(workflow, session, 0)
    with pytest.raises(ValueError, match="Duplicate attempt"):
        step(workflow, session, 1, outcome="FAILED", action="identical attempt")
    assert workflow.resume("sample", session)["revision"] == 1


@pytest.mark.parametrize("limit,token_count,expected_reason", [("max_attempts", 2, "max_attempts"), ("max_tokens", 5, "reported_tokens")])
def test_recorded_budgets_close_the_session(setup, limit, token_count, expected_reason):
    _, workflow, imported = setup
    session = workflow.prepare("sample", **{limit: 1})["session"]
    result = step(workflow, session, evidence=[imported["id"]], tokens=token_count)
    assert result["status"] == "BUDGET_EXHAUSTED" and result["reason"] == expected_reason
    with pytest.raises(ValueError, match="BUDGET_EXHAUSTED"):
        step(workflow, session, 1)


def test_missing_usage_is_unknown_and_stagnation_requires_reassessment(setup):
    _, workflow, _ = setup
    session = workflow.prepare("sample")["session"]
    for revision in range(3):
        result = step(workflow, session, revision, outcome="FAILED", tokens=None)
    assert result["status"] == "REASSESS"
    assert result["usage_complete"] is False
    assert result["attempts_without_usage"] == 3
    assert result["token_budget_status"] == "UNVERIFIED"
    with pytest.raises(ValueError, match="REASSESS"):
        step(workflow, session, 3)


def test_elapsed_limit_is_checked_without_sleeping(setup, monkeypatch):
    import workflow as module
    from datetime import datetime, timedelta, timezone
    _, workflow, _ = setup
    session = workflow.prepare("sample", max_seconds=1)["session"]
    future = datetime.now(timezone.utc) + timedelta(seconds=5)
    class FutureDatetime(datetime):
        @classmethod
        def now(cls, tz=None):
            return future
    monkeypatch.setattr(module, "datetime", FutureDatetime)
    assert workflow.resume("sample", session)["reason"] == "elapsed_seconds"


def test_plan_and_resume_reject_modified_or_added_artifacts(setup):
    lab, workflow, imported = setup
    session = workflow.prepare("sample")["session"]
    path = lab.artifact_path("sample", imported["artifact"])
    original = path.read_bytes()
    path.write_bytes(b"changed")
    with pytest.raises(ValueError, match="modified"):
        lab.plan("sample")
    with pytest.raises(ValueError, match="modified"):
        workflow.resume("sample", session)
    path.write_bytes(original)
    new = lab.workspace / "new.txt"
    new.write_text("new input")
    lab.add_artifact("sample", str(new))
    with pytest.raises(ValueError, match="inputs changed"):
        workflow.resume("sample", session)


def test_evidence_and_problem_brief_are_required(setup, tmp_path):
    lab, workflow, _ = setup
    lab.create("blank", "crypto")
    with pytest.raises(ValueError, match="brief first"):
        workflow.prepare("blank")
    session = workflow.prepare("sample")["session"]
    with pytest.raises(ValueError, match="needs linked"):
        step(workflow, session)
    with pytest.raises(OSError):
        step(workflow, session, evidence=["0" * 32])
    with pytest.raises(ValueError, match="integer"):
        workflow.prepare("sample", max_tokens=True)


def test_concurrent_records_never_fork_the_same_revision(setup):
    _, workflow, imported = setup
    session = workflow.prepare("sample")["session"]
    def worker(index):
        try:
            step(workflow, session, evidence=[imported["id"]], action=f"worker {index}")
            return "accepted"
        except ValueError:
            return "rejected"
    with concurrent.futures.ThreadPoolExecutor(max_workers=2) as pool:
        outcomes = list(pool.map(worker, range(2)))
    assert outcomes.count("accepted") == 1
    assert workflow.resume("sample", session)["revision"] == 1


def test_source_excerpt_retains_lines_caps_output_and_never_imports(setup):
    lab, _, _ = setup
    path = lab.workspace / "source.py"
    path.write_text("raise RuntimeError('must never execute')\n# 한글\nprint('synthetic')\n", encoding="utf-8")
    artifact = lab.add_artifact("sample", str(path))["artifact"]
    result = lab.text_excerpt("sample", artifact, 2, 1)
    assert result["text"] == "2: # 한글" and result["window_truncated"] is True
    assert result["executed"] is False
    assert lab.evidence("sample", result["id"])["sha256"] == artifact[:64]
    path.write_text("x" * 5000, encoding="utf-8")
    artifact = lab.add_artifact("sample", str(path))["artifact"]
    result = lab.text_excerpt("sample", artifact, max_chars=100)
    assert result["chars"] == 100 and result["window_truncated"] is True
    path.write_bytes(b"\xff\x00")
    artifact = lab.add_artifact("sample", str(path))["artifact"]
    with pytest.raises(ValueError, match="not UTF-8"):
        lab.text_excerpt("sample", artifact)
