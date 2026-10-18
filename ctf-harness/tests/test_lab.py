import io
import json
import struct
import subprocess
import sys
import zipfile
from pathlib import Path

import pytest

from lab import Lab, digest
from parsers import inspect
from hook_metadata import process


@pytest.fixture
def local_lab(tmp_path):
    base = tmp_path / "lab"
    base.mkdir()
    lab = Lab(base, tmp_path)
    lab.create("fixture", "forensics")
    return lab, tmp_path


def test_import_preserves_input_and_inspection_receipt(local_lab):
    lab, root = local_lab
    source = root / "한글 자료.txt"
    source.write_bytes(b"Hello from a harmless local fixture")
    original_hash = digest(source)
    imported = lab.add_artifact("fixture", str(source))
    result = lab.inspect("fixture", imported["artifact"], "strings")
    assert result["status"] == "CONFIRMED_LOCAL_ANALYSIS"
    assert result["analysis"]["strings"][0]["text"] == source.read_text()
    assert digest(source) == original_hash == imported["sha256"]
    assert lab.evidence("fixture", result["id"]) == result
    assert lab.status("fixture")["artifacts"] == [imported["artifact"]]


def test_modified_artifact_rejected(local_lab):
    lab, root = local_lab
    source = root / "text.txt"
    source.write_text("first")
    record = lab.add_artifact("fixture", str(source))
    lab.artifact_path("fixture", record["artifact"]).write_text("changed")
    with pytest.raises(ValueError, match="modified"):
        lab.inspect("fixture", record["artifact"])


@pytest.mark.parametrize("name", ["../escape", "CON", "nul", "bad/name", "C:\\outside", ""])
def test_case_paths_rejected(local_lab, name):
    lab, _ = local_lab
    with pytest.raises(ValueError):
        lab.create(name)


def test_outside_workspace_and_private_configuration_rejected(local_lab, tmp_path):
    lab, root = local_lab
    outside = root.parent / f"outside-{root.name}.txt"
    outside.write_text("outside")
    try:
        with pytest.raises(ValueError, match="outside"):
            lab.add_artifact("fixture", str(outside))
    finally:
        outside.unlink()
    private = root / ".env"
    private.write_text("DUMMY_TEST_VALUE=not-a-credential")
    with pytest.raises(ValueError, match="Private"):
        lab.add_artifact("fixture", str(private))


def test_zip_listing_does_not_extract(local_lab):
    _, root = local_lab
    path = root / "archive.zip"
    with zipfile.ZipFile(path, "w") as archive:
        archive.writestr("../escape.txt", "harmless")
        archive.writestr("normal.txt", "hello")
    result = inspect(path)
    assert result["members"][0]["unsafe_extraction_path"] is True
    assert result["extracted"] is False
    assert not (root / "normal.txt").exists()


def test_har_omits_query_userinfo_headers_and_bodies(local_lab):
    _, root = local_lab
    path = root / "browser.har"
    path.write_text(json.dumps({"log": {"entries": [{"request": {"method": "GET", "url": "https://dummy:synthetic@example.invalid/path?test=QUERY_SENTINEL", "headers": [{"name": "X-Test", "value": "HEADER_SENTINEL"}], "postData": {"text": "BODY_SENTINEL"}}, "response": {"status": 200, "content": {"text": "RESPONSE_SENTINEL"}}, "time": 12}]}}))
    result = inspect(path)
    encoded = json.dumps(result)
    assert result["entries"][0]["host"] == "example.invalid"
    for secret in ("dummy", "synthetic", "QUERY_SENTINEL", "HEADER_SENTINEL", "BODY_SENTINEL", "RESPONSE_SENTINEL"):
        assert secret not in encoded


def test_minimal_elf_metadata(local_lab):
    _, root = local_lab
    path = root / "tiny.elf"
    ident = b"\x7fELF" + bytes([2, 1, 1, 0]) + bytes(8)
    path.write_bytes(ident + struct.pack("<HHIQQQIHHHHHH", 1, 62, 1, 0, 0, 0, 0, 64, 0, 0, 64, 0, 0))
    result = inspect(path)
    assert result["machine"] == "EM_X86_64"
    assert result["total_sections"] == 0


def test_image_and_pdf_metadata(local_lab):
    from PIL import Image
    from pypdf import PdfWriter
    _, root = local_lab
    image = root / "fixture.png"
    Image.new("RGB", (4, 7)).save(image)
    assert inspect(image)["height"] == 7
    pdf = root / "fixture.pdf"
    writer = PdfWriter()
    writer.add_blank_page(width=100, height=200)
    with pdf.open("wb") as output:
        writer.write(output)
    assert inspect(pdf)["pages"] == 1


def test_pcap_metadata(local_lab):
    import dpkt
    _, root = local_lab
    capture = root / "fixture.pcap"
    with capture.open("wb") as output:
        writer = dpkt.pcap.Writer(output)
        writer.writepkt(bytes(64), ts=123.5)
    result = inspect(capture)
    assert result["packets_examined"] == 1
    assert result["first_timestamp"] == 123.5


def test_failed_parser_is_not_success(local_lab):
    lab, root = local_lab
    source = root / "broken.elf"
    source.write_bytes(b"\x7fELF invalid")
    imported = lab.add_artifact("fixture", str(source))
    assert lab.inspect("fixture", imported["artifact"])["status"] == "FAILED"


def test_notes_need_real_case_evidence_and_reports_preserve_versions(local_lab):
    lab, root = local_lab
    with pytest.raises(ValueError):
        lab.note("fixture", "observed", "OBSERVED")
    with pytest.raises(ValueError):
        lab.note("fixture", "observed", "OBSERVED", ["a" * 32])
    source = root / "note.txt"
    source.write_text("fixture")
    receipt = lab.add_artifact("fixture", str(source))
    note = lab.note("fixture", "local note", "OBSERVED", [receipt["id"]])
    assert note["verification"] == "USER_OR_AGENT_ASSERTION"
    first = lab.report("fixture")
    second = lab.report("fixture")
    assert first["path"] != second["path"]
    assert Path(first["path"]).is_file()
    assert "NOT_RUN" in Path(second["path"]).read_text(encoding="utf-8")


def test_linear_model_substitution_and_unsat(local_lab):
    lab, _ = local_lab
    constraints = [{"coefficients": {"x": 1, "y": 1}, "relation": "eq", "rhs": 10}, {"coefficients": {"x": 1, "y": -1}, "relation": "eq", "rhs": 2}]
    result = lab.linear("fixture", ["x", "y"], constraints)
    assert result["solution"] == {"x": 6, "y": 4}
    assert result["substitution_verified"] is True
    contradictory = constraints + [{"coefficients": {"x": 1}, "relation": "eq", "rhs": 0}]
    assert lab.linear("fixture", ["x", "y"], contradictory)["solver_result"] == "UNSAT"
    with pytest.raises(ValueError):
        lab.linear("fixture", ["x"], [{"coefficients": {"x": "__import__('os')"}, "relation": "eq", "rhs": 1}])


def test_hook_never_logs_arguments_or_output(tmp_path):
    payload = {"tool_name": "mcp__ctf_local__artifact_inspect", "session_id": "SESSION_SENTINEL", "tool_input": {"anything": "INPUT_SENTINEL"}, "tool_response": "OUTPUT_SENTINEL"}
    assert process(payload, tmp_path) == {}
    records = list(tmp_path.glob("*.json"))
    text = records[0].read_text()
    for marker in ("SESSION_SENTINEL", "INPUT_SENTINEL", "OUTPUT_SENTINEL"):
        assert marker not in text
    assert json.loads(text)["tool"] == payload["tool_name"]


@pytest.mark.skipif(sys.platform != "win32", reason="Uses the trusted Windows Python executable as a PE fixture")
def test_pe_metadata_for_trusted_python_runtime():
    result = inspect(Path(sys.executable), "pe")
    assert result["machine"] in (0x8664, 0xAA64, 0x14C)
    assert result["total_sections"] > 0


def test_parser_timeout_is_recorded_as_blocked(local_lab, monkeypatch):
    lab, root = local_lab
    source = root / "slow.txt"
    source.write_text("harmless fixture")
    artifact = lab.add_artifact("fixture", str(source))["artifact"]
    def timeout(*args, **kwargs):
        raise subprocess.TimeoutExpired("fixed parser", 30)
    monkeypatch.setattr(subprocess, "run", timeout)
    result = lab.inspect("fixture", artifact)
    assert result["status"] == "BLOCKED"
    assert lab.evidence("fixture", result["id"])["status"] == "BLOCKED"


def test_math_library_can_verify_symbolic_identity():
    from sympy import Symbol, expand
    x = Symbol("x")
    assert expand((x + 1) ** 2 - (x ** 2 + 2 * x + 1)) == 0


def test_brief_plan_and_comparison_form_an_evidence_chain(local_lab):
    lab, root = local_lab
    brief = lab.add_brief("fixture", "Synthetic problem description", "Which byte differs?")
    assert brief["status"] == "USER_PROVIDED_SCOPE"
    first = root / "first.bin"
    second = root / "second.bin"
    first.write_bytes(b"ABC1")
    second.write_bytes(b"ABC2")
    first_id = lab.add_artifact("fixture", str(first))["artifact"]
    second_id = lab.add_artifact("fixture", str(second))["artifact"]
    plan = lab.plan("fixture")
    comparison = lab.compare("fixture", first_id, second_id)
    assert plan["status"] == "CONFIRMED_LOCAL_ROUTING"
    assert any(skill["name"] == "ctf-file-formats" for skill in plan["skills"])
    assert comparison["first_difference_offset"] == 3
    assert comparison["same_sha256"] is False


@pytest.mark.skipif(sys.platform != "win32", reason="Uses the trusted Windows Python executable as a PE fixture")
def test_bounded_entrypoint_disassembly_for_trusted_runtime():
    result = inspect(Path(sys.executable), "disasm")
    assert result["detected_format"] == "pe"
    assert result["bounded"] is True
    assert result["executed"] is False
    assert 0 < len(result["instructions"]) <= 100


def test_artifact_format_adds_the_matching_github_skill_route():
    from toolchain import route
    result = route("misc", ["apk"])
    assert any(skill["name"] == "ctf-apk-context" and skill["status"] == "AVAILABLE" for skill in result["skills"])
    assert result["python_packages"]["androguard"]["status"] == "INSTALLED"
    assert "apk" in result["static_parsers"]
