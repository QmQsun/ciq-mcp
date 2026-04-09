"""
Singleton FastMCP instance.

Avoids the __main__ double-import problem: both server.py and all handlers
import from this module, guaranteeing a single mcp instance with all tools
registered.
"""

from mcp.server.fastmcp import FastMCP

mcp = FastMCP("ciq_mcp")
