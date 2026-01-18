"""
Test runner script for Bedrock Content Summarizer

This script runs all tests and provides a summary of results.
"""

import subprocess
import sys

def run_tests():
    """Run all tests and display results"""
    print("=" * 70)
    print("Running Bedrock Content Summarizer Tests")
    print("=" * 70)
    print()
    
    # Run pytest
    result = subprocess.run(
        [sys.executable, "-m", "pytest", "tests/", "-v", "--tb=short"],
        capture_output=False
    )
    
    print()
    print("=" * 70)
    if result.returncode == 0:
        print("✅ All tests passed!")
    else:
        print("❌ Some tests failed. Please review the output above.")
    print("=" * 70)
    
    return result.returncode

if __name__ == "__main__":
    sys.exit(run_tests())
