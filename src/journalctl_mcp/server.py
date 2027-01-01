from __future__ import annotations

import argparse
import json
import logging
import os
import shutil
import subprocess
import sys
from typing import Any

from journalctl_mcp.http_transport import serve_http

logger = logging.getLogger("journalctl_mcp")


TOOLS: list[dict[str, Any]] = [
    {
        "name": "journalctl_status",
        "description": "Check journalctl availability and disk usage",
        "inputSchema": {
            "type": "object",
            "properties": {}
        }
    },
    {
        "name": "journalctl_query",
        "description": "Query systemd logs: query, list_boots, disk_usage",
        "inputSchema": {
            "type": "object",
            "properties": {
                "action": {
                    "type": "string",
                    "enum": [
                        "query",
                        "list_boots",
                        "disk_usage"
                    ]
                },
                "params": {
                    "type": "object",
                    "default": {}
                }
            },
            "required": [
                "action"
            ]
        }
    }
]


def _jctl_bin() -> str:
    found = shutil.which("journalctl")
    if not found:
        raise RuntimeError("'journalctl' not found in PATH")
    return found


def _run_jctl(args: list[str]) -> str:
    proc = subprocess.run([_jctl_bin(), "--no-pager", *args], capture_output=True, text=True, timeout=20, check=False)  # nosec B603 - validated list without shell=True
    if proc.returncode != 0:
        raise RuntimeError(f"journalctl failed: {proc.stderr.strip()}")
    return proc.stdout


def _dispatch_tool(name: str, args: dict[str, Any]) -> Any:
    if name == "journalctl_status":
        jb = shutil.which("journalctl")
        return {"journalctl": jb, "disk_usage": _run_jctl(["--disk-usage"]).strip() if jb else None}
    if name == "journalctl_query":
        act = args["action"]
        p = args.get("params", {})
        if act == "list_boots":
            return {"boots": _run_jctl(["--list-boots"]).splitlines()[:50]}
        if act == "disk_usage":
            return {"disk_usage": _run_jctl(["--disk-usage"]).strip()}
        if act == "query":
            lines = min(max(1, int(p.get("lines", 100))), 500)
            cmd = ["-n", str(lines), "-o", "short-iso"]
            if p.get("unit"):
                cmd.extend(["-u", str(p["unit"])])
            if p.get("priority"):
                cmd.extend(["-p", str(p["priority"])])
            if p.get("since"):
                cmd.extend(["--since", str(p["since"])])
            if p.get("grep"):
                cmd.extend(["-g", str(p["grep"])])
            out = _run_jctl(cmd).splitlines()
            return {"count": len(out), "lines": out}
        raise ValueError(f"Unknown action: {act}")
    raise ValueError(f"Unknown tool: {name}")


def handle_rpc_request(req: dict[str, Any]) -> dict[str, Any] | None:
    req_id = req.get("id")
    method = req.get("method")
    if method == "notifications/initialized":
        return None
    if method == "ping":
        return {"jsonrpc": "2.0", "id": req_id, "result": {}}
    if method == "initialize":
        return {"jsonrpc": "2.0", "id": req_id, "result": {"protocolVersion": "2024-11-05", "capabilities": {"tools": {}, "prompts": {}, "resources": {}}, "serverInfo": {"name": "journalctl-mcp", "version": "0.2.0"}}}
    if method == "tools/list":
        return {"jsonrpc": "2.0", "id": req_id, "result": {"tools": TOOLS}}
    if method == "prompts/list":
        return {"jsonrpc": "2.0", "id": req_id, "result": {"prompts": [{"name": "recent_errors", "description": "Query priority=err systemd logs from the last hour", "arguments": []}]}}
    if method == "resources/list":
        return {"jsonrpc": "2.0", "id": req_id, "result": {"resources": [{"uri": "journalctl://capabilities", "name": "journalctl MCP Capabilities", "mimeType": "application/json"}]}}
    if method == "resources/read":
        uri = str((req.get("params") or {}).get("uri") or "")
        if uri == "journalctl://capabilities":
            return {"jsonrpc": "2.0", "id": req_id, "result": {"contents": [{"uri": uri, "mimeType": "application/json", "text": json.dumps({"tools": [t["name"] for t in TOOLS]})}]}}
        return {"jsonrpc": "2.0", "id": req_id, "error": {"code": -32602, "message": f"Unknown resource: {uri}"}}
    if method == "tools/call":
        params = req.get("params", {})
        try:
            res = _dispatch_tool(params.get("name", ""), params.get("arguments", {}))
            return {"jsonrpc": "2.0", "id": req_id, "result": {"content": [{"type": "text", "text": json.dumps(res, indent=2)}]}}
        except Exception as exc:
            logger.exception("Tool failed")
            return {"jsonrpc": "2.0", "id": req_id, "result": {"isError": True, "content": [{"type": "text", "text": f"{type(exc).__name__}: {exc}"}]}}
    return {"jsonrpc": "2.0", "id": req_id, "error": {"code": -32601, "message": f"Method not found: {method}"}}


def main() -> None:
    parser = argparse.ArgumentParser(add_help=True)
    parser.add_argument("--http", action="store_true", help="Run Streamable HTTP transport instead of stdio")
    parser.add_argument("--host", default=os.environ.get("MCP_HTTP_HOST", "127.0.0.1"))
    parser.add_argument("--port", type=int, default=int(os.environ.get("MCP_HTTP_PORT", "8000")))
    args, _ = parser.parse_known_args()
    if args.http or os.environ.get("MCP_TRANSPORT", "").strip().lower() == "http":
        serve_http(server_name="journalctl-mcp", tools_count=len(TOOLS), rpc_handler=handle_rpc_request, host=args.host, port=args.port)
        return
    logging.basicConfig(stream=sys.stderr, level=getattr(logging, os.environ.get("LOG_LEVEL", "WARNING").upper(), logging.WARNING))
    for line in sys.stdin:
        raw = line.strip()
        if not raw:
            continue
        try:
            req = json.loads(raw)
        except json.JSONDecodeError as exc:
            sys.stdout.write(json.dumps({"jsonrpc": "2.0", "id": None, "error": {"code": -32700, "message": str(exc)}}) + "\n")
            sys.stdout.flush()
            continue
        resp = handle_rpc_request(req)
        if resp is not None:
            sys.stdout.write(json.dumps(resp) + "\n")
            sys.stdout.flush()


if __name__ == "__main__":
    main()
