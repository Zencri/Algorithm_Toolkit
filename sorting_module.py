"""
sorting_module.py
=================
Model layer — Algorithm Analysis and Simulation Toolkit
Developer 1: System Architect & Sorting Lead

Provides three instrumented sorting algorithms and a benchmarking wrapper.
Every sort function tracks comparisons internally via a shared mutable counter
(a single-element list) so that nested / recursive calls accumulate correctly
without relying on global state or class instances.

Benchmarking wrapper contract
──────────────────────────────
benchmark(dataset, sort_fn)  →  BenchmarkResult (TypedDict)

    {
        "algorithm"   : str,          # human-readable algorithm name
        "input_size"  : int,          # number of elements in the dataset
        "time_ms"     : float,        # wall-clock time, rounded to 4 d.p.
        "comparisons" : int,          # element-to-element comparisons made
        "sorted_array": list[int],    # fully sorted output
    }

This dict is consumed directly by the Matplotlib visualisation layer.
"""

from __future__ import annotations

import time
import random
import functools
from typing import Callable, TypedDict


# ─────────────────────────────────────────────────────────────────────────────
#  Public type alias  (used by the Controller and View layers)
# ─────────────────────────────────────────────────────────────────────────────

class BenchmarkResult(TypedDict):
    algorithm:    str
    input_size:   int
    time_ms:      float
    comparisons:  int
    sorted_array: list[int]


# ─────────────────────────────────────────────────────────────────────────────
#  Internal counter helper
# ─────────────────────────────────────────────────────────────────────────────

class _Counter:
    """
    Lightweight mutable integer wrapper.

    Using an object instead of a bare `nonlocal` int lets us pass the same
    counter into any depth of recursive call without re-binding names.
    """
    __slots__ = ("value",)

    def __init__(self) -> None:
        self.value: int = 0

    def increment(self, n: int = 1) -> None:
        self.value += n

    def reset(self) -> None:
        self.value = 0


# ─────────────────────────────────────────────────────────────────────────────
#  Algorithm 1 — Bubble Sort   O(n²) time  ·  O(1) space
# ─────────────────────────────────────────────────────────────────────────────

def bubble_sort(data: list[int]) -> tuple[list[int], int]:
    """
    Iterative Bubble Sort with an early-exit optimisation.

    The inner loop counts every element comparison, including those that do
    NOT result in a swap.  The optimised flag means we stop early if a full
    pass produces no swaps (array is already sorted).

    Parameters
    ----------
    data : list[int]
        Input dataset.  The original list is NOT mutated.

    Returns
    -------
    sorted_array : list[int]
        A new, fully sorted list.
    comparisons : int
        Total element-to-element comparisons performed.

    Complexity
    ----------
    Best    O(n)   — already sorted, one clean pass
    Average O(n²)
    Worst   O(n²)  — reverse sorted
    Space   O(n)   — working copy only
    """
    arr: list[int] = data.copy()
    n = len(arr)
    counter = _Counter()

    for pass_num in range(n - 1):
        swapped = False

        # After each pass, the largest unsorted element has bubbled to its
        # final position, so we shrink the inner bound accordingly.
        for j in range(n - 1 - pass_num):
            counter.increment()          # one comparison about to happen
            if arr[j] > arr[j + 1]:
                arr[j], arr[j + 1] = arr[j + 1], arr[j]
                swapped = True

        if not swapped:
            # Already sorted — no further passes needed.
            break

    return arr, counter.value


# ─────────────────────────────────────────────────────────────────────────────
#  Algorithm 2 — Merge Sort   O(n log n) time  ·  O(n) space
# ─────────────────────────────────────────────────────────────────────────────

def merge_sort(data: list[int]) -> tuple[list[int], int]:
    """
    Recursive Merge Sort (top-down, stable).

    A single _Counter is created at the top level and threaded through every
    recursive call so the final `counter.value` reflects the total comparisons
    made across the entire sort — not just one merge step.

    Parameters
    ----------
    data : list[int]
        Input dataset.  The original list is NOT mutated.

    Returns
    -------
    sorted_array : list[int]
        A new, fully sorted list.
    comparisons : int
        Total element-to-element comparisons performed during merging.

    Complexity
    ----------
    Best    O(n log n)
    Average O(n log n)
    Worst   O(n log n)
    Space   O(n)  — temporary merge buffers
    """
    counter = _Counter()

    def _merge(left: list[int], right: list[int]) -> list[int]:
        """Merge two sorted halves, counting every element comparison."""
        result: list[int] = []
        i = j = 0
        while i < len(left) and j < len(right):
            counter.increment()
            if left[i] <= right[j]:   # '<=' preserves stability
                result.append(left[i])
                i += 1
            else:
                result.append(right[j])
                j += 1
        # Append remaining elements (no comparisons needed).
        result.extend(left[i:])
        result.extend(right[j:])
        return result

    def _sort(arr: list[int]) -> list[int]:
        """Recursively split until single-element lists, then merge."""
        if len(arr) <= 1:
            return arr
        mid = len(arr) // 2
        return _merge(_sort(arr[:mid]), _sort(arr[mid:]))

    sorted_arr = _sort(data.copy())
    return sorted_arr, counter.value


# ─────────────────────────────────────────────────────────────────────────────
#  Algorithm 3 — Quick Sort   O(n log n) avg  ·  O(log n) space
# ─────────────────────────────────────────────────────────────────────────────

def quick_sort(data: list[int]) -> tuple[list[int], int]:
    """
    In-place Quick Sort with median-of-three pivot selection.

    Pivot strategy: median of arr[lo], arr[mid], arr[hi].
    This significantly reduces the chance of worst-case O(n²) behaviour on
    already-sorted or reverse-sorted input — the pathological case for a
    naive last/first-element pivot.

    Parameters
    ----------
    data : list[int]
        Input dataset.  The original list is NOT mutated.

    Returns
    -------
    sorted_array : list[int]
        A new, fully sorted list (copy of `data`, sorted in-place internally).
    comparisons : int
        Total element-to-element comparisons performed during partitioning.

    Complexity
    ----------
    Best    O(n log n)
    Average O(n log n)
    Worst   O(n²)       — degenerate pivot (mitigated by median-of-three)
    Space   O(log n)    — recursion stack
    """
    arr: list[int] = data.copy()
    counter = _Counter()

    def _median_of_three(lo: int, hi: int) -> int:
        """
        Return the index of the median value among arr[lo], arr[mid], arr[hi].
        Also counts the two comparisons needed to find the median.
        """
        mid = (lo + hi) // 2
        # Sort the three candidate indices by value (2 comparisons).
        counter.increment(2)
        if arr[lo] > arr[mid]:
            arr[lo], arr[mid] = arr[mid], arr[lo]
        if arr[lo] > arr[hi]:
            arr[lo], arr[hi] = arr[hi], arr[lo]
        if arr[mid] > arr[hi]:
            arr[mid], arr[hi] = arr[hi], arr[mid]
        # arr[mid] is now the median — move it to hi-1 as the pivot slot.
        arr[mid], arr[hi - 1] = arr[hi - 1], arr[mid]
        return hi - 1

    def _partition(lo: int, hi: int) -> int:
        """
        Lomuto-style partition around the median-of-three pivot.
        Returns the final pivot index.
        """
        if hi - lo < 2:
            # Subarray has ≤ 2 elements; handle trivially.
            counter.increment()
            if arr[lo] > arr[hi]:
                arr[lo], arr[hi] = arr[hi], arr[lo]
            return lo

        pivot_idx = _median_of_three(lo, hi)
        pivot = arr[pivot_idx]
        i = lo

        for j in range(lo, hi):          # hi is the pivot slot, skip it
            counter.increment()
            if arr[j] <= pivot:
                arr[i], arr[j] = arr[j], arr[i]
                i += 1

        # Place pivot in its final sorted position.
        arr[i], arr[hi - 1] = arr[hi - 1], arr[i]
        return i

    def _sort(lo: int, hi: int) -> None:
        if lo < hi:
            p = _partition(lo, hi)
            _sort(lo, p - 1)
            _sort(p + 1, hi)

    if len(arr) > 1:
        _sort(0, len(arr) - 1)

    return arr, counter.value


# ─────────────────────────────────────────────────────────────────────────────
#  Registry — maps display names → sort functions
# ─────────────────────────────────────────────────────────────────────────────

#: Public registry consumed by the Controller to build UI option lists.
ALGORITHM_REGISTRY: dict[str, Callable[[list[int]], tuple[list[int], int]]] = {
    "Bubble Sort": bubble_sort,
    "Merge Sort":  merge_sort,
    "Quick Sort":  quick_sort,
}


# ─────────────────────────────────────────────────────────────────────────────
#  Benchmarking wrapper
# ─────────────────────────────────────────────────────────────────────────────

def benchmark(
    dataset: list[int],
    sort_fn: Callable[[list[int]], tuple[list[int], int]],
) -> BenchmarkResult:
    """
    Execute *sort_fn* on *dataset* and return a fully populated BenchmarkResult.

    The wrapper owns timing only — it delegates comparison counting entirely to
    the algorithm.  ``time.perf_counter`` is used because it offers the highest
    resolution monotonic clock available on all platforms.

    Parameters
    ----------
    dataset : list[int]
        Raw, unsorted input.  This list is never mutated.
    sort_fn : Callable
        Any function with the signature  ``(list[int]) -> (list[int], int)``.
        Both built-in algorithms and custom drop-ins satisfy this contract.

    Returns
    -------
    BenchmarkResult
        A TypedDict with keys:
        ``algorithm``, ``input_size``, ``time_ms``, ``comparisons``,
        ``sorted_array``.

    Raises
    ------
    TypeError
        If *dataset* is not a list, or *sort_fn* is not callable.
    ValueError
        If *dataset* is empty.

    Examples
    --------
    >>> import random
    >>> data = random.sample(range(10_000), 500)
    >>> result = benchmark(data, merge_sort)
    >>> result["algorithm"]
    'Merge Sort'
    >>> len(result["sorted_array"]) == 500
    True
    >>> result["sorted_array"] == sorted(data)
    True
    """
    # ── Guard clauses ──────────────────────────────────────────────────────────
    if not isinstance(dataset, list):
        raise TypeError(f"dataset must be a list, got {type(dataset).__name__!r}.")
    if not callable(sort_fn):
        raise TypeError(f"sort_fn must be callable, got {type(sort_fn).__name__!r}.")
    if len(dataset) == 0:
        raise ValueError("dataset must contain at least one element.")

    # ── Resolve human-readable algorithm name ──────────────────────────────────
    # Reverse-lookup the registry so we get a consistent display label even if
    # the caller passes the function object directly.
    algo_name: str = next(
        (name for name, fn in ALGORITHM_REGISTRY.items() if fn is sort_fn),
        getattr(sort_fn, "__name__", "Unknown Algorithm").replace("_", " ").title(),
    )

    # ── Timed execution ────────────────────────────────────────────────────────
    t_start = time.perf_counter()
    sorted_array, comparisons = sort_fn(dataset)
    t_end = time.perf_counter()

    elapsed_ms = round((t_end - t_start) * 1_000, 4)

    # ── Assemble result ────────────────────────────────────────────────────────
    return BenchmarkResult(
        algorithm=algo_name,
        input_size=len(dataset),
        time_ms=elapsed_ms,
        comparisons=comparisons,
        sorted_array=sorted_array,
    )


# ─────────────────────────────────────────────────────────────────────────────
#  Decorator variant  (optional convenience for ad-hoc use)
# ─────────────────────────────────────────────────────────────────────────────

def benchmarked(sort_fn: Callable[[list[int]], tuple[list[int], int]]):
    """
    Decorator that wraps a sort function so it returns a BenchmarkResult
    instead of a bare ``(sorted_array, comparisons)`` tuple.

    Usage
    -----
    @benchmarked
    def my_custom_sort(data):
        ...
        return sorted_data, comparison_count

    result = my_custom_sort([5, 3, 1, 4, 2])
    # result is a BenchmarkResult dict
    """
    @functools.wraps(sort_fn)
    def wrapper(dataset: list[int]) -> BenchmarkResult:
        return benchmark(dataset, sort_fn)
    return wrapper


# ─────────────────────────────────────────────────────────────────────────────
#  Dataset generators  (convenience helpers for the Controller)
# ─────────────────────────────────────────────────────────────────────────────

def generate_dataset(size: int, order: str = "random") -> list[int]:
    """
    Produce a list of *size* integers in the requested order.

    Parameters
    ----------
    size  : int   Number of elements.  Must be ≥ 1.
    order : str   One of ``"random"``, ``"nearly_sorted"``, ``"reverse"``.

    Returns
    -------
    list[int]

    Raises
    ------
    ValueError  – Unknown *order* string or *size* < 1.
    """
    if size < 1:
        raise ValueError(f"size must be ≥ 1, got {size}.")

    order = order.lower().replace(" ", "_")

    if order == "random":
        return random.sample(range(size * 10), size)

    if order == "nearly_sorted":
        arr = list(range(size))
        swaps = max(1, size // 20)      # ~5 % of elements displaced
        for _ in range(swaps):
            i, j = random.randrange(size), random.randrange(size)
            arr[i], arr[j] = arr[j], arr[i]
        return arr

    if order == "reverse":
        return list(range(size, 0, -1))

    raise ValueError(
        f"Unknown order {order!r}. "
        f"Choose from 'random', 'nearly_sorted', or 'reverse'."
    )


def run_full_suite(
    size: int,
    order: str = "random",
    algorithms: list[str] | None = None,
) -> list[BenchmarkResult]:
    """
    Run *all* (or a selected subset of) algorithms on the same dataset and
    return a list of BenchmarkResults, one per algorithm.

    This is the primary entry point called by the Controller.

    Parameters
    ----------
    size       : int        Dataset size.
    order      : str        Data order — see ``generate_dataset``.
    algorithms : list[str]  Algorithm names from ALGORITHM_REGISTRY.
                            Defaults to all three if None.

    Returns
    -------
    list[BenchmarkResult]   One result per selected algorithm, in registry order.
    """
    selected = algorithms or list(ALGORITHM_REGISTRY.keys())
    dataset  = generate_dataset(size, order)

    results: list[BenchmarkResult] = []
    for name in selected:
        if name not in ALGORITHM_REGISTRY:
            raise ValueError(
                f"Unknown algorithm {name!r}. "
                f"Available: {list(ALGORITHM_REGISTRY.keys())}"
            )
        results.append(benchmark(dataset, ALGORITHM_REGISTRY[name]))

    return results


# ─────────────────────────────────────────────────────────────────────────────
#  Quick self-test  (python sorting_module.py)
# ─────────────────────────────────────────────────────────────────────────────

if __name__ == "__main__":
    import pprint

    TEST_SIZES  = [100, 500, 1_000, 5_000]
    TEST_ORDERS = ["random", "nearly_sorted", "reverse"]

    print("=" * 68)
    print("  Sorting Module — self-test")
    print("=" * 68)

    for order in TEST_ORDERS:
        print(f"\n  Order: {order.upper()}")
        print(f"  {'Algorithm':<15} {'Size':>6}  {'Time (ms)':>10}  {'Comparisons':>13}")
        print(f"  {'-'*15} {'-'*6}  {'-'*10}  {'-'*13}")
        for size in TEST_SIZES:
            for result in run_full_suite(size, order):
                print(
                    f"  {result['algorithm']:<15} "
                    f"{result['input_size']:>6,}  "
                    f"{result['time_ms']:>10.4f}  "
                    f"{result['comparisons']:>13,}"
                )
                # Correctness assertion
                assert result["sorted_array"] == sorted(result["sorted_array"]), (
                    f"SORT FAILURE: {result['algorithm']} on size {size}"
                )

    print("\n  All correctness assertions passed.\n")
