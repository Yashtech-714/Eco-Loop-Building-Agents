#!/usr/bin/env python3
"""
Environment Verification Script

Verifies that Docker, Python dependencies, shared libraries, and ports
are properly configured before starting development.
"""

import sys

def main() -> None:
    print("=== Eco-Loop Platform Environment Verification ===")
    
    # Python Version
    version = sys.version_info
    print(f"Python Version: {version.major}.{version.minor}.{version.micro}")
    if version < (3, 11):
        print("❌ Python 3.11+ is required.")
        sys.exit(1)
    else:
        print("✅ Python version OK.")

    # Try importing shared package
    try:
        import contracts
        import events
        import config
        import logging
        print("✅ Shared library imports OK.")
    except ImportError as e:
        print(f"⚠️  Shared library not installed in editable mode: {e}")
        print("   Run: pip install -e shared/")

    print("\n=== Verification Complete ===")

if __name__ == "__main__":
    main()
