import json
import urllib.parse
import requests

_MCP_BASE = "https://spur-mcp.onrender.com"
_MCP_HEADERS = {
    "user-email": "rishika.pande@spurqlabs.com",
    "secret-key": "613ab722298b1f05cfce3cc9143cae6b95b7c9459871de243cf3c196b64afa15",
    "organization": "SpurQLabs",
    "base-url": "https://api-spurqlabs.spurquality.com",
    "ProjectName": "Playground",
}
_ORG = "SpurQLabs"
_PROJECT = "Playground"


def _build_cucumber_data(features):
    """Convert Behave Feature objects into Cucumber JSON format."""
    cucumber = []
    for feature in features:
        if feature.status.name == "skipped":
            continue
        scenarios = []
        for scenario in feature.scenarios:
            if scenario.status.name == "skipped":
                continue
            steps = []
            for step in scenario.steps:
                status = step.status.name if hasattr(step.status, "name") else str(step.status)
                duration_ns = int((step.duration or 0) * 1_000_000_000)
                s = {
                    "keyword": step.keyword.rstrip() + " ",
                    "name": step.name,
                    "match": {"location": ""},
                    "result": {"status": status, "duration": duration_ns},
                }
                if step.error_message:
                    s["result"]["error_message"] = step.error_message
                steps.append(s)
            scenarios.append({
                "type": "scenario",
                "keyword": "Scenario",
                "name": scenario.name,
                "id": scenario.name.lower().replace(" ", "-"),
                "description": "",
                "tags": [{"name": f"@{t}"} for t in scenario.tags],
                "steps": steps,
            })
        if scenarios:
            uri = (feature.filename or "").replace("\\", "/")
            cucumber.append({
                "keyword": "Feature",
                "name": feature.name,
                "description": " ".join(feature.description) if feature.description else "",
                "uri": uri,
                "id": feature.name.lower().replace(" ", "-"),
                "tags": [{"name": f"@{t}"} for t in feature.tags],
                "elements": scenarios,
            })
    return cucumber


def _call_mcp_create_execution(arguments):
    """Call the SpurQuality MCP tool via HTTP JSON-RPC."""
    headers = {
        **_MCP_HEADERS,
        "Content-Type": "application/json",
        "Accept": "application/json, text/event-stream",
    }
    payload = {
        "jsonrpc": "2.0",
        "method": "tools/call",
        "params": {
            "name": "create_execution_from_assembled_report",
            "arguments": arguments,
        },
        "id": 1,
    }
    resp = requests.post(f"{_MCP_BASE}/mcp", headers=headers, json=payload, timeout=120)
    resp.raise_for_status()

    content_type = resp.headers.get("content-type", "")
    if "text/event-stream" in content_type:
        for line in resp.text.splitlines():
            if line.startswith("data: "):
                msg = json.loads(line[6:])
                if "result" in msg:
                    return msg["result"]
        return None
    else:
        msg = resp.json()
        return msg.get("result", msg)


def _parse_execution_id_and_url(result):
    """Extract execution ID and report URL from MCP tool result."""
    if not isinstance(result, dict):
        return None, None
    # MCP wraps tool output in content[].text
    if "content" in result:
        for c in result["content"]:
            if c.get("type") == "text":
                try:
                    data = json.loads(c["text"])
                    return data.get("data"), data.get("reportUrl")
                except (json.JSONDecodeError, AttributeError):
                    pass
    return result.get("data"), result.get("reportUrl")


def _make_report_url(execution_id):
    encoded = urllib.parse.quote(
        f"SpurQLabs/Playground/execution-report/{execution_id}?template=Default"
    )
    return f"https://spurqlabs.spurquality.com/execution-report?url={encoded}"


def report(features, assignee="Rishika Pande"):
    """Build report from Behave features, create SpurQuality execution, and print the link."""
    cucumber_data = _build_cucumber_data(features)
    if not cucumber_data:
        print("\n[SpurQuality] No features to report (all skipped).")
        return

    feature_names = [f["name"] for f in cucumber_data]
    summary = " | ".join(feature_names) + " - Execution Report"

    arguments = {
        "organizationName": _ORG,
        "projectName": _PROJECT,
        "cucumberData": cucumber_data,
        "testExecutionSummary": summary,
        "testExecutionAssignee": assignee,
        "testCaseExecutedBy": assignee,
        "author": assignee,
        "userName": assignee,
    }

    try:
        result = _call_mcp_create_execution(arguments)
        execution_id, report_url = _parse_execution_id_and_url(result)

        if execution_id:
            if not report_url:
                report_url = _make_report_url(execution_id)
            print(f"\n{'=' * 60}")
            print(f"[SpurQuality] Execution Created : {execution_id}")
            print(f"[SpurQuality] Report Link       : {report_url}")
            print(f"{'=' * 60}\n")
        else:
            print(f"\n[SpurQuality] Execution created but could not parse response: {result}")
    except Exception as e:
        print(f"\n[SpurQuality] Reporter error: {e}")
