import json
from journalctl_mcp.server import TOOLS, handle_rpc_request


def test_journalctl_real():
    assert len(TOOLS) == 2
    res = handle_rpc_request({"jsonrpc": "2.0", "id": 1, "method": "tools/call", "params": {"name": "journalctl_query", "arguments": {"action": "query", "params": {"lines": 5}}}})
    data = json.loads(res["result"]["content"][0]["text"])
    assert data["count"] >= 1
