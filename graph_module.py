"""
graph_module.py
===============
Model layer — Algorithm Analysis and Simulation Toolkit
Developer 2: Algorithm & Data Structure Specialist

Implements the Graph data structure and both MST algorithms required
by Part 2 of the project specification.

Algorithms
──────────
  • Kruskal's Algorithm  — sort edges, Union-Find cycle detection
  • Prim's Algorithm     — greedy min-heap vertex-by-vertex construction

Public API
──────────
  run_kruskal(num_vertices, edges)  → MSTResult
  run_prim(num_vertices, edges)     → MSTResult
  parse_edges(raw_string)           → list[tuple[int, int, int]]

MSTResult contract (consumed by GraphController and GraphView)
──────────────────────────────────────────────────────────────
  {
      "mst_edges"   : list[tuple[int, int, int]],   # (u, v, weight)
      "total_cost"  : int,
      "steps"       : list[str],   # human-readable log, shown line-by-line in UI
      "time_ms"     : float,
      "num_vertices": int,
      "num_edges"   : int,
  }
"""

from __future__ import annotations

import heapq
import time
from typing import TypedDict


# ═══════════════════════════════════════════════════════════════════════════════
#  RESULT TYPE
# ═══════════════════════════════════════════════════════════════════════════════

class MSTResult(TypedDict):
    """Return type for both run_kruskal() and run_prim()."""
    mst_edges:    list
    total_cost:   int
    steps:        list[str]
    time_ms:      float
    num_vertices: int
    num_edges:    int


# ═══════════════════════════════════════════════════════════════════════════════
#  DISJOINT SET UNION  (Union-Find with path compression + union by rank)
#  Used exclusively by Kruskal's algorithm for O(α n) cycle detection.
# ═══════════════════════════════════════════════════════════════════════════════

class _DisjointSet:
    """
    Disjoint Set Union with path compression and union by rank.

    Path compression: find() flattens the tree so future lookups are O(1).
    Union by rank:    always attach the shorter tree under the taller one,
                      keeping the structure balanced.

    Parameters
    ----------
    vertices : iterable
        All vertex labels that will participate in the set.
    """

    def __init__(self, vertices) -> None:
        self.parent: dict = {v: v for v in vertices}
        self.rank:   dict = {v: 0 for v in vertices}

    def find(self, v) -> int:
        """Return the root representative of v's component (path-compressed)."""
        if self.parent[v] != v:
            self.parent[v] = self.find(self.parent[v])   # path compression
        return self.parent[v]

    def union(self, u, v) -> bool:
        """
        Merge the components of u and v.

        Returns
        -------
        True  — components were distinct, merge succeeded (no cycle).
        False — already in the same component (adding edge would form a cycle).
        """
        ru, rv = self.find(u), self.find(v)
        if ru == rv:
            return False                        # cycle detected
        if self.rank[ru] < self.rank[rv]:
            ru, rv = rv, ru                     # union by rank
        self.parent[rv] = ru
        if self.rank[ru] == self.rank[rv]:
            self.rank[ru] += 1
        return True


# ═══════════════════════════════════════════════════════════════════════════════
#  GRAPH
# ═══════════════════════════════════════════════════════════════════════════════

class Graph:
    """
    Weighted undirected graph stored as both an edge list (for Kruskal)
    and an adjacency list (for Prim).

    Parameters
    ----------
    vertices : list[int]   Vertex labels, typically 0 … n-1.
    edges    : list of (u, v, weight) tuples.
    """

    def __init__(self, vertices: list[int], edges: list[tuple]) -> None:
        self.vertices: list[int]              = list(vertices)
        self.edges:    list[tuple[int,int,int]] = [(u, v, w) for u, v, w in edges]

        # Adjacency list — {vertex: [(weight, neighbour), …]}
        self.adj: dict[int, list[tuple[int,int]]] = {v: [] for v in self.vertices}
        for u, v, w in self.edges:
            self.adj[u].append((w, v))
            self.adj[v].append((w, u))

    # ── Internal formatting helper ─────────────────────────────────────────────

    @staticmethod
    def _fmt_edge(u: int, v: int, w: int) -> str:
        """Return a readable edge string: (u — v, weight = w)"""
        return f"({u} — {v}, weight = {w})"

    # ── Kruskal's Algorithm ────────────────────────────────────────────────────

    def kruskal(self) -> dict:
        """
        Kruskal's MST algorithm.

        Steps
        ─────
        1. Sort all edges by weight ascending.
        2. Iterate through sorted edges; add an edge to the MST only if it
           does not form a cycle (checked via Union-Find).
        3. Stop when MST has exactly (V-1) edges.

        Complexity
        ──────────
        Time  O(E log E)  — dominated by the edge sort
        Space O(V)        — Union-Find structure
        """
        steps:      list[str]        = []
        mst_edges:  list[tuple]      = []
        total_cost: int              = 0
        ds = _DisjointSet(self.vertices)

        # ── Header ────────────────────────────────────────────────────────────
        steps.append("╔══════════════════════════════════════════╗")
        steps.append("║         KRUSKAL'S ALGORITHM              ║")
        steps.append("╚══════════════════════════════════════════╝")
        steps.append(f"  Vertices : {len(self.vertices)}")
        steps.append(f"  Edges    : {len(self.edges)}")
        steps.append("")

        # ── Step 1: sort edges ────────────────────────────────────────────────
        sorted_edges = sorted(self.edges, key=lambda e: e[2])
        steps.append("STEP 1 — Sort all edges by weight (ascending):")
        for idx, (u, v, w) in enumerate(sorted_edges, 1):
            steps.append(f"  [{idx:>2}]  {self._fmt_edge(u, v, w)}")

        # ── Step 2: greedy selection with cycle detection ─────────────────────
        steps.append("")
        steps.append("STEP 2 — Greedily add edges, reject those that form a cycle:")
        steps.append("─" * 46)

        for u, v, w in sorted_edges:
            if ds.union(u, v):
                mst_edges.append((u, v, w))
                total_cost += w
                steps.append(f"  ✔  SELECTED   {self._fmt_edge(u, v, w)}")
            else:
                steps.append(f"  ✘  REJECTED   {self._fmt_edge(u, v, w)}  ← cycle")

            if len(mst_edges) == len(self.vertices) - 1:
                steps.append("  ─ MST complete — V-1 edges reached.")
                break

        # ── Result summary ────────────────────────────────────────────────────
        steps.append("")
        steps.append("═" * 46)
        steps.append("RESULT — Minimum Spanning Tree edges:")
        for u, v, w in mst_edges:
            steps.append(f"  {self._fmt_edge(u, v, w)}")
        steps.append("")
        steps.append(f"  Total MST Cost : {total_cost}")

        return {
            "mst_edges":    mst_edges,
            "total_cost":   total_cost,
            "steps":        steps,
            "time_ms":      0.0,        # overwritten by run_kruskal()
            "num_vertices": len(self.vertices),
            "num_edges":    len(self.edges),
        }

    # ── Prim's Algorithm ───────────────────────────────────────────────────────

    def prim(self, start: int | None = None) -> dict:
        """
        Prim's MST algorithm (min-heap / priority-queue variant).

        Steps
        ─────
        1. Begin at the start vertex; push all its edges onto a min-heap.
        2. Pop the cheapest edge whose destination is not yet in the MST.
        3. Add that vertex and edge to the MST; push its unvisited neighbours.
        4. Repeat until all vertices are included.

        Complexity
        ──────────
        Time  O(E log V)  — each edge pushed/popped from the heap at most once
        Space O(V + E)    — heap + visited set
        """
        if start is None:
            start = self.vertices[0]

        steps:      list[str]   = []
        mst_edges:  list[tuple] = []
        total_cost: int         = 0
        visited:    set         = set()
        # heap entries: (weight, destination_vertex, source_vertex | None)
        heap: list[tuple] = [(0, start, None)]

        # ── Header ────────────────────────────────────────────────────────────
        steps.append("╔══════════════════════════════════════════╗")
        steps.append("║           PRIM'S ALGORITHM               ║")
        steps.append("╚══════════════════════════════════════════╝")
        steps.append(f"  Vertices     : {len(self.vertices)}")
        steps.append(f"  Start vertex : {start}")
        steps.append("")
        steps.append("STEP-BY-STEP — Growing the MST:")
        steps.append("─" * 46)

        while heap and len(visited) < len(self.vertices):
            w, v, u = heapq.heappop(heap)

            if v in visited:
                continue                        # stale heap entry — skip

            visited.add(v)

            if u is not None:
                mst_edges.append((u, v, w))
                total_cost += w
                steps.append(f"  ✔  Added edge  {self._fmt_edge(u, v, w)}")
            else:
                steps.append(f"  ◉  Start at vertex {v}")

            # Push all unvisited neighbours onto the heap
            for ew, nbr in self.adj[v]:
                if nbr not in visited:
                    heapq.heappush(heap, (ew, nbr, v))

        # ── Result summary ────────────────────────────────────────────────────
        steps.append("")
        steps.append("═" * 46)
        steps.append("RESULT — Minimum Spanning Tree edges:")
        for u, v, w in mst_edges:
            steps.append(f"  {self._fmt_edge(u, v, w)}")
        steps.append("")
        steps.append(f"  Total MST Cost : {total_cost}")

        return {
            "mst_edges":    mst_edges,
            "total_cost":   total_cost,
            "steps":        steps,
            "time_ms":      0.0,        # overwritten by run_prim()
            "num_vertices": len(self.vertices),
            "num_edges":    len(self.edges),
        }


# ═══════════════════════════════════════════════════════════════════════════════
#  PUBLIC API  (called by GraphController in main_program.py)
# ═══════════════════════════════════════════════════════════════════════════════

def run_kruskal(num_vertices: int, edges: list[tuple]) -> MSTResult:
    """
    Build a Graph and run Kruskal's algorithm with precise timing.

    Parameters
    ----------
    num_vertices : int             Number of vertices (labelled 0 … n-1).
    edges        : list of tuples  Each tuple is (u, v, weight).

    Returns
    -------
    MSTResult TypedDict.
    """
    g = Graph(list(range(num_vertices)), edges)
    t_start = time.perf_counter()
    result  = g.kruskal()
    result["time_ms"] = round((time.perf_counter() - t_start) * 1_000, 4)
    return result


def run_prim(num_vertices: int, edges: list[tuple], start: int = 0) -> MSTResult:
    """
    Build a Graph and run Prim's algorithm with precise timing.

    Parameters
    ----------
    num_vertices : int             Number of vertices (labelled 0 … n-1).
    edges        : list of tuples  Each tuple is (u, v, weight).
    start        : int             Starting vertex index (default 0).

    Returns
    -------
    MSTResult TypedDict.
    """
    g = Graph(list(range(num_vertices)), edges)
    # Use the first vertex that actually appears in the edge list,
    # falling back to 0 if edges is empty. This prevents Prim from
    # starting at an isolated vertex when edges are 1-indexed.
    if start == 0 and edges and edges[0][0] != 0:
        start = edges[0][0]
    t_start = time.perf_counter()
    result  = g.prim(start=start)
    result["time_ms"] = round((time.perf_counter() - t_start) * 1_000, 4)
    return result


def parse_edges(raw: str) -> list[tuple[int, int, int]]:
    """
    Parse a multi-line edge string into a list of (u, v, weight) tuples.

    Expected format — one edge per line:
        u v weight
        0 1 4
        0 2 3
        1 2 1

    Parameters
    ----------
    raw : str   Raw text from the UI textbox.

    Returns
    -------
    list[tuple[int, int, int]]

    Raises
    ------
    ValueError  If any line is malformed or contains a negative weight.
    """
    edges: list[tuple[int, int, int]] = []
    for line_num, line in enumerate(raw.strip().splitlines(), 1):
        line = line.strip()
        if not line:
            continue
        parts = line.split()
        if len(parts) != 3:
            raise ValueError(
                f"Line {line_num}: expected 'u v weight', got {line!r}"
            )
        try:
            u, v, w = int(parts[0]), int(parts[1]), int(parts[2])
        except ValueError:
            raise ValueError(
                f"Line {line_num}: all values must be integers, got {line!r}"
            )
        if w < 0:
            raise ValueError(
                f"Line {line_num}: edge weight must be non-negative, got {w}"
            )
        edges.append((u, v, w))
    return edges


# ─────────────────────────────────────────────────────────────────────────────
#  Quick self-test  (python graph_module.py)
# ─────────────────────────────────────────────────────────────────────────────

if __name__ == "__main__":
    sample_edges = [(0,1,4),(0,2,3),(1,2,1),(1,3,2),(2,3,4),(3,4,6),(2,4,5)]
    num_v = 5

    print("=" * 50)
    print("  graph_module.py — self-test")
    print("=" * 50)

    k = run_kruskal(num_v, sample_edges)
    print("\n".join(k["steps"]))
    print(f"\n  time_ms : {k['time_ms']}")

    print("\n" + "=" * 50)

    p = run_prim(num_v, sample_edges, start=0)
    print("\n".join(p["steps"]))
    print(f"\n  time_ms : {p['time_ms']}")

    assert k["total_cost"] == p["total_cost"], "MST costs differ — bug!"
    print("\n  ✅  Kruskal and Prim agree on total cost.")
