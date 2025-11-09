# MCP Discovery Server - Examples

Practical examples of using the MCP Discovery Server for progressive disclosure.

## Table of Contents
1. [Basic Discovery](#basic-discovery)
2. [Search Examples](#search-examples)
3. [Schema Loading](#schema-loading)
4. [Resource Access](#resource-access)
5. [Agent Workflows](#agent-workflows)
6. [Token Optimization](#token-optimization)

---

## Basic Discovery

### Example 1: List All MCPs (Minimal)

**Use Case**: Quick overview of what's available

```python
# Request
list_mcps({
    "detail_level": "minimal"
})

# Response (49 bytes)
["webscrape", "midi-converter", "drawio"]

# Token Usage: ~49 bytes vs ~150KB loading all
# Savings: 99.97%
```

### Example 2: List with Brief Details

**Use Case**: Get key info without full schemas

```python
# Request
list_mcps({
    "detail_level": "brief"
})

# Response (379 bytes)
[
    {
        "name": "webscrape",
        "language": "python",
        "categories": ["web"],
        "command": "uvx"
    },
    {
        "name": "midi-converter",
        "language": "python",
        "categories": ["audio"],
        "command": "python"
    },
    {
        "name": "drawio",
        "language": "typescript",
        "categories": ["diagrams"],
        "command": "node"
    }
]

# Token Usage: ~379 bytes
# Savings: 99.7% vs loading all
```

### Example 3: List with Full Details

**Use Case**: When you need complete schemas

```python
# Request
list_mcps({
    "detail_level": "full"
})

# Response (1198 bytes)
[
    {
        "name": "webscrape",
        "command": "uvx",
        "args": ["--from", "fastmcp", ...],
        "env": {},
        "language": "python",
        "path": "C:\\GitHub\\MCPs\\webscrape_mcp\\webscrape_mcp.py",
        "categories": ["web"],
        "supports_discovery": false
    },
    // ... more MCPs
]

# Token Usage: ~1.2KB
# Still 99.2% savings vs loading actual tool schemas
```

---

## Search Examples

### Example 4: Search by Keyword

**Use Case**: Find MCPs with specific capabilities

```python
# Search for web-related MCPs
search_mcps({
    "query": "web",
    "detail_level": "brief"
})

# Response
{
    "success": true,
    "query": "web",
    "category": null,
    "count": 1,
    "results": [
        {
            "name": "webscrape",
            "language": "python",
            "categories": ["web"],
            "command": "uvx",
            "relevance_score": 10
        }
    ]
}

# Token Usage: ~300 bytes
```

### Example 5: Search with Category Filter

**Use Case**: Narrow down by category

```python
# Find audio MCPs
search_mcps({
    "query": "midi",
    "category": "audio",
    "detail_level": "brief"
})

# Response
{
    "success": true,
    "query": "midi",
    "category": "audio",
    "count": 1,
    "results": [
        {
            "name": "midi-converter",
            "language": "python",
            "categories": ["audio"],
            "relevance_score": 10
        }
    ]
}
```

### Example 6: Broad Search

**Use Case**: Find all MCPs in a category

```python
# Find all diagram tools
search_mcps({
    "query": "",
    "category": "diagrams",
    "detail_level": "minimal"
})

# Response
{
    "success": true,
    "query": "",
    "category": "diagrams",
    "count": 1,
    "results": ["drawio"]
}
```

---

## Schema Loading

### Example 7: Get Specific MCP Schema

**Use Case**: Load only what you need

```python
# Get webscrape schema
get_mcp_schema({
    "mcp_name": "webscrape"
})

# Response
{
    "success": true,
    "mcp": {
        "name": "webscrape",
        "command": "uvx",
        "args": [...],
        "language": "python",
        "path": "C:\\GitHub\\MCPs\\webscrape_mcp\\webscrape_mcp.py",
        "categories": ["web"],
        "supports_discovery": false
    }
}

# Token Usage: ~800 bytes (specific schema)
# vs ~150KB (all schemas)
```

### Example 8: Get Tool-Specific Schema

**Use Case**: When you need a specific tool

```python
# Get schema for specific tool
get_mcp_schema({
    "mcp_name": "webscrape",
    "tool_name": "scrape_url"
})

# Response
{
    "success": true,
    "mcp": {...},
    "tool_name": "scrape_url",
    "note": "Tool-specific schema extraction requires the MCP to be running. Check the tools/ directory for TypeScript definitions."
}

# Next step: Load TypeScript definition
# from tools/scrape_url.ts
```

### Example 9: Handle Non-Existent MCP

**Use Case**: Error handling

```python
# Try to get non-existent MCP
get_mcp_schema({
    "mcp_name": "nonexistent"
})

# Response
{
    "success": false,
    "error": "MCP 'nonexistent' not found",
    "available_mcps": [
        "webscrape",
        "midi-converter",
        "drawio"
    ]
}
```

---

## Resource Access

### Example 10: Access MCP Info via Resource

**Use Case**: Resource-based progressive disclosure

```python
# First, discover MCP exists
mcps = list_mcps({"detail_level": "minimal"})
# ["webscrape", ...]

# Then, access via resource URI
resource_uri = "mcp-discovery://mcp/webscrape/info"
info = get_resource(resource_uri)

# Returns full MCP metadata
# Zero tokens in initial response!
```

### Example 11: Access Tool List via Resource

**Use Case**: Discover tools without loading schemas

```python
# Access tools resource
resource_uri = "mcp-discovery://mcp/webscrape/tools"
tools = get_resource(resource_uri)

# Response
{
    "mcp": "webscrape",
    "tools": [
        "scrape_url",
        "scrape_multiple_urls",
        "crawl_site",
        "extract_links",
        "scrape_with_js",
        "screenshot_url"
    ],
    "tools_directory": "C:\\GitHub\\MCPs\\webscrape_mcp\\tools",
    "note": "Load individual tool schemas from TypeScript files"
}
```

---

## Agent Workflows

### Example 12: Complete Discovery Workflow

**Use Case**: Efficient discovery from scratch

```python
# Step 1: Minimal discovery (49 bytes)
mcps = list_mcps({"detail_level": "minimal"})
# ["webscrape", "midi-converter", "drawio"]

# Step 2: Search for relevant MCP (300 bytes)
results = search_mcps({"query": "web scraping"})
# Found: "webscrape"

# Step 3: Load specific schema (800 bytes)
schema = get_mcp_schema({"mcp_name": "webscrape"})

# Step 4: Access tool list (resource, 0 bytes in response)
tools = get_resource("mcp-discovery://mcp/webscrape/tools")

# Step 5: Load specific tool TypeScript definition
# Read tools/scrape_url.ts (progressive disclosure)

# Total tokens: 49 + 300 + 800 = 1149 bytes
# vs Traditional: ~150KB
# Savings: 99.2%
```

### Example 13: Category-Based Discovery

**Use Case**: Find tools by category

```python
# Step 1: List by category
audio_mcps = list_mcps({
    "detail_level": "brief",
    "category": "audio"
})

# Returns
[
    {
        "name": "midi-converter",
        "language": "python",
        "categories": ["audio"]
    }
]

# Step 2: Get full schema
schema = get_mcp_schema({"mcp_name": "midi-converter"})

# Step 3: Use the MCP
# (Now you can call midi-converter tools)
```

### Example 14: Search-Driven Workflow

**Use Case**: Intent-driven discovery

```python
# User wants: "Convert sheet music to MIDI"

# Step 1: Search
results = search_mcps({
    "query": "music midi convert",
    "detail_level": "brief"
})

# Returns: midi-converter

# Step 2: Get tools
tools = get_resource("mcp-discovery://mcp/midi-converter/tools")
# Returns: ["text_to_midi", "audio_to_midi", "image_to_midi"]

# Step 3: Load tool schema
# Read tools/image_to_midi.ts

# Step 4: Execute
# Call image_to_midi tool with sheet music
```

---

## Token Optimization

### Example 15: Minimize Token Usage

**Use Case**: When tokens are scarce

```python
# Best practice: Start minimal
mcps = list_mcps({"detail_level": "minimal"})  # 49 bytes

# Only drill down if needed
if "webscrape" in mcps:
    schema = get_mcp_schema({"mcp_name": "webscrape"})  # +800 bytes
    # Total: 849 bytes vs 150KB
```

### Example 16: Cache-Friendly Pattern

**Use Case**: Repeated queries

```python
# First call: Loads from config (20ms)
mcps1 = list_mcps({"detail_level": "brief"})

# Second call: Cached (<1ms, 100x faster)
mcps2 = list_mcps({"detail_level": "brief"})

# Same result, instant response!
# Cache TTL: 5 minutes
```

### Example 17: Progressive Detail Loading

**Use Case**: Conditional detail loading

```python
# Start minimal
mcps = list_mcps({"detail_level": "minimal"})

# User asks for more info
if user_wants_details:
    mcps = list_mcps({"detail_level": "brief"})

# User wants everything
if user_wants_all:
    mcps = list_mcps({"detail_level": "full"})

# Load only what's needed!
```

---

## Advanced Patterns

### Example 18: Batch Discovery

**Use Case**: Discover multiple MCPs efficiently

```python
# Get all MCPs at once (minimal)
all_mcps = list_mcps({"detail_level": "minimal"})

# For each, get schema as needed
for mcp_name in all_mcps:
    if should_load(mcp_name):
        schema = get_mcp_schema({"mcp_name": mcp_name})
        process(schema)

# Still more efficient than loading all upfront
```

### Example 19: Category Exploration

**Use Case**: Explore by category

```python
# Get all categories
categories = ["web", "audio", "diagrams", "meta"]

# For each category
for category in categories:
    mcps = list_mcps({
        "detail_level": "brief",
        "category": category
    })
    print(f"{category}: {len(mcps)} MCPs")

# Output:
# web: 1 MCPs
# audio: 1 MCPs
# diagrams: 1 MCPs
# meta: 0 MCPs
```

### Example 20: Smart Caching Strategy

**Use Case**: Optimize for repeated access

```python
# First session: Build cache
mcps = list_mcps({"detail_level": "full"})  # Cached for 5 min

# Within 5 minutes: Lightning fast
for i in range(10):
    mcps = list_mcps({"detail_level": "full"})  # <1ms each

# After 5 minutes: Re-cache automatically
# (No manual cache management needed)
```

---

## Comparison Examples

### Example 21: Token Comparison

```python
# Traditional Approach
# =====================
# Load webscrape: 50KB
# Load midi: 45KB
# Load drawio: 55KB
# Total: 150KB

# Progressive Approach
# =====================
list_mcps({"detail_level": "minimal"})     # 49 bytes
search_mcps({"query": "web"})              # 300 bytes
get_mcp_schema({"mcp_name": "webscrape"})  # 800 bytes
# Total: 1149 bytes

# Savings: 99.2%
```

### Example 22: Performance Comparison

```python
import time

# Traditional: Load all MCPs
start = time.time()
# ... load 150KB of schemas ...
traditional_time = time.time() - start
# ~500ms

# Progressive: Minimal discovery
start = time.time()
mcps = list_mcps({"detail_level": "minimal"})
progressive_time = time.time() - start
# ~20ms (first call) or <1ms (cached)

# Speedup: 25x-500x
```

---

## Error Handling Examples

### Example 23: Graceful Degradation

```python
# Handle missing config
try:
    mcps = list_mcps({"detail_level": "minimal"})
except Exception as e:
    print(f"Config not found: {e}")
    # Fallback to manual discovery
```

### Example 24: Search No Results

```python
# Search with no matches
results = search_mcps({"query": "nonexistent"})

# Response
{
    "success": true,
    "count": 0,
    "results": [],
    "suggestion": "Try broader search terms"
}
```

### Example 25: Resource Not Found

```python
# Try to access non-existent resource
try:
    info = get_resource("mcp-discovery://mcp/invalid/info")
except Exception as e:
    print(f"Resource not found: {e}")
    # Handle gracefully
```

---

## Best Practices

### 1. Always Start Minimal
```python
# Good
mcps = list_mcps({"detail_level": "minimal"})
# Then drill down as needed

# Bad
mcps = list_mcps({"detail_level": "full"})
# Wastes tokens if you don't need details
```

### 2. Use Search for Intent
```python
# Good
results = search_mcps({"query": "web scraping"})
# Finds relevant MCPs quickly

# Bad
mcps = list_mcps({"detail_level": "full"})
# Then manually search through results
```

### 3. Leverage Caching
```python
# First call
mcps = list_mcps({"detail_level": "brief"})  # 20ms

# Subsequent calls (within 5 min)
mcps = list_mcps({"detail_level": "brief"})  # <1ms

# Cache hit = 20x+ faster
```

### 4. Use Resources for Large Data
```python
# Good
schema = get_mcp_schema({"mcp_name": "webscrape"})
# Returns URI, access via resource

# Bad
# Returning full schema in response wastes tokens
```

---

## Integration Examples

### Example 26: With Code Execution

```typescript
// Agent code execution environment
import { searchTools } from './mcp-discovery/tools';

// Discover MCP
const results = await searchTools("web scraping");

// Load schema
const schema = await getMCPSchema(results[0].name);

// Use MCP
const data = await callMCP(schema.name, "scrape_url", {
    url: "https://example.com"
});
```

### Example 27: With TypeScript Definitions

```typescript
// Load type definitions on-demand
import type { ListMCPsParams } from './tools/list_mcps';

const params: ListMCPsParams = {
    detail_level: "minimal"
};

const mcps = await listMCPs(params);
```

---

## Summary

Key takeaways:
1. **Start minimal** (49 bytes) for discovery
2. **Search by keyword** (~300 bytes) to find relevant MCPs
3. **Load specific schemas** (~800 bytes) only when needed
4. **Use resources** for zero-token responses
5. **Leverage caching** for 100x+ speedup

**Total savings: 99%+ compared to traditional approach**

For more examples, see:
- README.md - Installation and usage
- ARCHITECTURE.md - Design patterns
- COMPLETION-REPORT.md - Metrics and results
