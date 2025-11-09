/**
 * List Available MCPs
 *
 * Lists all available MCPs with configurable detail levels for progressive disclosure.
 * Start with minimal detail and load full schemas only when needed.
 *
 * Best for:
 * - Initial discovery of available MCPs
 * - Quick overview of MCP ecosystem
 * - Filtering by category
 *
 * @example
 * // Get just names
 * const mcps = await listMCPs({ detail_level: "minimal" });
 * // Returns: ["webscrape", "midi-converter", "drawio"]
 *
 * @example
 * // Get brief info
 * const mcps = await listMCPs({ detail_level: "brief" });
 * // Returns: [{"name": "webscrape", "language": "python", ...}]
 */

export interface ListMCPsParams {
  /**
   * Level of detail in response
   * - "minimal": Just MCP names (lowest token usage)
   * - "brief": Names + key metadata (balanced)
   * - "full": Complete schemas (highest detail)
   */
  detail_level?: "minimal" | "brief" | "full";

  /**
   * Optional category filter
   * Common categories: "web", "audio", "diagrams", "meta"
   */
  category?: string;
}

export interface MCPMinimal {
  /** Name of the MCP */
  name: string;
}

export interface MCPBrief {
  /** Name of the MCP */
  name: string;

  /** Programming language (python, typescript, etc.) */
  language: string;

  /** Categories this MCP belongs to */
  categories: string[];

  /** Command used to run the MCP */
  command: string;
}

export interface MCPFull {
  /** Name of the MCP */
  name: string;

  /** Command used to run the MCP */
  command: string;

  /** Command-line arguments */
  args: string[];

  /** Environment variables */
  env: Record<string, string>;

  /** Programming language */
  language: string;

  /** Path to MCP server file */
  path: string | null;

  /** Categories */
  categories: string[];

  /** Whether MCP supports progressive disclosure */
  supports_discovery: boolean;
}

export type ListMCPsResult = MCPMinimal[] | MCPBrief[] | MCPFull[];
