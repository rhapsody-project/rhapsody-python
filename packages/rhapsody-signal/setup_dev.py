#!/usr/bin/env python3
"""
Development setup script for Rhapsody Signal.

This script helps set up the development environment and run tests.
"""

import os
import sys
import subprocess
import argparse
from pathlib import Path


def run_command(command, description):
    """Run a command and handle errors."""
    print(f"🔄 {description}...")
    print(f"   Command: {command}")
    
    try:
        result = subprocess.run(command, shell=True, check=True, capture_output=True, text=True)
        print(f"✅ {description} completed successfully")
        if result.stdout:
            print(f"   Output: {result.stdout.strip()}")
        return True
    except subprocess.CalledProcessError as e:
        print(f"❌ {description} failed")
        print(f"   Error: {e}")
        if e.stdout:
            print(f"   Stdout: {e.stdout}")
        if e.stderr:
            print(f"   Stderr: {e.stderr}")
        return False


def install_dependencies():
    """Install development dependencies."""
    print("📦 Installing development dependencies...")
    
    # Install the package in development mode
    if not run_command("pip install -e .", "Installing package in development mode"):
        return False
    
    # Install development dependencies
    if not run_command("pip install -e .[dev]", "Installing development dependencies"):
        return False
    
    return True


def run_tests():
    """Run the test suite."""
    print("🧪 Running tests...")
    
    if not run_command("python -m pytest rhapsody_signal/tests/ -v", "Running tests"):
        return False
    
    return True


def run_linting():
    """Run code linting and formatting checks."""
    print("🔍 Running code quality checks...")
    
    # Check code formatting
    if not run_command("black --check .", "Checking code formatting"):
        print("   💡 Run 'black .' to format code")
        return False
    
    # Check import sorting
    if not run_command("isort --check-only .", "Checking import sorting"):
        print("   💡 Run 'isort .' to sort imports")
        return False
    
    # Run flake8
    if not run_command("flake8 .", "Running flake8"):
        return False
    
    return True


def format_code():
    """Format code using black and isort."""
    print("🎨 Formatting code...")
    
    if not run_command("black .", "Formatting code with black"):
        return False
    
    if not run_command("isort .", "Sorting imports with isort"):
        return False
    
    return True


def run_examples():
    """Run the example scripts."""
    print("🚀 Running examples...")
    
    examples_dir = Path("examples")
    if not examples_dir.exists():
        print("   ⚠️  Examples directory not found")
        return True
    
    for example_file in examples_dir.glob("*.py"):
        print(f"   📝 Running {example_file.name}...")
        if not run_command(f"python {example_file}", f"Running {example_file.name}"):
            print(f"   ❌ Failed to run {example_file.name}")
            return False
    
    return True


def main():
    """Main function."""
    parser = argparse.ArgumentParser(description="Rhapsody Signal Development Setup")
    parser.add_argument("--install", action="store_true", help="Install dependencies")
    parser.add_argument("--test", action="store_true", help="Run tests")
    parser.add_argument("--lint", action="store_true", help="Run linting")
    parser.add_argument("--format", action="store_true", help="Format code")
    parser.add_argument("--examples", action="store_true", help="Run examples")
    parser.add_argument("--all", action="store_true", help="Run all checks")
    
    args = parser.parse_args()
    
    # If no specific action is specified, run all
    if not any([args.install, args.test, args.lint, args.format, args.examples, args.all]):
        args.all = True
    
    print("🚀 Rhapsody Signal - Development Setup")
    print("=" * 50)
    
    success = True
    
    if args.install or args.all:
        success &= install_dependencies()
    
    if args.format or args.all:
        success &= format_code()
    
    if args.lint or args.all:
        success &= run_linting()
    
    if args.test or args.all:
        success &= run_tests()
    
    if args.examples or args.all:
        success &= run_examples()
    
    if success:
        print("\n✅ All operations completed successfully!")
        return 0
    else:
        print("\n❌ Some operations failed. Check the output above for details.")
        return 1


if __name__ == "__main__":
    sys.exit(main())
