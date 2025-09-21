#!/usr/bin/env python3
"""
Quick CLI Test - Just the essentials
"""

import subprocess


def run_cmd(args, description):
    """Run a command and show results nicely."""
    cmd = ["uv", "run", "python", "src/Python02/main.py"] + args
    print(f"\n🔍 {description}")
    print(f"💻 {' '.join(cmd)}")
    print("-" * 50)

    try:
        result = subprocess.run(cmd, text=True, timeout=5)
        if result.returncode == 0:
            print("✅ SUCCESS")
        else:
            print("❌ FAILED")
    except Exception as e:
        print(f"❌ ERROR: {e}")

    print("-" * 50)


def main():
    print("🎯 QUICK CLI TEST")
    print("=" * 50)

    # Basic tests
    run_cmd(["status"], "1. Check app status")
    run_cmd(["--help"], "2. Show help")
    run_cmd(["task", "list"], "3. List tasks")
    run_cmd(["task", "stats"], "4. Show statistics")
    run_cmd(["task", "--help"], "5. Task help")

    print("\n✅ QUICK TEST COMPLETE!")
    print("For full testing, run: python test_cli.py")


if __name__ == "__main__":
    main()
