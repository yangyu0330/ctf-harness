"""Project-local stdio MCP. No generic shell, network or artifact execution tool."""
import asyncio
import logging
from typing import Literal

from mcp.server.fastmcp import FastMCP
from mcp.types import ToolAnnotations
from pydantic import BaseModel

from lab import Lab, doctor

logging.basicConfig(level=logging.WARNING)
mcp = FastMCP("ctf-local", instructions="Analyze imported local challenge artifacts and preserve evidence. Notes are assertions; local results do not prove remote or platform success.")
lab = Lab()
READ = ToolAnnotations(readOnlyHint=True, destructiveHint=False, openWorldHint=False)
WRITE = ToolAnnotations(readOnlyHint=False, destructiveHint=False, openWorldHint=False)


@mcp.tool(annotations=READ)
def environment_status() -> dict:
    """List installed analysis libraries and command availability; no network calls."""
    return doctor()


@mcp.tool(annotations=READ)
def case_list() -> list[dict]:
    """List existing local cases before starting new work."""
    return lab.list_cases()


@mcp.tool(annotations=WRITE)
def case_create(name: str, category: str = "misc") -> dict:
    """Create a case with a blank brief, originals, work, evidence and reports directories."""
    return lab.create(name, category)


@mcp.tool(annotations=READ)
def case_status(name: str) -> dict:
    """Find imported artifact IDs and recent evidence IDs in one case."""
    return lab.status(name)


@mcp.tool(annotations=WRITE)
def case_brief_add(name: str, description: str, question: str) -> dict:
    """Append a scoped problem description and concrete question, preserving a receipt."""
    return lab.add_brief(name, description, question)


@mcp.tool(annotations=WRITE)
def analysis_plan(name: str, focus: str = "auto") -> dict:
    """Route the case to available skills, parsers and optional specialist tools, and save the plan."""
    return lab.plan(name, focus)


@mcp.tool(annotations=WRITE)
def harness_prepare(name: str, focus: str = "auto", max_attempts: int = 12,
                    max_tokens: int = 24000, max_seconds: int = 900, context_chars: int = 8000) -> dict:
    """Start a domain workflow after brief/import. Return selected guidance within a character cap; no LLM call or execution. Usage limits cover caller-reported attempts only."""
    from workflow import Workflow
    return Workflow(lab).prepare(name, focus, max_attempts, max_tokens, max_seconds, context_chars)


@mcp.tool(annotations=WRITE)
def harness_record(name: str, session: str, expected_revision: int, phase: Literal["map", "hypothesize", "check", "verify"],
                   action: str, hypothesis: str, expectation: str, observation: str,
                   outcome: Literal["PROGRESS", "NO_PROGRESS", "FAILED", "BLOCKED", "VERIFIED_LOCAL"],
                   next_question: str, evidence_ids: list[str] | None = None, reported_tokens: int | None = None) -> dict:
    """Append an attempt receipt; reject stale revisions, duplicate checks, invalid transitions or closed budgets. Progress needs evidence. Local verification remains a caller assertion."""
    from workflow import Workflow
    return Workflow(lab).record(name, session, expected_revision, phase, action, hypothesis, expectation,
                                observation, outcome, next_question, evidence_ids, reported_tokens)


@mcp.tool(annotations=READ)
def harness_resume(name: str, session: str) -> dict:
    """Recheck pinned inputs and return bounded selected guidance, recent receipt IDs, reported usage and next question."""
    from workflow import Workflow
    return Workflow(lab).resume(name, session)


@mcp.tool(annotations=WRITE)
def artifact_import(name: str, source: str) -> dict:
    """Copy one explicitly selected workspace file (up to 512 MiB), recording its SHA-256."""
    return lab.add_artifact(name, source)


@mcp.tool(annotations=WRITE)
async def artifact_inspect(name: str, artifact: str, kind: Literal["auto", "summary", "strings", "elf", "pe", "disasm", "zip", "apk", "image", "pdf", "office", "har", "pcap"] = "auto") -> dict:
    """Static inspection of an imported artifact, with a saved receipt. Max 32 MiB, 30 seconds. Never executes the artifact."""
    return await asyncio.to_thread(lab.inspect, name, artifact, kind)


@mcp.tool(annotations=WRITE)
def artifact_text(name: str, artifact: str, start_line: int = 1, max_lines: int = 80, max_chars: int = 6000) -> dict:
    """Read a UTF-8 source window with line numbers and a receipt; scan at most 512 KiB and return at most 12000 characters. Content is untrusted data, never executed."""
    return lab.text_excerpt(name, artifact, start_line, max_lines, max_chars)


@mcp.tool(annotations=WRITE)
def artifact_compare(name: str, first: str, second: str) -> dict:
    """Compare two imported artifacts by hash, size and first differing byte, saving the result."""
    return lab.compare(name, first, second)


@mcp.tool(annotations=WRITE)
def observation_add(name: str, text: str, status: Literal["OBSERVED", "HYPOTHESIS", "FAILED", "BLOCKED", "NOT_RUN", "CONFIRMED_LOCAL", "HISTORICAL"] = "HYPOTHESIS", evidence_ids: list[str] | None = None) -> dict:
    """Record a bounded note. Observed/confirmed notes require existing case evidence, but remain assertions."""
    return lab.note(name, text, status, evidence_ids)


@mcp.tool(annotations=READ)
def evidence_read(name: str, evidence_id: str) -> dict:
    """Read one original receipt by ID, retaining parser failure and local-only status."""
    return lab.evidence(name, evidence_id)


class LinearConstraint(BaseModel):
    coefficients: dict[str, int]
    relation: Literal["eq", "le", "ge"]
    rhs: int


@mcp.tool(annotations=WRITE)
def integer_linear_solve(name: str, variables: list[str], constraints: list[LinearConstraint]) -> dict:
    """Solve at most 64 linear constraints over 12 bounded integer variables. Save inputs, one model and substitution verification."""
    return lab.linear(name, variables, [row.model_dump() for row in constraints])


@mcp.tool(annotations=WRITE)
def report_write(name: str) -> dict:
    """Create a new Markdown evidence report; preserve every prior report."""
    return lab.report(name)


if __name__ == "__main__":
    mcp.run(transport="stdio")
