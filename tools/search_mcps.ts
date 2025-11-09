/**
 * Search MCPs
 *
 * Search for MCPs by keyword or category with relevance scoring.
 * Returns results sorted by relevance.
 *
 * Best for:
 * - Finding MCPs with specific capabilities
 * - Keyword-based discovery
 * - Category-based filtering
 *
 * @example
 * // Search by keyword
 * const results = await searchMCPs({ query: "web scraping" });
 * // Returns: MCPs related to web scraping, sorted by relevance
 *
 * @example
 * // Search with category filter
 * const results = await searchMCPs({
 *   query: "audio",
 *   category: "audio"
 * });
 */

export interface SearchMCPsParams {
  /**
   * Search query (searches in name and categories)
   * Examples: "web", "audio", "diagrams", "scraping"
   */
  query: string;

  /**
   * Optional category filter
   * Common categories: "web", "audio", "diagrams", "meta"
   */
  category?: string;

  /**
   * Level of detail in results
   * - "minimal": Just names
   * - "brief": Names + key info (default)
   * - "full": Complete schemas
   */
  detail_level?: "minimal" | "brief" | "full";
}

export interface SearchMCPsResult {
  /** Whether search was successful */
  success: boolean;

  /** Original search query */
  query: string;

  /** Category filter used (if any) */
  category?: string;

  /** Number of results found */
  count: number;

  /** Matching MCPs (sorted by relevance) */
  results: Array<{
    name: string;
    language?: string;
    categories?: string[];
    command?: string;
    relevance_score?: number;
    [key: string]: any;
  }>;

  /** Error message (if success is false) */
  error?: string;
}
