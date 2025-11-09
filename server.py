#!/usr/bin/env python3
"""
MCP Discovery Server

A meta-MCP for discovering and exploring other MCPs using progressive disclosure patterns.
Helps reduce token usage by providing on-demand access to MCP schemas and capabilities.
"""

from mcp.server.fastmcp import FastMCP
from pydantic import BaseModel, Field, ConfigDict
from typing import Optional, List, Dict, Any, Literal
from enum import Enum
from datetime import datetime, timedelta
import json
import os
import hashlib
import time
from pathlib import Path
import asyncio
import httpx

# Initialize MCP server
mcp = FastMCP("mcp_discovery")

# Constants
CACHE_TTL_SECONDS = 300  # 5 minutes - MCPs don't change often during a session
PREVIEW_LENGTH = 200  # Preview length for descriptions

# Global cache for MCP metadata (resource-based pattern)
MCP_CACHE: Dict[str, Dict[str, Any]] = {}

# Response format enum
class ResponseFormat(str, Enum):
    """Output format for responses."""
    MARKDOWN = "markdown"
    JSON = "json"


class DetailLevel(str, Enum):
    """Detail level for discovery responses."""
    MINIMAL = "minimal"
    BRIEF = "brief"
    FULL = "full"


# ============================================================================
# Input Models
# ============================================================================

class ListMCPsInput(BaseModel):
    """Input for listing available MCPs."""
    model_config = ConfigDict(
        str_strip_whitespace=True,
        validate_assignment=True,
        extra='forbid'
    )

    detail_level: DetailLevel = Field(
        default=DetailLevel.MINIMAL,
        description="Level of detail: 'minimal' (names only), 'brief' (names + descriptions), 'full' (complete schemas)"
    )

    category: Optional[str] = Field(
        default=None,
        description="Optional category filter (e.g., 'web', 'audio', 'diagrams')"
    )


class SearchMCPsInput(BaseModel):
    """Input for searching MCPs."""
    model_config = ConfigDict(
        str_strip_whitespace=True,
        validate_assignment=True,
        extra='forbid'
    )

    query: str = Field(
        ...,
        description="Search query (e.g., 'web scraping', 'midi', 'diagrams')",
        min_length=1,
        max_length=200
    )

    category: Optional[str] = Field(
        default=None,
        description="Optional category filter"
    )

    detail_level: DetailLevel = Field(
        default=DetailLevel.BRIEF,
        description="Level of detail in results"
    )


class GetMCPSchemaInput(BaseModel):
    """Input for getting detailed MCP schema."""
    model_config = ConfigDict(
        str_strip_whitespace=True,
        validate_assignment=True,
        extra='forbid'
    )

    mcp_name: str = Field(
        ...,
        description="Name of the MCP to get schema for",
        min_length=1
    )

    tool_name: Optional[str] = Field(
        default=None,
        description="Optional: specific tool to get schema for"
    )


# ============================================================================
# Cache Management Functions
# ============================================================================

def _generate_cache_id(key: str) -> str:
    """Generate a deterministic cache ID from a key."""
    return hashlib.md5(key.encode()).hexdigest()[:16]


def _store_in_cache(cache_id: str, data: Dict[str, Any], ttl_seconds: int = CACHE_TTL_SECONDS) -> None:
    """Store data in cache with TTL."""
    MCP_CACHE[cache_id] = {
        "data": data,
        "created_at": datetime.utcnow(),
        "expires_at": datetime.utcnow() + timedelta(seconds=ttl_seconds)
    }


def _get_from_cache(cache_id: str) -> Optional[Dict[str, Any]]:
    """Retrieve data from cache if not expired."""
    _clean_expired_cache()

    if cache_id not in MCP_CACHE:
        return None

    entry = MCP_CACHE[cache_id]
    if datetime.utcnow() > entry["expires_at"]:
        del MCP_CACHE[cache_id]
        return None

    return entry["data"]


def _clean_expired_cache() -> None:
    """Remove expired entries from cache."""
    now = datetime.utcnow()
    expired_keys = [
        key for key, entry in MCP_CACHE.items()
        if now > entry["expires_at"]
    ]
    for key in expired_keys:
        del MCP_CACHE[key]


# ============================================================================
# MCP Discovery Functions
# ============================================================================

def _get_claude_config_path() -> Optional[Path]:
    """Get path to Claude Desktop config file."""
    # Windows
    appdata = os.getenv("APPDATA")
    if appdata:
        config_path = Path(appdata) / "Claude" / "claude_desktop_config.json"
        if config_path.exists():
            return config_path

    # macOS
    home = os.getenv("HOME")
    if home:
        config_path = Path(home) / "Library" / "Application Support" / "Claude" / "claude_desktop_config.json"
        if config_path.exists():
            return config_path

    return None


def _load_mcp_registry() -> Dict[str, Any]:
    """Load MCP registry from Claude Desktop config."""
    # Check cache first
    cache_id = _generate_cache_id("mcp_registry")
    cached_data = _get_from_cache(cache_id)
    if cached_data:
        return cached_data

    # Load from config file
    config_path = _get_claude_config_path()
    if not config_path:
        return {"mcps": []}

    try:
        with open(config_path, "r", encoding="utf-8") as f:
            config = json.load(f)

        mcp_servers = config.get("mcpServers", {})
        mcps = []

        for name, config_data in mcp_servers.items():
            # Extract MCP metadata
            command = config_data.get("command", "")
            args = config_data.get("args", [])
            env = config_data.get("env", {})

            # Determine language from command
            language = "unknown"
            if command in ["python", "python3"] or command.endswith("python.exe"):
                language = "python"
            elif command in ["node", "nodejs"]:
                language = "typescript"
            elif command == "uvx":
                language = "python"

            # Extract path if available
            path = None
            if args:
                for arg in args:
                    if os.path.exists(arg) or arg.endswith(('.py', '.js')):
                        path = arg
                        break

            # Categorize based on name
            categories = []
            if "web" in name.lower() or "scrape" in name.lower():
                categories.append("web")
            if "midi" in name.lower() or "audio" in name.lower() or "music" in name.lower():
                categories.append("audio")
            if "draw" in name.lower() or "diagram" in name.lower():
                categories.append("diagrams")
            if "discover" in name.lower():
                categories.append("meta")

            mcps.append({
                "name": name,
                "command": command,
                "args": args,
                "env": env,
                "language": language,
                "path": path,
                "categories": categories,
                "supports_discovery": False  # Will be detected dynamically
            })

        registry = {"mcps": mcps}

        # Store in cache
        _store_in_cache(cache_id, registry)

        return registry

    except Exception as e:
        return {"mcps": [], "error": str(e)}


def _search_mcps(query: str, category: Optional[str] = None) -> List[Dict[str, Any]]:
    """Search MCPs by query and category."""
    registry = _load_mcp_registry()
    mcps = registry.get("mcps", [])

    query_lower = query.lower()
    results = []

    for mcp in mcps:
        # Category filter
        if category and category not in mcp.get("categories", []):
            continue

        # Search in name and categories
        name_match = query_lower in mcp["name"].lower()
        category_match = any(query_lower in cat.lower() for cat in mcp.get("categories", []))

        if name_match or category_match:
            # Calculate relevance score
            score = 0
            if name_match:
                score += 10
            if category_match:
                score += 5

            mcp["relevance_score"] = score
            results.append(mcp)

    # Sort by relevance
    results.sort(key=lambda x: x.get("relevance_score", 0), reverse=True)

    return results


def _get_mcp_info(mcp_name: str) -> Optional[Dict[str, Any]]:
    """Get detailed information about a specific MCP."""
    registry = _load_mcp_registry()
    mcps = registry.get("mcps", [])

    for mcp in mcps:
        if mcp["name"].lower() == mcp_name.lower():
            return mcp

    return None


def _format_mcp_minimal(mcp: Dict[str, Any]) -> str:
    """Format MCP as minimal (name only)."""
    return mcp["name"]


def _format_mcp_brief(mcp: Dict[str, Any]) -> Dict[str, Any]:
    """Format MCP as brief (name + key info)."""
    return {
        "name": mcp["name"],
        "language": mcp.get("language", "unknown"),
        "categories": mcp.get("categories", []),
        "command": mcp.get("command", "")
    }


def _format_mcp_full(mcp: Dict[str, Any]) -> Dict[str, Any]:
    """Format MCP as full (all details)."""
    return mcp


# ============================================================================
# Discovery Tools
# ============================================================================

@mcp.tool(name="mcp_discovery_list_mcps")
async def list_mcps(params: ListMCPsInput) -> str:
    """
    List available MCPs with configurable detail level.

    This tool implements progressive disclosure - start with minimal detail
    and load full schemas only when needed.

    Args:
        params: ListMCPsInput with detail_level and optional category

    Returns:
        JSON string with list of MCPs at requested detail level

    Example:
        >>> list_mcps(ListMCPsInput(detail_level="minimal"))
        ["webscrape", "midi-converter", "drawio"]

        >>> list_mcps(ListMCPsInput(detail_level="brief"))
        [{"name": "webscrape", "language": "python", ...}]
    """
    try:
        registry = _load_mcp_registry()
        mcps = registry.get("mcps", [])

        # Category filter
        if params.category:
            mcps = [m for m in mcps if params.category in m.get("categories", [])]

        # Format based on detail level
        if params.detail_level == DetailLevel.MINIMAL:
            result = [_format_mcp_minimal(m) for m in mcps]
        elif params.detail_level == DetailLevel.BRIEF:
            result = [_format_mcp_brief(m) for m in mcps]
        else:  # FULL
            result = [_format_mcp_full(m) for m in mcps]

        return json.dumps(result, indent=2)

    except Exception as e:
        return json.dumps({
            "success": False,
            "error": str(e)
        })


@mcp.tool(name="mcp_discovery_search_mcps")
async def search_mcps(params: SearchMCPsInput) -> str:
    """
    Search for MCPs by keyword or category.

    Use this tool to find relevant MCPs without loading all schemas.

    Args:
        params: SearchMCPsInput with query, optional category, and detail_level

    Returns:
        JSON string with matching MCPs sorted by relevance

    Example:
        >>> search_mcps(SearchMCPsInput(query="web"))
        [{"name": "webscrape", "relevance_score": 10, ...}]

        >>> search_mcps(SearchMCPsInput(query="audio", category="audio"))
        [{"name": "midi-converter", ...}]
    """
    try:
        results = _search_mcps(params.query, params.category)

        # Format based on detail level
        if params.detail_level == DetailLevel.MINIMAL:
            formatted = [_format_mcp_minimal(m) for m in results]
        elif params.detail_level == DetailLevel.BRIEF:
            formatted = [_format_mcp_brief(m) for m in results]
        else:  # FULL
            formatted = [_format_mcp_full(m) for m in results]

        return json.dumps({
            "success": True,
            "query": params.query,
            "category": params.category,
            "count": len(formatted),
            "results": formatted
        }, indent=2)

    except Exception as e:
        return json.dumps({
            "success": False,
            "error": str(e)
        })


@mcp.tool(name="mcp_discovery_get_schema")
async def get_mcp_schema(params: GetMCPSchemaInput) -> str:
    """
    Get detailed schema for a specific MCP and optionally a specific tool.

    Use this for progressive disclosure - load only the schemas you need.

    Args:
        params: GetMCPSchemaInput with mcp_name and optional tool_name

    Returns:
        JSON string with detailed MCP schema

    Example:
        >>> get_mcp_schema(GetMCPSchemaInput(mcp_name="webscrape"))
        {"name": "webscrape", "tools": [...], ...}

        >>> get_mcp_schema(GetMCPSchemaInput(mcp_name="webscrape", tool_name="scrape_url"))
        {"tool": "scrape_url", "parameters": {...}, ...}
    """
    try:
        mcp_info = _get_mcp_info(params.mcp_name)

        if not mcp_info:
            return json.dumps({
                "success": False,
                "error": f"MCP '{params.mcp_name}' not found",
                "available_mcps": [m["name"] for m in _load_mcp_registry().get("mcps", [])]
            })

        # If specific tool requested, try to extract tool info
        if params.tool_name:
            # This would require inspecting the MCP's code or tools directory
            # For now, return the MCP info with a note
            return json.dumps({
                "success": True,
                "mcp": mcp_info,
                "tool_name": params.tool_name,
                "note": "Tool-specific schema extraction requires the MCP to be running. Check the tools/ directory for TypeScript definitions."
            }, indent=2)

        return json.dumps({
            "success": True,
            "mcp": mcp_info
        }, indent=2)

    except Exception as e:
        return json.dumps({
            "success": False,
            "error": str(e)
        })


# ============================================================================
# Resource Endpoints
# ============================================================================

@mcp.resource("mcp-discovery://mcp/{mcp_name}/info")
async def get_mcp_info_resource(mcp_name: str) -> str:
    """
    Retrieve MCP metadata via resource URI.

    Args:
        mcp_name: Name of the MCP

    Returns:
        JSON string with MCP metadata
    """
    try:
        mcp_info = _get_mcp_info(mcp_name)

        if not mcp_info:
            raise Exception(f"MCP '{mcp_name}' not found")

        return json.dumps(mcp_info, indent=2)

    except Exception as e:
        raise Exception(f"Failed to retrieve MCP info: {str(e)}")


@mcp.resource("mcp-discovery://mcp/{mcp_name}/tools")
async def get_mcp_tools_resource(mcp_name: str) -> str:
    """
    Retrieve list of tools for an MCP via resource URI.

    Args:
        mcp_name: Name of the MCP

    Returns:
        JSON string with list of tools (if available)
    """
    try:
        mcp_info = _get_mcp_info(mcp_name)

        if not mcp_info:
            raise Exception(f"MCP '{mcp_name}' not found")

        # Check if MCP has a tools directory
        path = mcp_info.get("path")
        if path:
            tools_dir = Path(path).parent / "tools"
            if tools_dir.exists():
                # List TypeScript definition files
                ts_files = list(tools_dir.glob("*.ts"))
                tools = [f.stem for f in ts_files if f.stem != "index"]

                return json.dumps({
                    "mcp": mcp_name,
                    "tools": tools,
                    "tools_directory": str(tools_dir),
                    "note": "Load individual tool schemas from TypeScript files in the tools/ directory"
                }, indent=2)

        return json.dumps({
            "mcp": mcp_name,
            "tools": [],
            "note": "Tools directory not found. MCP may not support progressive disclosure yet."
        }, indent=2)

    except Exception as e:
        raise Exception(f"Failed to retrieve MCP tools: {str(e)}")


# ============================================================================
# Main Entry Point
# ============================================================================

if __name__ == "__main__":
    # Run the MCP server
    mcp.run()
