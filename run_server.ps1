# CIQ MCP Server launcher (PowerShell)
# Usage:
#   .\run_server.ps1              # stdio (default)
#   .\run_server.ps1 --http       # HTTP on 127.0.0.1:8080
#   .\run_server.ps1 --sse        # SSE on 127.0.0.1:8080

$env:PYTHONPATH = "$PSScriptRoot\src"
python -m ciq_mcp $args
