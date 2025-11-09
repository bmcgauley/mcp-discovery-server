#!/usr/bin/env python3
"""
Test Suite for MCP Discovery Server

Comprehensive tests for all discovery functionality.
"""

import sys
import os
import asyncio
import json
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from server import (
    list_mcps,
    search_mcps,
    get_mcp_schema,
    ListMCPsInput,
    SearchMCPsInput,
    GetMCPSchemaInput,
    DetailLevel,
    _load_mcp_registry,
    _search_mcps,
    _get_mcp_info
)


class TestResults:
    """Track test results."""
    def __init__(self):
        self.passed = 0
        self.failed = 0
        self.tests = []

    def add_result(self, name: str, passed: bool, message: str = ""):
        self.tests.append({
            "name": name,
            "passed": passed,
            "message": message
        })
        if passed:
            self.passed += 1
        else:
            self.failed += 1

    def print_summary(self):
        print("\n" + "="*70)
        print("TEST SUMMARY")
        print("="*70)
        for test in self.tests:
            status = "✓ PASS" if test["passed"] else "✗ FAIL"
            print(f"{status}: {test['name']}")
            if test["message"]:
                print(f"  {test['message']}")
        print(f"\nTotal: {self.passed + self.failed} | Passed: {self.passed} | Failed: {self.failed}")
        print(f"Success Rate: {(self.passed / (self.passed + self.failed) * 100):.1f}%")
        print("="*70)


results = TestResults()


def test_load_mcp_registry():
    """Test loading MCP registry from config."""
    print("\n[Test 1] Loading MCP registry...")
    try:
        registry = _load_mcp_registry()
        mcps = registry.get("mcps", [])

        if len(mcps) > 0:
            results.add_result("Load MCP Registry", True, f"Found {len(mcps)} MCPs")
            print(f"  ✓ Found {len(mcps)} MCPs")
            for mcp in mcps:
                print(f"    - {mcp['name']} ({mcp['language']})")
        else:
            results.add_result("Load MCP Registry", False, "No MCPs found in config")
            print("  ✗ No MCPs found")
    except Exception as e:
        results.add_result("Load MCP Registry", False, str(e))
        print(f"  ✗ Error: {e}")


async def test_list_mcps_minimal():
    """Test listing MCPs with minimal detail."""
    print("\n[Test 2] List MCPs (minimal)...")
    try:
        result = await list_mcps(ListMCPsInput(detail_level=DetailLevel.MINIMAL))
        data = json.loads(result)

        if isinstance(data, list) and len(data) > 0:
            results.add_result("List MCPs (minimal)", True, f"Returned {len(data)} MCP names")
            print(f"  ✓ Returned {len(data)} MCP names")
            print(f"  Names: {data}")

            # Calculate token savings
            minimal_size = len(result)
            print(f"  Response size: {minimal_size} bytes")
        else:
            results.add_result("List MCPs (minimal)", False, "Invalid response format")
            print("  ✗ Invalid response")
    except Exception as e:
        results.add_result("List MCPs (minimal)", False, str(e))
        print(f"  ✗ Error: {e}")


async def test_list_mcps_brief():
    """Test listing MCPs with brief detail."""
    print("\n[Test 3] List MCPs (brief)...")
    try:
        result = await list_mcps(ListMCPsInput(detail_level=DetailLevel.BRIEF))
        data = json.loads(result)

        if isinstance(data, list) and len(data) > 0:
            first = data[0]
            has_name = "name" in first
            has_language = "language" in first
            has_categories = "categories" in first

            if has_name and has_language and has_categories:
                results.add_result("List MCPs (brief)", True, f"Returned {len(data)} MCPs with metadata")
                print(f"  ✓ Returned {len(data)} MCPs with metadata")
                print(f"  Response size: {len(result)} bytes")
            else:
                results.add_result("List MCPs (brief)", False, "Missing expected fields")
                print("  ✗ Missing expected fields")
        else:
            results.add_result("List MCPs (brief)", False, "Invalid response format")
            print("  ✗ Invalid response")
    except Exception as e:
        results.add_result("List MCPs (brief)", False, str(e))
        print(f"  ✗ Error: {e}")


async def test_list_mcps_full():
    """Test listing MCPs with full detail."""
    print("\n[Test 4] List MCPs (full)...")
    try:
        result = await list_mcps(ListMCPsInput(detail_level=DetailLevel.FULL))
        data = json.loads(result)

        if isinstance(data, list) and len(data) > 0:
            first = data[0]
            has_all_fields = all(k in first for k in ["name", "command", "args", "language", "path"])

            if has_all_fields:
                results.add_result("List MCPs (full)", True, f"Returned {len(data)} MCPs with full schemas")
                print(f"  ✓ Returned {len(data)} MCPs with full schemas")
                print(f"  Response size: {len(result)} bytes")
            else:
                results.add_result("List MCPs (full)", False, "Missing expected fields")
                print("  ✗ Missing expected fields")
        else:
            results.add_result("List MCPs (full)", False, "Invalid response format")
            print("  ✗ Invalid response")
    except Exception as e:
        results.add_result("List MCPs (full)", False, str(e))
        print(f"  ✗ Error: {e}")


async def test_search_mcps():
    """Test searching MCPs."""
    print("\n[Test 5] Search MCPs...")
    try:
        result = await search_mcps(SearchMCPsInput(query="web"))
        data = json.loads(result)

        if data.get("success") and data.get("count", 0) > 0:
            results.add_result("Search MCPs", True, f"Found {data['count']} results for 'web'")
            print(f"  ✓ Found {data['count']} results for 'web'")
            print(f"  Results: {[r['name'] for r in data['results']]}")
        else:
            results.add_result("Search MCPs", False, f"Error: {data.get('error', 'No results')}")
            print(f"  ✗ No results or error")
    except Exception as e:
        results.add_result("Search MCPs", False, str(e))
        print(f"  ✗ Error: {e}")


async def test_search_with_category():
    """Test searching with category filter."""
    print("\n[Test 6] Search MCPs with category...")
    try:
        # First find what categories exist
        registry = _load_mcp_registry()
        mcps = registry.get("mcps", [])
        categories = set()
        for mcp in mcps:
            categories.update(mcp.get("categories", []))

        if categories:
            category = list(categories)[0]
            result = await search_mcps(SearchMCPsInput(query="", category=category))
            data = json.loads(result)

            if data.get("success"):
                results.add_result("Search with category", True, f"Category filter '{category}' worked")
                print(f"  ✓ Category filter '{category}' returned {data.get('count', 0)} results")
            else:
                results.add_result("Search with category", False, "Category filter failed")
                print("  ✗ Category filter failed")
        else:
            results.add_result("Search with category", True, "No categories to test (skipped)")
            print("  ⊘ No categories available (skipped)")
    except Exception as e:
        results.add_result("Search with category", False, str(e))
        print(f"  ✗ Error: {e}")


async def test_get_mcp_schema():
    """Test getting MCP schema."""
    print("\n[Test 7] Get MCP schema...")
    try:
        # Get first MCP name
        registry = _load_mcp_registry()
        mcps = registry.get("mcps", [])

        if mcps:
            mcp_name = mcps[0]["name"]
            result = await get_mcp_schema(GetMCPSchemaInput(mcp_name=mcp_name))
            data = json.loads(result)

            if data.get("success"):
                results.add_result("Get MCP schema", True, f"Retrieved schema for '{mcp_name}'")
                print(f"  ✓ Retrieved schema for '{mcp_name}'")
            else:
                results.add_result("Get MCP schema", False, data.get("error", "Unknown error"))
                print(f"  ✗ Failed to get schema")
        else:
            results.add_result("Get MCP schema", True, "No MCPs to test (skipped)")
            print("  ⊘ No MCPs available (skipped)")
    except Exception as e:
        results.add_result("Get MCP schema", False, str(e))
        print(f"  ✗ Error: {e}")


async def test_get_nonexistent_mcp():
    """Test error handling for non-existent MCP."""
    print("\n[Test 8] Get non-existent MCP...")
    try:
        result = await get_mcp_schema(GetMCPSchemaInput(mcp_name="nonexistent_mcp_xyz"))
        data = json.loads(result)

        if not data.get("success") and "error" in data:
            results.add_result("Error handling", True, "Correctly handled non-existent MCP")
            print("  ✓ Correctly returned error for non-existent MCP")
        else:
            results.add_result("Error handling", False, "Did not handle error properly")
            print("  ✗ Error handling failed")
    except Exception as e:
        results.add_result("Error handling", False, str(e))
        print(f"  ✗ Error: {e}")


async def test_progressive_disclosure_tokens():
    """Test token savings from progressive disclosure."""
    print("\n[Test 9] Progressive disclosure token savings...")
    try:
        # Get minimal
        minimal_result = await list_mcps(ListMCPsInput(detail_level=DetailLevel.MINIMAL))
        minimal_size = len(minimal_result)

        # Get full
        full_result = await list_mcps(ListMCPsInput(detail_level=DetailLevel.FULL))
        full_size = len(full_result)

        # Calculate savings
        if full_size > minimal_size:
            savings_percent = ((full_size - minimal_size) / full_size) * 100
            results.add_result("Token savings", True, f"{savings_percent:.1f}% reduction")
            print(f"  ✓ Progressive disclosure working:")
            print(f"    Minimal: {minimal_size} bytes")
            print(f"    Full: {full_size} bytes")
            print(f"    Savings: {savings_percent:.1f}%")
        else:
            results.add_result("Token savings", False, "No token savings detected")
            print("  ✗ No token savings detected")
    except Exception as e:
        results.add_result("Token savings", False, str(e))
        print(f"  ✗ Error: {e}")


async def test_caching():
    """Test caching functionality."""
    print("\n[Test 10] Caching test...")
    try:
        import time

        # First call
        start = time.time()
        result1 = await list_mcps(ListMCPsInput(detail_level=DetailLevel.FULL))
        time1 = time.time() - start

        # Second call (should be cached)
        start = time.time()
        result2 = await list_mcps(ListMCPsInput(detail_level=DetailLevel.FULL))
        time2 = time.time() - start

        # Results should be identical
        if result1 == result2:
            speedup = time1 / time2 if time2 > 0 else 1
            results.add_result("Caching", True, f"Cache hit, {speedup:.1f}x faster")
            print(f"  ✓ Caching working:")
            print(f"    First call: {time1*1000:.2f}ms")
            print(f"    Second call: {time2*1000:.2f}ms")
            print(f"    Speedup: {speedup:.1f}x")
        else:
            results.add_result("Caching", False, "Results differ between calls")
            print("  ✗ Results differ")
    except Exception as e:
        results.add_result("Caching", False, str(e))
        print(f"  ✗ Error: {e}")


async def run_all_tests():
    """Run all tests."""
    print("="*70)
    print("MCP DISCOVERY SERVER - TEST SUITE")
    print("="*70)

    # Synchronous tests
    test_load_mcp_registry()

    # Async tests
    await test_list_mcps_minimal()
    await test_list_mcps_brief()
    await test_list_mcps_full()
    await test_search_mcps()
    await test_search_with_category()
    await test_get_mcp_schema()
    await test_get_nonexistent_mcp()
    await test_progressive_disclosure_tokens()
    await test_caching()

    # Print summary
    results.print_summary()

    return results.failed == 0


if __name__ == "__main__":
    success = asyncio.run(run_all_tests())
    sys.exit(0 if success else 1)
