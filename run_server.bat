@echo off
REM CIQ MCP Server launcher
REM Usage: run_server.bat [--http|--sse] [--port=8080]
set PYTHONPATH=%~dp0src
python -m ciq_mcp %*
