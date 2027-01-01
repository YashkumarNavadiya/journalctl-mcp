# journalctl-mcp

[![Journalctl MCP server](https://mcprush.com/badge/journalctl-mcp/card.svg)](https://mcprush.com/to/journalctl-mcp?ref=badge)

[![PyPI](https://img.shields.io/pypi/v/journalctl-mcp.svg)](https://pypi.org/project/journalctl-mcp/) [![CI](https://github.com/YashkumarNavadiya/journalctl-mcp/actions/workflows/ci.yml/badge.svg)](https://github.com/YashkumarNavadiya/journalctl-mcp/actions/workflows/ci.yml) [![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE) [![MCP Registry](https://img.shields.io/badge/MCP_Registry-Published-38bdf8.svg)](https://registry.modelcontextprotocol.io/)

Token-efficient, zero-dependency Model Context Protocol (MCP) server for systemd journalctl logs

## Highlights

- **Zero runtime dependencies** — pure Python standard library (`urllib`, `json`, `subprocess`, `ssl`), minimal supply-chain footprint.
- **Token-efficient output** — compact structured JSON responses designed to conserve LLM context.
- **Dual transport** — `stdio` (default for desktop clients) and `--http` (Streamable HTTP on `127.0.0.1:8000/mcp`).

## Quickstart & Client Configuration

### Claude Desktop / Cursor / VS Code (`uvx`)

```json
{
  "mcpServers": {
    "journalctl": {
      "command": "uvx",
      "args": [
        "journalctl-mcp"
      ]
    }
  }
}
```

### CLI Usage (`pip` / `pipx`)

```bash
pip install journalctl-mcp
journalctl-mcp           # stdio (default)
journalctl-mcp --http    # Streamable HTTP on 127.0.0.1:8000/mcp
```

## Tools (2)

| Tool | Description | Parameters |
|---|---|---|
| `journalctl_status` | Check journalctl availability and disk usage | — |
| `journalctl_query` | Query systemd logs: query, list_boots, disk_usage | `action`*, `params` |

*Parameters marked with `*` are required.*

## Security & License

- Scanned with `bandit` and tested with `pytest` on every commit via GitHub Actions CI.
- Dependabot vulnerability alerts and automated security updates enabled.
- **License:** MIT — see [LICENSE](LICENSE).

<!-- mcp-name: io.github.YashkumarNavadiya/journalctl-mcp -->
