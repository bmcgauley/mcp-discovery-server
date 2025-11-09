/**
 * MCP Discovery Tools - Central Registry
 *
 * This module provides the central registry for all MCP discovery tools.
 * Use these helper functions for tool discovery and search.
 */

export * from './list_mcps';
export * from './search_mcps';
export * from './get_schema';

/**
 * Tool Registry
 *
 * Central metadata about all available tools in this MCP.
 */
export const TOOL_REGISTRY = {
  "mcp_discovery_list_mcps": {
    name: "mcp_discovery_list_mcps",
    description: "List available MCPs with configurable detail level",
    category: "discovery",
    tags: ["list", "mcps", "discovery", "browse"],
    detail_levels: ["minimal", "brief", "full"],
    progressive_disclosure: true
  },
  "mcp_discovery_search_mcps": {
    name: "mcp_discovery_search_mcps",
    description: "Search for MCPs by keyword or category",
    category: "discovery",
    tags: ["search", "query", "find", "filter"],
    has_relevance_scoring: true,
    progressive_disclosure: true
  },
  "mcp_discovery_get_schema": {
    name: "mcp_discovery_get_schema",
    description: "Get detailed schema for a specific MCP",
    category: "schema",
    tags: ["schema", "details", "tools", "metadata"],
    progressive_disclosure: true
  }
};

/**
 * Search for tools by keyword
 */
export function searchTools(query: string): Array<typeof TOOL_REGISTRY[keyof typeof TOOL_REGISTRY]> {
  const queryLower = query.toLowerCase();
  const results: Array<typeof TOOL_REGISTRY[keyof typeof TOOL_REGISTRY]> = [];

  for (const tool of Object.values(TOOL_REGISTRY)) {
    const nameMatch = tool.name.toLowerCase().includes(queryLower);
    const descMatch = tool.description.toLowerCase().includes(queryLower);
    const tagMatch = tool.tags.some(tag => tag.toLowerCase().includes(queryLower));

    if (nameMatch || descMatch || tagMatch) {
      results.push(tool);
    }
  }

  return results;
}

/**
 * Get tools by category
 */
export function getToolsByCategory(category: string): Array<typeof TOOL_REGISTRY[keyof typeof TOOL_REGISTRY]> {
  return Object.values(TOOL_REGISTRY).filter(tool => tool.category === category);
}

/**
 * Get specific tool by name
 */
export function getToolByName(name: string): typeof TOOL_REGISTRY[keyof typeof TOOL_REGISTRY] | undefined {
  return TOOL_REGISTRY[name as keyof typeof TOOL_REGISTRY];
}

/**
 * Get all tool names
 */
export function getAllToolNames(): string[] {
  return Object.keys(TOOL_REGISTRY);
}

/**
 * Get all categories
 */
export function getAllCategories(): string[] {
  const categories = new Set<string>();
  Object.values(TOOL_REGISTRY).forEach(tool => categories.add(tool.category));
  return Array.from(categories);
}
