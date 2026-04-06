"""
recursion_module.py
===================
Model layer — Algorithm Analysis and Simulation Toolkit
Developer 2: Algorithm & Data Structure Specialist

Implements three recursive algorithms with full call-trace logging.
Every function records each recursive call, base-case trigger, and
propagating return value so the UI can display the complete call stack.

Algorithms
──────────
  • Factorial      — n!  with depth-indented call trace
  • Fibonacci      — F(n) with memoization and memo-hit logging
  • Tower of Hanoi — disk move sequence with recursive call structure

Public API
──────────
  run_factorial(n)                        → RecursionResult
  run_fibonacci(n)                        → RecursionResult
  run_hanoi(n, src="A", tgt="C", aux="B") → RecursionResult

RecursionResult contract (consumed by RecursionController and RecursionView)
────────────────────────────────────────────────────────────────────────────
  {
      "result"  : int | None,   # final computed value
      "steps"   : list[str],   # full call trace, shown line-by-line in UI
      "time_ms" : float,
  }
"""

from __future__ import annotations

import time


# ─────────────────────────────────────────────────────────────────────────────
#  Internal helpers
# ─────────────────────────────────────────────────────────────────────────────

def _indent(depth: int) -> str:
    """Return a tree-style indent string for a given recursion depth."""
    return "│  " * depth


def _validate_non_negative_int(n, label: str = "n") -> str | None:
    """
    Return an error message string if n is invalid, else None.
    Centralises input guards so each public function stays clean.
    """
    if not isinstance(n, int) or isinstance(n, bool):
        return f"ERROR: {label} must be an integer."
    if n < 0:
        return f"ERROR: {label} must be ≥ 0, got {n}."
    return None


# ═══════════════════════════════════════════════════════════════════════════════
#  ALGORITHM 1 — Factorial
# ═══════════════════════════════════════════════════════════════════════════════

def _factorial_trace(n: int, depth: int, log: list[str]) -> int:
    """
    Recursive factorial with depth-indented call logging.

    Base case  : n ≤ 1  →  return 1
    Recursive  : n * factorial(n-1)

    Parameters
    ----------
    n     : Current value being computed.
    depth : Current recursion depth (drives indentation).
    log   : Shared list that accumulates trace lines.

    Returns
    -------
    int   n!
    """
    pad = _indent(depth)
    log.append(f"{pad}→  CALL     factorial({n})   [depth = {depth}]")

    if n <= 1:
        log.append(f"{pad}   BASE CASE  →  factorial({n}) = 1")
        log.append(f"{pad}←  RETURN   1")
        return 1

    sub    = _factorial_trace(n - 1, depth + 1, log)
    result = n * sub

    log.append(f"{pad}   factorial({n}) = {n} × factorial({n-1})")
    log.append(f"{pad}                  = {n} × {sub}")
    log.append(f"{pad}                  = {result}")
    log.append(f"{pad}←  RETURN   {result}")
    return result


def run_factorial(n: int) -> dict:
    """
    Compute n! and return a full call-trace log.

    Parameters
    ----------
    n : int   Non-negative integer.  Values > 170 overflow float; capped at 20
              to keep the trace readable in the UI.

    Returns
    -------
    RecursionResult dict.
    """
    err = _validate_non_negative_int(n)
    if err:
        return {"result": None, "steps": [err], "time_ms": 0.0}
    if n > 20:
        return {
            "result": None,
            "steps": [f"ERROR: n={n} is too large for a readable trace. Use ≤ 20."],
            "time_ms": 0.0,
        }

    log: list[str] = []
    log.append("╔══════════════════════════════════════════╗")
    log.append("║            FACTORIAL TRACE               ║")
    log.append("╚══════════════════════════════════════════╝")
    log.append(f"  Computing  {n}!")
    log.append("")

    t_start = time.perf_counter()
    result  = _factorial_trace(n, depth=0, log=log)
    elapsed = (time.perf_counter() - t_start) * 1_000

    log.append("")
    log.append("═" * 46)
    log.append(f"  FINAL RESULT :  {n}! = {result}")

    return {
        "result":  result,
        "steps":   log,
        "time_ms": round(elapsed, 4),
    }


# ═══════════════════════════════════════════════════════════════════════════════
#  ALGORITHM 2 — Fibonacci  (memoized)
# ═══════════════════════════════════════════════════════════════════════════════

def _fibonacci_trace(n: int, depth: int, memo: dict, log: list[str]) -> int:
    """
    Memoized recursive Fibonacci with depth-indented call logging.

    Base cases : F(0) = 0, F(1) = 1
    Recursive  : F(n) = F(n-1) + F(n-2)
    Memo hit   : If F(n) already computed, return cached value immediately.

    Parameters
    ----------
    n     : Term to compute.
    depth : Current recursion depth.
    memo  : Shared memoization dictionary.
    log   : Shared trace list.

    Returns
    -------
    int   F(n)
    """
    pad = _indent(depth)
    log.append(f"{pad}→  CALL     fibonacci({n})   [depth = {depth}]")

    # Memo hit — avoid redundant recomputation
    if n in memo:
        log.append(f"{pad}   MEMO HIT   →  fibonacci({n}) = {memo[n]}")
        log.append(f"{pad}←  RETURN   {memo[n]}")
        return memo[n]

    # Base cases
    if n == 0:
        memo[0] = 0
        log.append(f"{pad}   BASE CASE  →  fibonacci(0) = 0")
        log.append(f"{pad}←  RETURN   0")
        return 0
    if n == 1:
        memo[1] = 1
        log.append(f"{pad}   BASE CASE  →  fibonacci(1) = 1")
        log.append(f"{pad}←  RETURN   1")
        return 1

    log.append(f"{pad}   fibonacci({n}) = fibonacci({n-1}) + fibonacci({n-2})")

    left  = _fibonacci_trace(n - 1, depth + 1, memo, log)
    right = _fibonacci_trace(n - 2, depth + 1, memo, log)

    result   = left + right
    memo[n]  = result

    log.append(f"{pad}   fibonacci({n}) = {left} + {right} = {result}")
    log.append(f"{pad}←  RETURN   {result}")
    return result


def run_fibonacci(n: int) -> dict:
    """
    Compute F(n) and return a memoized call-trace log.

    Parameters
    ----------
    n : int   Non-negative integer.  Capped at 30 to keep the trace readable.

    Returns
    -------
    RecursionResult dict.
    """
    err = _validate_non_negative_int(n)
    if err:
        return {"result": None, "steps": [err], "time_ms": 0.0}
    if n > 30:
        return {
            "result": None,
            "steps": [f"ERROR: n={n} produces too many trace lines. Use ≤ 30."],
            "time_ms": 0.0,
        }

    log:  list[str] = []
    memo: dict      = {}

    log.append("╔══════════════════════════════════════════╗")
    log.append("║            FIBONACCI TRACE               ║")
    log.append("╚══════════════════════════════════════════╝")
    log.append(f"  Computing  fibonacci({n})")
    log.append("  (Memoization enabled — repeated subproblems return instantly)")
    log.append("")

    t_start = time.perf_counter()
    result  = _fibonacci_trace(n, depth=0, memo=memo, log=log)
    elapsed = (time.perf_counter() - t_start) * 1_000

    # Build the sequence from cached memo values
    sequence = [memo.get(i, 0) for i in range(n + 1)]

    log.append("")
    log.append("═" * 46)
    log.append(f"  FINAL RESULT :  fibonacci({n}) = {result}")
    log.append(f"  Sequence     :  {sequence}")

    return {
        "result":  result,
        "steps":   log,
        "time_ms": round(elapsed, 4),
    }


# ═══════════════════════════════════════════════════════════════════════════════
#  ALGORITHM 3 — Tower of Hanoi
# ═══════════════════════════════════════════════════════════════════════════════

def _hanoi_trace(
    n: int, src: str, tgt: str, aux: str,
    depth: int, log: list[str], move_count: list[int],
) -> None:
    """
    Recursive Tower of Hanoi with full call and move logging.

    Base case : n = 1  →  move disk directly from src to tgt.
    Recursive :
        Step A — move (n-1) disks from src to aux (using tgt)
        Step B — move disk n from src to tgt
        Step C — move (n-1) disks from aux to tgt (using src)

    Parameters
    ----------
    n          : Number of disks in this sub-problem.
    src        : Source peg label.
    tgt        : Target peg label.
    aux        : Auxiliary peg label.
    depth      : Current recursion depth (drives indentation).
    log        : Shared trace list.
    move_count : Single-element list acting as a mutable integer counter.
    """
    pad = _indent(depth)
    log.append(f"{pad}→  CALL     hanoi(n={n}, {src} → {tgt} via {aux})   [depth = {depth}]")

    if n == 1:
        move_count[0] += 1
        log.append(f"{pad}   BASE CASE  →  Move disk 1 :  {src}  ──►  {tgt}")
        log.append(f"{pad}   ★  MOVE #{move_count[0]:>3} :  disk 1   {src}  ──►  {tgt}")
        log.append(f"{pad}←  RETURN")
        return

    # Step A — clear the top (n-1) disks to the auxiliary peg
    log.append(f"{pad}   STEP A :  Move {n-1} disk(s)  {src} → {aux}  (using {tgt})")
    _hanoi_trace(n - 1, src, aux, tgt, depth + 1, log, move_count)

    # Move the largest disk
    move_count[0] += 1
    log.append(f"{pad}   ★  MOVE #{move_count[0]:>3} :  disk {n}   {src}  ──►  {tgt}")

    # Step B — move the (n-1) disks from auxiliary to target
    log.append(f"{pad}   STEP B :  Move {n-1} disk(s)  {aux} → {tgt}  (using {src})")
    _hanoi_trace(n - 1, aux, tgt, src, depth + 1, log, move_count)

    log.append(f"{pad}←  RETURN   hanoi(n={n}) complete")


def run_hanoi(n: int, src: str = "A", tgt: str = "C", aux: str = "B") -> dict:
    """
    Solve Tower of Hanoi for n disks and return the full move trace.

    Parameters
    ----------
    n   : int   Number of disks (1 – 15).  2ⁿ - 1 moves are required.
    src : str   Source peg label      (default "A").
    tgt : str   Target peg label      (default "C").
    aux : str   Auxiliary peg label   (default "B").

    Returns
    -------
    RecursionResult dict.
    """
    if not isinstance(n, int) or isinstance(n, bool) or n < 1:
        return {
            "result": None,
            "steps":  ["ERROR: Number of disks must be a positive integer ≥ 1."],
            "time_ms": 0.0,
        }
    if n > 15:
        return {
            "result": None,
            "steps":  [
                f"ERROR: n={n} would require {2**n - 1:,} moves.",
                "Maximum is 15 disks to keep the trace readable.",
            ],
            "time_ms": 0.0,
        }

    log:        list[str]  = []
    move_count: list[int]  = [0]

    log.append("╔══════════════════════════════════════════╗")
    log.append("║         TOWER OF HANOI TRACE             ║")
    log.append("╚══════════════════════════════════════════╝")
    log.append(f"  Disks  : {n}")
    log.append(f"  Source : {src}   Target : {tgt}   Auxiliary : {aux}")
    log.append(f"  Moves  : 2ⁿ - 1 = {2**n - 1}")
    log.append("")

    t_start = time.perf_counter()
    _hanoi_trace(n, src, tgt, aux, depth=0, log=log, move_count=move_count)
    elapsed = (time.perf_counter() - t_start) * 1_000

    log.append("")
    log.append("═" * 46)
    log.append(f"  FINAL RESULT :  Moved {n} disk(s) in {move_count[0]} move(s)")

    return {
        "result":  move_count[0],
        "steps":   log,
        "time_ms": round(elapsed, 4),
    }


# ─────────────────────────────────────────────────────────────────────────────
#  Quick self-test  (python recursion_module.py)
# ─────────────────────────────────────────────────────────────────────────────

if __name__ == "__main__":
    print("=" * 50)
    print("  recursion_module.py — self-test")
    print("=" * 50)

    for label, result in [
        ("Factorial(6)",  run_factorial(6)),
        ("Fibonacci(7)",  run_fibonacci(7)),
        ("Hanoi(3)",      run_hanoi(3)),
    ]:
        print(f"\n{'─'*50}")
        print(f"  {label}")
        print(f"{'─'*50}")
        print("\n".join(result["steps"]))
        print(f"\n  time_ms : {result['time_ms']}")

    # Correctness checks
    assert run_factorial(6)["result"] == 720,   "Factorial failed"
    assert run_fibonacci(7)["result"] == 13,    "Fibonacci failed"
    assert run_hanoi(3)["result"]     == 7,     "Hanoi failed"
    print("\n  ✅  All correctness assertions passed.")
