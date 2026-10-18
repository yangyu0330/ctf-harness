"""Run an actual stdio MCP handshake and a harmless fixture workflow."""
import asyncio
import json
import sys
import uuid
from pathlib import Path

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client
from configure import TOOLS

BASE = Path(__file__).resolve().parent


def unpack(result):
    if result.isError:
        raise RuntimeError("MCP tool returned an error")
    return result.structuredContent if result.structuredContent is not None else json.loads(result.content[0].text)


async def main():
    name = "demo-" + uuid.uuid4().hex[:8]
    params = StdioServerParameters(command=sys.executable, args=[str(BASE / "mcp_server.py")], cwd=str(BASE))
    async with stdio_client(params) as (read, write):
        async with ClientSession(read, write) as client:
            await client.initialize()
            tools = await client.list_tools()
            names = sorted(tool.name for tool in tools.tools)
            assert names == sorted(TOOLS)
            await client.call_tool("case_create", {"name": name, "category": "misc"})
            brief = unpack(await client.call_tool("case_brief_add", {"name": name, "description": "Harmless synthetic local fixture", "question": "Can the static parser preserve evidence?"}))
            artifact = unpack(await client.call_tool("artifact_import", {"name": name, "source": "ctf-harness/fixtures/hello.txt"}))
            excerpt = unpack(await client.call_tool("artifact_text", {"name": name, "artifact": artifact["artifact"], "max_lines": 1}))
            assert excerpt["executed"] is False and excerpt["text"].startswith("1: Harmless local fixture")
            plan = unpack(await client.call_tool("analysis_plan", {"name": name}))
            analysis = unpack(await client.call_tool("artifact_inspect", {"name": name, "artifact": artifact["artifact"], "kind": "strings"}))
            comparison = unpack(await client.call_tool("artifact_compare", {"name": name, "first": artifact["artifact"], "second": artifact["artifact"]}))
            assert analysis["status"] == "CONFIRMED_LOCAL_ANALYSIS"
            assert "Harmless local fixture" in analysis["analysis"]["strings"][0]["text"]
            assert brief["status"] == "USER_PROVIDED_SCOPE"
            assert plan["status"] == "CONFIRMED_LOCAL_ROUTING"
            assert comparison["same_sha256"] is True
            math = unpack(await client.call_tool("integer_linear_solve", {"name": name, "variables": ["x", "y"], "constraints": [{"coefficients": {"x": 1, "y": 1}, "relation": "eq", "rhs": 10}, {"coefficients": {"x": 1, "y": -1}, "relation": "eq", "rhs": 2}]}))
            assert math["solution"] == {"x": 6, "y": 4}
            assert math["substitution_verified"]
            await client.call_tool("observation_add", {"name": name, "text": "합성 예제에서 문자열 분석과 정수 선형식 계산을 확인함. 실제 CTF 정답 또는 원격 결과가 아님.", "status": "OBSERVED", "evidence_ids": [analysis["id"], math["id"]]})
            report = unpack(await client.call_tool("report_write", {"name": name}))
            status = unpack(await client.call_tool("case_status", {"name": name}))
            assert status["platform_submission"] == "NOT_RUN"
            workflow = unpack(await client.call_tool("harness_prepare", {"name": name}))
            attempt = unpack(await client.call_tool("harness_record", {
                "name": name, "session": workflow["session"], "expected_revision": 0,
                "phase": "map", "action": "Identify synthetic text fixture", "hypothesis": "Fixture contains readable text",
                "expectation": "Bounded strings contains the fixture marker", "observation": "Marker was observed by the static parser",
                "outcome": "PROGRESS", "next_question": "What independent check distinguishes the remaining models?",
                "evidence_ids": [analysis["id"]], "reported_tokens": 0,
            }))
            resumed = unpack(await client.call_tool("harness_resume", {"name": name, "session": workflow["session"]}))
            assert attempt["revision"] == resumed["revision"] == 1
            assert resumed["context"]["chars"] <= resumed["context"]["limit_chars"]
            result = {"status": "CONFIRMED_LOCAL_MCP", "transport": "stdio", "tools": names, "case": name, "report": report["path"], "fixture_only": True, "platform_submission": "NOT_RUN"}
            output = BASE / "runs"
            output.mkdir(exist_ok=True)
            (output / f"mcp-smoke-{name}.json").write_text(json.dumps(result, indent=2), encoding="utf-8")
            print(json.dumps(result, indent=2))


if __name__ == "__main__":
    asyncio.run(main())
