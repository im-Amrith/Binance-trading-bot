#!/usr/bin/env python3
import subprocess
import sys
import os
import time

# Ensure we can use rich for printing the test results matrix if installed
try:
    from rich.console import Console
    from rich.table import Table
    console = Console()
except ImportError:
    # Fallback to standard print if rich isn't accessible globally
    class Console:
        def print(self, text, style=None): print(text)
    console = Console()

# Configuration
TARGET_SCRIPT = "main.py"
LOG_FILE = "trading_bot.log"

# Define our automated Test Matrix
TEST_CASES = [
    # --- HAPPY PATHS (CLI Executions) ---
    {
        "id": "TC-01",
        "name": "Market BUY (Full CLI)",
        "args": ["trade", "BTCUSDT", "BUY", "0.001", "--order-type", "MARKET"],
        "input": None,
        "expect_fail": False,
        "contains": "Order Execution Summary"
    },
    {
        "id": "TC-02",
        "name": "Market SELL (Minimal Flags)",
        "args": ["trade", "BTCUSDT", "SELL", "0.001", "-t", "MARKET"],
        "input": None,
        "expect_fail": False,
        "contains": "Order Execution Summary"
    },
    {
        "id": "TC-03",
        "name": "Limit BUY (Far below market)",
        "args": ["trade", "BTCUSDT", "BUY", "0.001", "--order-type", "LIMIT", "--price", "45000"],
        "input": None,
        "expect_fail": False,
        "contains": "LIMIT"
    },
    {
        "id": "TC-04",
        "name": "Limit SELL (Far above market)",
        "args": ["trade", "BTCUSDT", "SELL", "0.001", "--order-type", "LIMIT", "--price", "160000"],
        "input": None,
        "expect_fail": False,
        "contains": "LIMIT"
    },
    {
        "id": "TC-05",
        "name": "Stop-Market BUY (Stop above market)",
        "args": ["trade", "BTCUSDT", "BUY", "0.001", "--order-type", "STOP_MARKET", "--stop-price", "130000"],
        "input": None,
        "expect_fail": False,
        "contains": "STOP_MARKET"
    },
    {
        "id": "TC-06",
        "name": "Stop-Market SELL (Stop below market)",
        "args": ["trade", "BTCUSDT", "SELL", "0.001", "--order-type", "STOP_MARKET", "--stop-price", "45000"],
        "input": None,
        "expect_fail": False,
        "contains": "STOP_MARKET"
    },
    
    # --- INTERACTIVE WIZARD TESTS (Simulated STDIN) ---
    {
        "id": "TC-07",
        "name": "Interactive Wizard - MARKET",
        "args": ["trade"],
        "input": "BTCUSDT\nBUY\nMARKET\n0.001\n",
        "expect_fail": False,
        "contains": "Order Execution Summary"
    },
    {
        "id": "TC-08",
        "name": "Interactive Wizard - LIMIT",
        "args": ["trade"],
        "input": "BTCUSDT\nBUY\nLIMIT\n0.001\n40000\n",
        "expect_fail": False,
        "contains": "LIMIT"
    },
    {
        "id": "TC-09",
        "name": "Interactive Wizard - STOP_MARKET",
        "args": ["trade"],
        "input": "BTCUSDT\nSELL\nSTOP_MARKET\n0.001\n45000\n",
        "expect_fail": False,
        "contains": "STOP_MARKET"
    },
    {
        "id": "TC-10",
        "name": "Hybrid CLI + Wizard",
        "args": ["trade", "BTCUSDT", "BUY", "0.001"],
        "input": "MARKET\n",
        "expect_fail": False,
        "contains": "Order Execution Summary"
    },

    # --- VALIDATION PATHS (Must block API and display explicit error) ---
    {
        "id": "TC-11",
        "name": "LIMIT without price (CLI)",
        "args": ["trade", "BTCUSDT", "BUY", "0.001", "--order-type", "LIMIT"],
        "input": None,
        "expect_fail": True,
        "contains": "price"
    },
    {
        "id": "TC-12",
        "name": "STOP_MARKET without stop price (CLI)",
        "args": ["trade", "BTCUSDT", "BUY", "0.001", "--order-type", "STOP_MARKET"],
        "input": None,
        "expect_fail": True,
        "contains": "stop_price"
    },
    {
        "id": "TC-13",
        "name": "Invalid side validation",
        "args": ["trade", "BTCUSDT", "HOLD", "0.001", "--order-type", "MARKET"],
        "input": None,
        "expect_fail": True,
        "contains": "side"
    },
    {
        "id": "TC-14",
        "name": "Invalid order type validation",
        "args": ["trade", "BTCUSDT", "BUY", "0.001", "--order-type", "STOP_LIMIT"],
        "input": None,
        "expect_fail": True,
        "contains": "order type"
    },
    {
        "id": "TC-15",
        "name": "Non-positive quantity validation",
        "args": ["trade", "BTCUSDT", "BUY", "0", "--order-type", "MARKET"],
        "input": None,
        "expect_fail": True,
        "contains": "quantity"
    },
    {
        "id": "TC-16",
        "name": "Invalid stop price validation",
        "args": ["trade", "BTCUSDT", "BUY", "0.001", "--order-type", "STOP_MARKET", "--stop-price", "0"],
        "input": None,
        "expect_fail": True,
        "contains": "stop price"
    }
]

def run_single_test(tc):
    cmd = [sys.executable, TARGET_SCRIPT] + tc["args"]
    
    # Setup execution environment tracking
    stdin_data = tc["input"]
    
    try:
        res = subprocess.run(
            cmd,
            input=stdin_data,
            capture_output=True,
            text=True,
            timeout=15  # Avoid infinite stalls if a prompt hangs
        )
        
        combined_output = res.stdout + res.stderr
        output_lower = combined_output.lower()
        keyword_match = tc["contains"].lower() in output_lower
        
        # Check success states based on expected outcome types
        if tc["expect_fail"]:
            # Validation layers should cleanly print errors and stop execution
            passed = keyword_match and (res.returncode != 0 or "error" in output_lower)
        else:
            passed = keyword_match and res.returncode == 0
            
        return passed, combined_output
    except subprocess.TimeoutExpired:
        return False, "TIMEOUT: Process stayed open waiting for input or server acknowledgment."
    except Exception as e:
        return False, f"EXECUTION ERROR: {str(e)}"

def main():
    if not os.path.exists(TARGET_SCRIPT):
        console.print(f"[bold red]Error:[/] Could not locate {TARGET_SCRIPT} in the current folder.", style="bold red")
        sys.exit(1)

    console.print("[bold cyan]=== Launching Automated Project Evaluation Suite ===\n[/]")
    
    results = []
    
    for tc in TEST_CASES:
        console.print(f"[yellow]Running {tc['id']}: {tc['name']}...[/]")
        passed, output = run_single_test(tc)
        results.append((tc['id'], tc['name'], passed))
        
        # Add brief pacing delay between requests to remain friendly to rate limits
        if not tc["expect_fail"]:
            time.sleep(1.5)

    # --- Displaying Output Matrix ---
    print("\n")
    if 'Table' in globals():
        table = Table(title="Grading Criteria Verification Summary")
        table.add_column("Test ID", justify="center", style="cyan")
        table.add_column("Test Case Name", justify="left")
        table.add_column("Verification Status", justify="center")

        for tc_id, name, passed in results:
            status = "[bold green]PASS[/]" if passed else "[bold red]FAIL[/]"
            table.add_row(tc_id, name, status)
        console.print(table)
    else:
        print(f"{'Test ID':<10} | {'Test Case Name':<40} | {'Status'}")
        print("-" * 65)
        for tc_id, name, passed in results:
            status = "PASS" if passed else "FAIL"
            print(f"{tc_id:<10} | {name:<40} | {status}")

if __name__ == "__main__":
    main()