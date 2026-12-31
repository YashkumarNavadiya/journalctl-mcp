# journalctl-mcp

[![Journalctl MCP server](https://mcprush.com/badge/journalctl-mcp/card.svg)](https://mcprush.com/to/journalctl-mcp?ref=badge)

[![CI](https://github.com/YashkumarNavadiya/journalctl-mcp/actions/workflows/ci.yml/badge.svg)](https://github.com/YashkumarNavadiya/journalctl-mcp/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)

Token-efficient, zero-dependency **MCP server for `journalctl`** — query systemd logs by unit, priority, time range, or regex, list boots, and check journal disk usage.

## Installation
```json
{
  "mcpServers": {
    "journalctl": {
      "command": "uvx",
      "args": ["journalctl-mcp"]
    }
  }
}
```

## License
MIT — see [LICENSE](LICENSE).

<!-- mcp-name: io.github.YashkumarNavadiya/journalctl-mcp -->
