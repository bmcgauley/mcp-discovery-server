#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Simple Test Suite for MCP Discovery Server
Tests core functionality without Unicode characters for Windows compatibility.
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
    _load_mcp_registry
)


def print_test(name, passed, message=""):
    """Print test result."""
    status = "[PASS]" if passed else "[FAIL]"
    print(f"{status} {name}")
    if message:
        print(f"      {message}")


async def main():
    """Run all tests."""
    print("="*70)
    print("MCP DISCOVERY SERVER - SIMPLE TEST SUITE")
    print("="*70)

    passed = 0
    failed = 0

    # Test 1: Load registry
    print("\n[Test 1] Load MCP Registry")
    try:
        registry = _load_mcp_registry()
        mcps = registry.get("mcps", [])
        if len(mcps) > 0:
            print_test("Load Registry", True, f"Found {len(mcps)} MCPs")
            for mcp in mcps:
                print(f"      - {mcp['name']} ({mcp['language']})")
            passed += 1
        else:
            print_test("Load Registry", False, "No MCPs found")
            failed += 1
    except Exception as e:
        print_test("Load Registry", False, str(e))
        failed += 1

    # Test 2: List minimal
    print("\n[Test 2] List MCPs (minimal)")
    try:
        result = await list_mcps(ListMCPsInput(detail_level=DetailLevel.MINIMAL))
        data = json.loads(result)
        if isinstance(data, list) and len(data) > 0:
            print_test("List Minimal", True, f"{len(data)} MCPs, {len(result)} bytes")
            print(f"      MCPs: {data}")
            passed += 1
        else:
            print_test("List Minimal", False, "Invalid response")
            failed += 1
    except Exception as e:
        print_test("List Minimal", False, str(e))
        failed += 1

    # Test 3: List brief
    print("\n[Test 3] List MCPs (brief)")
    try:
        result = await list_mcps(ListMCPsInput(detail_level=DetailLevel.BRIEF))
        data = json.loads(result)
        if isinstance(data, list) and len(data) > 0:
            print_test("List Brief", True, f"{len(data)} MCPs, {len(result)} bytes")
            passed += 1
        else:
            print_test("List Brief", False, "Invalid response")
            failed += 1
    except Exception as e:
        print_test("List Brief", False, str(e))
        failed += 1

    # Test 4: List full
    print("\n[Test 4] List MCPs (full)")
    try:
        result = await list_mcps(ListMCPsInput(detail_level=DetailLevel.FULL))
        data = json.loads(result)
        if isinstance(data, list) and len(data) > 0:
            print_test("List Full", True, f"{len(data)} MCPs, {len(result)} bytes")
            passed += 1
        else:
            print_test("List Full", False, "Invalid response")
            failed += 1
    except Exception as e:
        print_test("List Full", False, str(e))
        failed += 1

    # Test 5: Search
    print("\n[Test 5] Search MCPs")
    try:
        result = await search_mcps(SearchMCPsInput(query="web"))
        data = json.loads(result)
        if data.get("success"):
            print_test("Search", True, f"Found {data.get('count', 0)} results")
            passed += 1
        else:
            print_test("Search", False, data.get("error", "No results"))
            failed += 1
    except Exception as e:
        print_test("Search", False, str(e))
        failed += 1

    # Test 6: Get schema
    print("\n[Test 6] Get MCP Schema")
    try:
        registry = _load_mcp_registry()
        mcps = registry.get("mcps", [])
        if mcps:
            mcp_name = mcps[0]["name"]
            result = await get_mcp_schema(GetMCPSchemaInput(mcp_name=mcp_name))
            data = json.loads(result)
            if data.get("success"):
                print_test("Get Schema", True, f"Retrieved schema for '{mcp_name}'")
                passed += 1
            else:
                print_test("Get Schema", False, data.get("error", "Failed"))
                failed += 1
        else:
            print_test("Get Schema", True, "Skipped (no MCPs)")
            passed += 1
    except Exception as e:
        print_test("Get Schema", False, str(e))
        failed += 1

    # Test 7: Token savings
    print("\n[Test 7] Token Savings Analysis")
    try:
        minimal = await list_mcps(ListMCPsInput(detail_level=DetailLevel.MINIMAL))
        full = await list_mcps(ListMCPsInput(detail_level=DetailLevel.FULL))

        minimal_size = len(minimal)
        full_size = len(full)

        if full_size > minimal_size:
            savings = ((full_size - minimal_size) / full_size) * 100
            print_test("Token Savings", True, f"{savings:.1f}% reduction")
            print(f"      Minimal: {minimal_size} bytes")
            print(f"      Full: {full_size} bytes")
            passed += 1
        else:
            print_test("Token Savings", False, "No savings detected")
            failed += 1
    except Exception as e:
        print_test("Token Savings", False, str(e))
        failed += 1

    # Test 8: Error handling
    print("\n[Test 8] Error Handling")
    try:
        result = await get_mcp_schema(GetMCPSchemaInput(mcp_name="nonexistent_xyz"))
        data = json.loads(result)
        if not data.get("success") and "error" in data:
            print_test("Error Handling", True, "Correctly handled non-existent MCP")
            passed += 1
        else:
            print_test("Error Handling", False, "Error not handled properly")
            failed += 1
    except Exception as e:
        print_test("Error Handling", False, str(e))
        failed += 1

    # Summary
    print("\n" + "="*70)
    print("TEST SUMMARY")
    print("="*70)
    print(f"Total Tests: {passed + failed}")
    print(f"Passed: {passed}")
    print(f"Failed: {failed}")
    if passed + failed > 0:
        success_rate = (passed / (passed + failed)) * 100
        print(f"Success Rate: {success_rate:.1f}%")
    print("="*70)

    return failed == 0


if __name__ == "__main__":
    success = asyncio.run(main())
    sys.exit(0 if success else 1)
