# Algorithm Analysis and Simulation Toolkit
**Course:** Algorithms & Complexity | Term 2, SY 2025–2026
**Deadline:** April 07, 2026

A Python 3 desktop application that demonstrates, benchmarks, and visualizes fundamental algorithms across three modules: Sorting, Minimum Spanning Tree (MST), and Recursion.

---

## Project Structure

```
algo-toolkit/
│
├── main_program.py      # Controller + View (MVC entry point) — Developer 1
├── sorting_module.py    # Sorting algorithms model               — Developer 1
├── chart_module.py      # Embedded Matplotlib visualization      — Developer 1
│
├── graph_module.py      # Kruskal's & Prim's MST model           — Developer 2
├── recursion_module.py  # Factorial, Fibonacci, Hanoi model      — Developer 2
│
└── README.md
```

### MVC Roles

| Layer | File(s) | Responsibility |
|---|---|---|
| **View** | `main_program.py` | All CustomTkinter GUI widgets |
| **Controller** | `main_program.py` | Input validation, threading, data flow |
| **Model** | `sorting_module.py`, `graph_module.py`, `recursion_module.py` | Pure algorithm logic, no UI |
| **Visualization** | `chart_module.py` | Embedded Matplotlib charts |

---

## Requirements

```bash
pip install customtkinter matplotlib
```

Python 3.10 or higher required (uses `match` syntax and `list[int]` type hints).

---

## How to Run

```bash
python main_program.py
```

The application opens a 1280×760 window with a sidebar to navigate between the three modules.

---

## Module 1 — Sorting Algorithm Benchmark (Developer 1)

### What it does
- Accepts a user-defined dataset size (2 – 50,000)
- Generates a dataset in one of three orders: **Random**, **Nearly Sorted**, or **Reverse Sorted**
- Runs up to three algorithms simultaneously on identical deep-copied datasets for fair comparison
- Displays results in a live scrollable table and two embedded bar charts

### Algorithms implemented
| Algorithm | Time Complexity | Space | Notes |
|---|---|---|---|
| Bubble Sort | O(n²) best O(n) | O(n) | Early-exit optimisation |
| Merge Sort | O(n log n) | O(n) | Stable, top-down recursive |
| Quick Sort | O(n log n) avg | O(log n) | Median-of-three pivot |

### Outputs displayed
- ✅ Sorted output preview (first 8 + last 2 elements)
- ✅ Execution time in milliseconds (4 decimal places)
- ✅ Total element comparisons
- ✅ Fastest algorithm badge (★) and speedup ratio
- ✅ Execution Time bar chart (embedded Matplotlib)
- ✅ Comparisons bar chart (embedded Matplotlib)

### Input validation rules
| Input | Rule |
|---|---|
| Empty | Rejected with error message |
| Non-numeric | Rejected (digits only) |
| Less than 2 | Rejected |
| Greater than 50,000 | Rejected |

---

## Module 2 — MST Simulation (Developer 2)

**Status: Placeholder — awaiting `graph_module.py`**

Will implement:
- Graph input (number of vertices + weighted edges)
- **Kruskal's Algorithm** — edge sorting, Union-Find cycle detection, MST formation
- **Prim's Algorithm** — greedy vertex-by-vertex MST construction
- Step-by-step simulation log in the UI

---

## Module 3 — Recursion Simulation (Developer 2)

**Status: Placeholder — awaiting `recursion_module.py`**

Will implement:
- **Factorial** — recursive call trace with return values
- **Fibonacci** — call tree with base case highlighting
- **Tower of Hanoi** — disk move sequence with call depth tracking

---

## Division of Labor

| Task | Developer |
|---|---|
| GUI (CustomTkinter) | Developer 1 |
| Input validation | Developer 1 |
| Sorting algorithms + benchmarking | Developer 1 |
| Matplotlib chart integration | Developer 1 |
| Graph data structures + MST algorithms | Developer 2 |
| Recursion simulations | Developer 2 |
| Flowcharts | Shared |
| Project Report PDF | Shared |

---

## Integration Notes for Developer 2

When `graph_module.py` and `recursion_module.py` are ready, wire them into the existing `PlaceholderView` frames in `main_program.py`. Your functions should return a dict containing at minimum:

```python
# graph_module.py — expected return shape
{
    "mst_edges":  [(u, v, weight), ...],
    "total_cost": int,
    "steps":      ["Step 1: ...", "Step 2: ..."],  # shown line-by-line in UI
    "time_ms":    float,
}

# recursion_module.py — expected return shape
{
    "result":  int | str,
    "steps":   ["factorial(4)", "-> 4 * factorial(3)", ...],  # call trace
    "time_ms": float,
}
```

The controller will pass `steps` directly to a scrollable text widget — no parsing needed on your end.

---

## Submission Checklist

- [ ] `main_program.py`
- [ ] `sorting_module.py`
- [ ] `chart_module.py`
- [ ] `graph_module.py`
- [ ] `recursion_module.py`
- [ ] Project Report PDF (algorithm explanations, test cases, screenshots)
- [ ] Flowcharts for all major algorithms
- [ ] Everything zipped and uploaded to NeoLMS by **April 07, 2026, 11:59 PM**
