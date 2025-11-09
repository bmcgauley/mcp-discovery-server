/**
 * Get MCP Schema
 *
 * Retrieve detailed schema for a specific MCP and optionally a specific tool.
 * Use this for progressive disclosure - load only the schemas you need.
 *
 * Best for:
 * - Loading full MCP details on-demand
 * - Getting tool-specific information
 * - Understanding MCP capabilities
 *
 * @example
 * // Get full MCP schema
 * const schema = await getMCPSchema({ mcp_name: "webscrape" });
 * // Returns: Complete MCP metadata
 *
 * @example
 * // Get specific tool schema
 * const schema = await getMCPSchema({
 *   mcp_name: "webscrape",
 *   tool_name: "scrape_url"
 * });
 */

export interface GetMCPSchemaParams {
  /**
   * Name of the MCP to get schema for
   * Examples: "webscrape", "midi-converter", "drawio"
   */
  mcp_name: string;

  /**
   * Optional: specific tool to get schema for
   * If provided, returns tool-specific details
   */
  tool_name?: string;
}

export interface MCPSchema {
  /** Name of the MCP */
  name: string;

  /** Command to run the MCP */
  command: string;

  /** Command-line arguments */
  args: string[];

  /** Environment variables */
  env: Record<string, string>;

  /** Programming language */
  language: string;

  /** Path to MCP server file */
  path: string | null;

  /** Categories this MCP belongs to */
  categories: string[];

  /** Whether MCP supports progressive disclosure */
  supports_discovery: boolean;
}

export interface GetMCPSchemaResult {
  /** Whether request was successful */
  success: boolean;

  /** MCP metadata */
  mcp?: MCPSchema;

  /** Tool name (if requested) */
  tool_name?: string;

  /** Additional notes */
  note?: string;

  /** Available MCPs (if requested MCP not found) */
  available_mcps?: string[];

  /** Error message (if success is false) */
  error?: string;
}
