"""Executable reasoning examples using only small, authored synthetic inputs.

No challenge selection, network access, model calls, or imported program execution.
Results verify the illustrations, not an agent's performance on unseen problems.
"""
from __future__ import annotations

import base64
import copy
import gzip
import hashlib
import io
import json
import math
import platform
import re
import struct
import tempfile
import zlib
from datetime import datetime, timezone
from importlib.metadata import version
from pathlib import Path
from urllib.parse import unquote, urlsplit
from uuid import uuid4

import dpkt
import sympy
import z3

from parsers import inspect as inspect_artifact

BASE = Path(__file__).resolve().parent
ROOT = BASE.parent
SKILL = ROOT / ".agents" / "skills" / "ctf-local-analysis"
EXAMPLES = []


def knowledge_documents():
    return sorted(SKILL.rglob("*.md")) + [
        ROOT / ".agents" / "skills" / "ctf-local-browser" / "SKILL.md",
        ROOT / "AGENTS.md", BASE / "README.md", BASE / "THIRD_PARTY.md",
    ]


def require(condition, message):
    if not condition:
        raise AssertionError(message)


def rejects(function, *args):
    try:
        function(*args)
    except ValueError:
        return True
    return False


def example(identifier, title):
    def register(function):
        EXAMPLES.append((identifier, title, function))
        return function
    return register


@example("E01", "Byte order must agree with an independent record boundary")
def byte_order():
    field = bytes.fromhex("00020000")
    little = struct.unpack("<I", field)[0]
    big = struct.unpack(">I", field)[0]
    body = bytes(512)
    marker = b"NEXT"
    record = field + body + marker
    boundary_matches = [n for n in (little, big) if record[4 + n:4 + n + 4] == marker]
    require((little, big) == (512, 131072), "Unexpected integer interpretation")
    require(boundary_matches == [512], "Independent boundary did not discriminate")
    require(struct.pack("<I", little) == field, "Byte roundtrip failed")
    return {"field_hex": field.hex(), "little": little, "big": big,
            "known_body_length": len(body), "matching_boundary": boundary_matches,
            "limit": "Authored complete record; an incomplete real file needs separate analysis"}


@example("E02", "Reverse the order of a given reversible byte transform")
def reverse_transform():
    def forward(data):
        return bytes(((value ^ 0x2D) + 7) & 255 for value in data)
    encoded = bytes.fromhex("687376")
    recovered = bytes((((value - 7) & 255) ^ 0x2D) for value in encoded)
    wrong_order = bytes(((value ^ 0x2D) - 7) & 255 for value in encoded)
    require(recovered == b"LAB", "Wrong recovered bytes")
    require(forward(recovered) == encoded, "Forward check failed")
    require(forward(wrong_order) != encoded, "Wrong order unexpectedly passed")
    return {"encoded_hex": encoded.hex(), "recovered_hex": recovered.hex(),
            "text": recovered.decode("ascii"), "forward_verified": True,
            "wrong_order_rejected": True, "limit": "The transform is explicitly given"}


@example("E03", "Fixed-width wrap and signed comparison differ from integer arithmetic")
def fixed_width():
    a, b = z3.BitVecVal(250, 8), z3.BitVecVal(10, 8)
    wrapped = z3.simplify(a + b).as_long()
    signed_less = z3.is_true(z3.simplify(a < b))
    unsigned_less = z3.is_true(z3.simplify(z3.ULT(a, b)))
    require(wrapped == 4 and wrapped == ((250 + 10) & 255), "Width check failed")
    require(signed_less and not unsigned_less, "Signedness check failed")
    return {"integer_sum": 250 + 10, "uint8_sum": wrapped,
            "signed_250_bits_less_than_10": signed_less,
            "unsigned_250_less_than_10": unsigned_less}


@example("E04", "No modular inverse does not imply no solution")
def modular_domain():
    inverse = pow(5, -1, 17)
    noninvertible = rejects(pow, 6, -1, 14)
    roots = [x for x in range(14) if (6 * x - 8) % 14 == 0]
    require(inverse == 7 and (5 * inverse) % 17 == 1, "Inverse check failed")
    require(math.gcd(6, 14) == 2 and noninvertible, "Noninvertible case failed")
    require(roots == [6, 13], "Finite domain enumeration disagreed")
    return {"inverse_of_5_mod_17": inverse, "inverse_of_6_mod_14": "DOES_NOT_EXIST",
            "equation": "6*x = 8 mod 14", "domain": "0 <= x < 14", "roots": roots}


@example("E05", "A satisfying model and a unique model are separate results")
def constraint_uniqueness():
    x, y = z3.Ints("example_x example_y")
    constraints = [x >= 0, x <= 10, y >= 0, y <= 10, x + y == 10]
    solver = z3.Solver()
    solver.set(timeout=1000)
    solver.add(*constraints)
    require(solver.check() == z3.sat, "First model missing")
    model = solver.model()
    first = [model.eval(v).as_long() for v in (x, y)]
    solver.add(z3.Or(x != first[0], y != first[1]))
    require(solver.check() == z3.sat, "A different model should exist")
    second = [solver.model().eval(v).as_long() for v in (x, y)]
    require(first != second and sum(first) == sum(second) == 10, "Independent model check failed")
    unique = z3.Solver()
    unique.set(timeout=1000)
    unique.add(*constraints, x - y == 2)
    require(unique.check() == z3.sat, "Constrained model missing")
    answer = [unique.model().eval(v).as_long() for v in (x, y)]
    require(answer == [6, 4] and sum(answer) == 10 and answer[0] - answer[1] == 2,
            "Substitution failed")
    unique.add(z3.Or(x != answer[0], y != answer[1]))
    require(unique.check() == z3.unsat, "Uniqueness check failed")
    return {"underdetermined_models": [first, second], "extra_condition": "x-y=2",
            "unique_model": answer, "second_model_status": "UNSAT",
            "limit": "Uniqueness only within the encoded domain and equations"}


@example("E06", "Squaring an equation can introduce an invalid candidate")
def original_equation():
    x = sympy.Symbol("x", real=True)
    candidates = sorted(sympy.solve(x ** 2 - x - 2, x))
    valid = [value for value in candidates
             if sympy.simplify(sympy.sqrt(value + 2) - value) == 0]
    require(candidates == [-1, 2] and valid == [2], "Original equation check failed")
    return {"original_equation": "sqrt(x+2)=x over the reals",
            "squared_candidates": [int(v) for v in candidates],
            "original_equation_solutions": [int(v) for v in valid]}


@example("E07", "A memory-only section tail has no corresponding raw file byte")
def pe_coordinates():
    section = {"rva": 0x1000, "raw": 0x400, "raw_size": 0x200, "virtual_size": 0x300}
    file_size = 0x600
    def file_offset(rva):
        relative = rva - section["rva"]
        if not 0 <= relative < section["virtual_size"]:
            return None
        offset = section["raw"] + relative
        if relative >= section["raw_size"] or offset >= file_size:
            return None
        return offset
    mapped = file_offset(0x1018)
    tail = file_offset(0x1250)
    require(mapped == 0x418 and tail is None, "Raw versus virtual range check failed")
    require(file_offset(0xFFF) is None and file_offset(0x1300) is None,
            "Outside-section boundary check failed")
    return {"section": {k: hex(v) for k, v in section.items()},
            "rva_0x1018_file_offset": hex(mapped), "rva_0x1250_file_offset": tail,
            "limit": "One authored simple section; not a general PE address resolver"}


@example("E08", "Decode a bounded documented pipeline and verify every layer")
def encoding_pipeline():
    payload = {"kind": "local-demo", "values": [2, 4, 6]}
    original = json.dumps(payload, sort_keys=True, separators=(",", ":")).encode("utf-8")
    packed = gzip.compress(original, mtime=0)
    encoded = base64.b64encode(packed)

    def decode(data):
        if len(data) > 4096:
            raise ValueError("Encoded input exceeds toy example limit")
        try:
            compressed = base64.b64decode(data, validate=True)
        except (ValueError, base64.binascii.Error) as exc:
            raise ValueError("Invalid Base64") from exc
        if not compressed.startswith(b"\x1f\x8b"):
            raise ValueError("Missing gzip header")
        stream = zlib.decompressobj(wbits=31)
        try:
            result = stream.decompress(compressed, 513)
        except zlib.error as exc:
            raise ValueError("Invalid gzip") from exc
        if len(result) > 512 or not stream.eof or stream.unused_data or stream.unconsumed_tail:
            raise ValueError("Oversized, incomplete, or trailing gzip data")
        return result

    decoded = decode(encoded)
    require(decoded == original and json.loads(decoded) == payload, "Layer check failed")
    require(base64.b64encode(gzip.compress(decoded, mtime=0)) == encoded,
            "Same-runtime fixed-mtime byte roundtrip failed")
    require(rejects(decode, b"%%%"), "Invalid Base64 was accepted")
    require(rejects(decode, base64.b64encode(gzip.compress(b"x" * 513, mtime=0))),
            "Output limit was not enforced")
    require(rejects(decode, base64.b64encode(packed[:-3])), "Truncated gzip was accepted")
    require(rejects(decode, base64.b64encode(packed + b"tail")), "Trailing bytes were ignored")
    return {"steps": ["strict Base64", "bounded gzip", "UTF-8 JSON"],
            "decoded": payload, "decoded_bytes": len(decoded),
            "max_decoded_bytes": 512, "roundtrip_verified": True,
            "negative_cases_rejected": ["invalid Base64", "oversize", "truncation", "trailing bytes"]}


@example("E09", "PCAP record order differs from minimum and maximum timestamps")
def capture_time():
    timestamps = [10.0, 9.0, 11.0, 8.0]
    packet = bytes(14)
    with tempfile.TemporaryDirectory(prefix="ctf-knowledge-") as directory:
        path = Path(directory) / "synthetic.pcap"
        with path.open("wb") as output:
            writer = dpkt.pcap.Writer(output)
            for timestamp in timestamps:
                writer.writepkt(packet, ts=timestamp)
        summary = inspect_artifact(path, "pcap")
        actual_times = [float(timestamp) for timestamp, _ in dpkt.pcap.Reader(io.BytesIO(path.read_bytes()))]
    require(summary["packets_examined"] == 4 and not summary["truncated"], "Capture count mismatch")
    require((summary["first_timestamp"], summary["last_timestamp"]) == (10.0, 8.0),
            "Record order meaning changed")
    require((min(actual_times), max(actual_times)) == (8.0, 11.0), "Extent check failed")
    return {"record_timestamps": actual_times, "first": summary["first_timestamp"],
            "last": summary["last_timestamp"], "minimum": min(actual_times),
            "maximum": max(actual_times), "application_reassembly": "NOT_PERFORMED"}


@example("E10", "A metadata-only HAR summary cannot identify an authentication mechanism")
def har_ambiguity():
    entries = []
    for method, path, status in [("GET", "/api/me", 401), ("POST", "/login", 200), ("GET", "/api/me", 200)]:
        entries.append({"request": {"method": method, "url": "https://example.invalid" + path, "headers": []},
                        "response": {"status": status, "headers": [], "content": {"mimeType": "application/json"}},
                        "time": 1})
    cookie_case, other_case = copy.deepcopy(entries), copy.deepcopy(entries)
    # Deliberately empty values: only the header names differ in these synthetic records.
    cookie_case[1]["response"]["headers"] = [{"name": "Set-Cookie", "value": ""}]
    cookie_case[2]["request"]["headers"] = [{"name": "Cookie", "value": ""}]
    other_case[2]["request"]["headers"] = [{"name": "Authorization", "value": ""}]
    with tempfile.TemporaryDirectory(prefix="ctf-knowledge-") as directory:
        summaries = []
        for name, content in [("cookie", cookie_case), ("other", other_case)]:
            path = Path(directory) / (name + ".har")
            path.write_text(json.dumps({"log": {"entries": content}}), encoding="utf-8")
            summaries.append(inspect_artifact(path, "har"))
    require(cookie_case != other_case, "Source artifacts must be distinct")
    require(summaries[0]["entries"] == summaries[1]["entries"], "Summary should omit differing headers")
    require(summaries[0]["sha256"] != summaries[1]["sha256"], "Source hashes should remain distinct")
    return {"same_request_summary": True, "source_hashes_different": True,
            "status_sequence": [row["status"] for row in summaries[0]["entries"]],
            "mechanism_from_summary": "NOT_DETERMINABLE",
            "limit": "Header-name-only authored records; no real authentication or requests"}


@example("E11", "Different timezone strings can denote the same instant")
def timezone_identity():
    local = datetime.fromisoformat("2026-09-14T09:00:00+09:00")
    utc = datetime.fromisoformat("2026-09-14T00:00:00+00:00")
    require(local == utc and local.astimezone(timezone.utc) == utc, "Timezone conversion failed")
    require(local.replace(tzinfo=timezone.utc) != utc, "Relabeling should differ from conversion")
    return {"input": local.isoformat(), "converted_utc": local.astimezone(timezone.utc).isoformat(),
            "same_instant": True, "relabeling_is_conversion": False}


@example("E12", "Integer division direction and operation order change results")
def integer_division():
    numerator, denominator = -5, 2
    quotient = abs(numerator) // abs(denominator)
    toward_zero = -quotient if (numerator < 0) != (denominator < 0) else quotient
    require(toward_zero == -2 and numerator // denominator == -3, "Rounding direction mismatch")
    scale_then_divide = (7 * 3) // 2
    divide_then_scale = (7 // 2) * 3
    require((scale_then_divide, divide_then_scale) == (10, 9), "Operation order mismatch")
    return {"minus_5_div_2_toward_zero": toward_zero, "python_floor_division": numerator // denominator,
            "7_times_3_then_div_2": scale_then_divide, "7_div_2_then_times_3": divide_then_scale,
            "solidity_compiler_execution": "NOT_RUN", "scope": "Small exact integer semantic illustration"}


@example("E13", "Class indices need the supplied semantic label mapping")
def label_mapping():
    classes = ["dog", "cat"]
    probabilities = [[0.1, 0.9], [0.8, 0.2]]
    truth = ["cat", "dog"]
    indices = [max(range(len(row)), key=lambda index: row[index]) for row in probabilities]
    mapped = [classes[index] for index in indices]
    guessed = [sorted(classes)[index] for index in indices]
    correct = sum(actual == expected for actual, expected in zip(mapped, truth))
    wrong = sum(actual == expected for actual, expected in zip(guessed, truth))
    require((correct, wrong) == (2, 0), "Label interpretation check failed")
    return {"provided_class_order": classes, "indices": indices, "mapped_predictions": mapped,
            "correct_with_provided_mapping": correct, "correct_with_guessed_mapping": wrong,
            "sample_count": 2, "model_execution": "NOT_RUN"}


@example("E14", "Split overlap and preprocessing leakage are separate checks")
def split_leakage():
    train = [b"sample-A", b"shared-example"]
    test = [b"shared-example", b"sample-C"]
    fingerprints = lambda rows: {hashlib.sha256(row).hexdigest() for row in rows}
    overlap = fingerprints(train) & fingerprints(test)
    train_values, test_values = [0, 2], [100]
    training_mean = sympy.Rational(sum(train_values), len(train_values))
    all_mean = sympy.Rational(sum(train_values + test_values), len(train_values + test_values))
    require(len(overlap) == 1, "Expected duplicate missing")
    require(training_mean == 1 and all_mean == 34, "Mean comparison failed")
    return {"shared_content_hash_count": len(overlap), "training_only_mean": str(training_mean),
            "all_data_mean": str(all_mean), "meaning": "Fit preprocessing on training data for held-out evaluation",
            "limit": "No model was fitted and no generalization score was measured"}


def check_guide_links():
    documents = knowledge_documents()
    local_links = 0
    for document in documents:
        content = document.read_text(encoding="utf-8")
        for target in re.findall(r"\[[^\]\n]+\]\(([^)\s]+)\)", content):
            parsed = urlsplit(target)
            if parsed.scheme or not parsed.path:
                continue
            resolved = (document.parent / unquote(parsed.path)).resolve()
            require(resolved.is_relative_to(ROOT.resolve()), "Guide link escapes workspace")
            require(resolved.is_file(), "Missing guide link: " + target)
            local_links += 1
    examples_doc = (SKILL / "references" / "worked-examples.md").read_text(encoding="utf-8")
    documented = re.findall(r"^\| (E\d{2}) \|", examples_doc, re.MULTILINE)
    registered = [identifier for identifier, _, _ in EXAMPLES]
    require(documented == registered, "Documented example IDs differ from executable registry")
    return {"status": "PASS", "markdown_documents": len(documents),
            "local_file_links_checked": local_links, "documented_example_ids": documented,
            "limit": "File existence and example inventory; not agent behavior or link-anchor validation"}


def main():
    results = []
    for identifier, title, function in EXAMPLES:
        try:
            results.append({"id": identifier, "title": title, "status": "PASS", "evidence": function()})
        except Exception as exc:
            results.append({"id": identifier, "title": title, "status": "FAIL",
                            "error": type(exc).__name__ + ": " + str(exc)})
    try:
        guide_validation = check_guide_links()
    except Exception as exc:
        guide_validation = {"status": "FAIL", "error": type(exc).__name__ + ": " + str(exc)}
    passed = sum(row["status"] == "PASS" for row in results)
    success = passed == len(results) and guide_validation["status"] == "PASS"
    source_files = knowledge_documents() + [Path(__file__).resolve(), BASE / "parsers.py"]
    record = {
        "checked_at": datetime.now(timezone.utc).isoformat(),
        "status": "CONFIRMED_SYNTHETIC_EXAMPLES" if success else "FAILED",
        "scope": "Authored local reasoning illustrations and guide file links only",
        "passed": passed, "failed": len(results) - passed, "total": len(results),
        "runtime": {"python": platform.python_version(),
                    "packages": {name: version(name) for name in ("sympy", "z3-solver", "dpkt")}},
        "results": results, "guide_validation": guide_validation,
        "source_sha256": {str(path.relative_to(ROOT)).replace("\\", "/"): hashlib.sha256(path.read_bytes()).hexdigest()
                          for path in source_files},
        "agent_use_of_guides": "NOT_EVALUATED", "competition_solve_rate": "NOT_EVALUATED",
        "specialist_tool_integrations": "NOT_TESTED_BY_THIS_RUN", "platform_submission": "NOT_RUN",
    }
    runs = BASE / "runs"
    runs.mkdir(exist_ok=True)
    evidence_file = runs / ("knowledge-examples-" + uuid4().hex[:12] + ".json")
    with evidence_file.open("x", encoding="utf-8") as output:
        output.write(json.dumps(record, ensure_ascii=False, indent=2) + "\n")
    index = {key: record[key] for key in ("checked_at", "status", "scope", "passed", "failed", "total",
                                        "guide_validation", "agent_use_of_guides", "competition_solve_rate")}
    index["evidence_file"] = evidence_file.relative_to(BASE).as_posix()
    (BASE / "knowledge-status.json").write_text(json.dumps(index, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(index, ensure_ascii=True))
    return 0 if success else 1


if __name__ == "__main__":
    raise SystemExit(main())
