"""
Algorithm Analysis and Simulation Toolkit
==========================================
Developers: Developer 1 (Sorting Lead) · Developer 2 (Algorithm Specialist)
Architecture: Model-View-Controller (MVC)

File: main_program.py  (REDESIGNED — professional minimal dark UI)
Role: Entry point — wires together all Views and Controllers.
"""

import copy
import threading
from datetime import datetime

import customtkinter as ctk

from sorting_module   import bubble_sort, merge_sort, quick_sort, benchmark, generate_dataset
from graph_module     import run_kruskal, run_prim, parse_edges
from recursion_module import run_factorial, run_fibonacci, run_hanoi
from chart_module     import ChartPanel

# ─────────────────────────────────────────────────────────────────────────────
#  THEME
# ─────────────────────────────────────────────────────────────────────────────
ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")

# ─────────────────────────────────────────────────────────────────────────────
#  PALETTE — restrained professional dark
# ─────────────────────────────────────────────────────────────────────────────
BG          = "#0F1117"
PANEL       = "#161B27"
CARD        = "#1C2333"
BORDER      = "#252D40"
ACCENT      = "#5B8CFF"
ACCENT_DIM  = "#3D6AE8"
SUCCESS     = "#3ECF8E"
ERROR_RED   = "#E05252"
TEXT_HI     = "#E8EDF8"
TEXT_MID    = "#8A95B0"
TEXT_LO     = "#445065"
A_BUBBLE    = "#E05252"
A_MERGE     = "#E0A030"
A_QUICK     = "#3ECF8E"


# ═══════════════════════════════════════════════════════════════════════════════
#  SHARED WIDGET HELPERS
# ═══════════════════════════════════════════════════════════════════════════════

def section_label(parent, text, **grid_kw):
    lbl = ctk.CTkLabel(parent, text=text.upper(),
                       font=ctk.CTkFont(size=9, weight="bold"),
                       text_color=TEXT_LO)
    lbl.grid(**grid_kw)
    return lbl


def field_label(parent, text, **grid_kw):
    lbl = ctk.CTkLabel(parent, text=text,
                       font=ctk.CTkFont(size=12),
                       text_color=TEXT_MID)
    lbl.grid(**grid_kw)
    return lbl


def make_entry(parent, placeholder="", width=160):
    return ctk.CTkEntry(
        parent, placeholder_text=placeholder,
        width=width, height=34,
        font=ctk.CTkFont(family="Consolas", size=13),
        fg_color=BG, border_color=BORDER, border_width=1,
        text_color=TEXT_HI, placeholder_text_color=TEXT_LO,
        corner_radius=6)


def make_menu(parent, variable, values, width=200):
    return ctk.CTkOptionMenu(
        parent, variable=variable, values=values,
        width=width, height=34,
        font=ctk.CTkFont(size=12),
        fg_color=BG, button_color=BORDER, button_hover_color=ACCENT_DIM,
        text_color=TEXT_HI, dropdown_fg_color=CARD,
        dropdown_text_color=TEXT_HI, dropdown_hover_color=BORDER,
        corner_radius=6)


def make_run_btn(parent, text, command):
    return ctk.CTkButton(
        parent, text=text, command=command,
        height=36, font=ctk.CTkFont(size=13, weight="bold"),
        fg_color=ACCENT, hover_color=ACCENT_DIM,
        text_color="#FFFFFF", corner_radius=6)


def make_divider(parent, **grid_kw):
    d = ctk.CTkFrame(parent, height=1, fg_color=BORDER, corner_radius=0)
    d.grid(**grid_kw)


def make_log_box(parent):
    return ctk.CTkTextbox(
        parent, wrap="none",
        font=ctk.CTkFont(family="Consolas", size=12),
        fg_color=BG, text_color="#C8D0E8",
        border_width=1, border_color=BORDER, corner_radius=8)


def make_left_panel(parent):
    f = ctk.CTkFrame(parent, fg_color=PANEL, corner_radius=0)
    f.grid(row=0, column=0, sticky="nsew")
    f.grid_columnconfigure(0, weight=1)
    return f


def _module_header(panel, title, subtitle, row_start=0):
    ctk.CTkLabel(panel, text=title,
                 font=ctk.CTkFont(size=22, weight="bold"),
                 text_color=TEXT_HI,
    ).grid(row=row_start, column=0, padx=24, pady=(28, 0), sticky="w")
    ctk.CTkLabel(panel, text=subtitle,
                 font=ctk.CTkFont(size=11), text_color=TEXT_LO,
    ).grid(row=row_start+1, column=0, padx=24, pady=(2, 20), sticky="w")
    make_divider(panel, row=row_start+2, column=0,
                 sticky="ew", padx=24, pady=(0, 20))


# ═══════════════════════════════════════════════════════════════════════════════
#  VIEW — Part 1: Sorting
# ═══════════════════════════════════════════════════════════════════════════════

class SortingView(ctk.CTkFrame):

    def __init__(self, parent, controller):
        super().__init__(parent, fg_color="transparent")
        self.controller = controller
        self._build()

    def _build(self):
        self.grid_columnconfigure(0, weight=0, minsize=310)
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)
        self._build_left()
        self._build_right()

    def _build_left(self):
        left = make_left_panel(self)
        left.grid_rowconfigure(12, weight=1)

        _module_header(left, "Sorting", "Bubble · Merge · Quick Sort")

        section_label(left, "Configuration",
                      row=3, column=0, padx=24, pady=(0, 12), sticky="w")

        field_label(left, "Dataset Size",
                    row=4, column=0, padx=24, pady=(0, 4), sticky="w")
        self.size_entry = make_entry(left, "e.g. 1000", width=180)
        self.size_entry.grid(row=5, column=0, padx=24, pady=(0, 14), sticky="w")

        field_label(left, "Data Order",
                    row=6, column=0, padx=24, pady=(0, 4), sticky="w")
        self.order_menu = make_menu(
            left, ctk.StringVar(value="Random"),
            ["Random", "Nearly Sorted", "Reverse Sorted"], width=180)
        self.order_menu.grid(row=7, column=0, padx=24, pady=(0, 14), sticky="w")

        field_label(left, "Algorithms",
                    row=8, column=0, padx=24, pady=(0, 8), sticky="w")

        checks = ctk.CTkFrame(left, fg_color="transparent")
        checks.grid(row=9, column=0, padx=24, pady=(0, 20), sticky="w")
        self.var_bubble = ctk.BooleanVar(value=True)
        self.var_merge  = ctk.BooleanVar(value=True)
        self.var_quick  = ctk.BooleanVar(value=True)
        for label, var in [("Bubble", self.var_bubble),
                            ("Merge",  self.var_merge),
                            ("Quick",  self.var_quick)]:
            ctk.CTkCheckBox(checks, text=label, variable=var,
                            font=ctk.CTkFont(size=12), text_color=TEXT_MID,
                            fg_color=ACCENT, hover_color=ACCENT_DIM,
                            border_color=BORDER, checkmark_color="#FFFFFF",
            ).pack(side="left", padx=(0, 16))

        self.run_btn = make_run_btn(left, "Run Benchmark", self.controller.on_run)
        self.run_btn.grid(row=10, column=0, padx=24, pady=(0, 10), sticky="ew")

        self.progress = ctk.CTkProgressBar(left, mode="indeterminate",
                                            height=2, fg_color=BORDER,
                                            progress_color=ACCENT)
        self.progress.grid(row=11, column=0, sticky="ew", padx=24, pady=(0, 8))
        self.progress.grid_remove()

        self.validation_label = ctk.CTkLabel(
            left, text="", font=ctk.CTkFont(size=11),
            text_color=ERROR_RED, wraplength=240, justify="left")
        self.validation_label.grid(row=12, column=0, padx=24, pady=(0, 4), sticky="w")

        self.status_label = ctk.CTkLabel(
            left, text="Ready", font=ctk.CTkFont(size=10), text_color=TEXT_LO)
        self.status_label.grid(row=13, column=0, padx=24, pady=(0, 20), sticky="sw")

    def _build_right(self):
        right = ctk.CTkFrame(self, fg_color="transparent")
        right.grid(row=0, column=1, sticky="nsew", padx=(1, 0))
        right.grid_columnconfigure(0, weight=1)
        right.grid_rowconfigure(1, weight=1)

        hdr = ctk.CTkFrame(right, fg_color="transparent")
        hdr.grid(row=0, column=0, sticky="ew", padx=28, pady=(28, 0))
        hdr.grid_columnconfigure((0, 1), weight=1)
        ctk.CTkLabel(hdr, text="Results",
                     font=ctk.CTkFont(size=16, weight="bold"),
                     text_color=TEXT_HI,
        ).grid(row=0, column=0, sticky="w")
        ctk.CTkLabel(hdr, text="Performance Charts",
                     font=ctk.CTkFont(size=16, weight="bold"),
                     text_color=TEXT_HI,
        ).grid(row=0, column=1, sticky="w", padx=(16, 0))

        content = ctk.CTkFrame(right, fg_color="transparent")
        content.grid(row=1, column=0, sticky="nsew", padx=28, pady=(12, 28))
        content.grid_columnconfigure(0, weight=1)
        content.grid_columnconfigure(1, weight=1)
        content.grid_rowconfigure(0, weight=1)

        # Results table
        table_wrap = ctk.CTkFrame(content, fg_color=CARD,
                                   corner_radius=8, border_width=1,
                                   border_color=BORDER)
        table_wrap.grid(row=0, column=0, sticky="nsew", padx=(0, 8))
        table_wrap.grid_columnconfigure(0, weight=1)
        table_wrap.grid_rowconfigure(1, weight=1)

        col_hdr = ctk.CTkFrame(table_wrap, fg_color=BORDER, corner_radius=0)
        col_hdr.grid(row=0, column=0, sticky="ew")
        col_hdr.grid_columnconfigure((0, 1, 2, 3), weight=1)
        for c, h in enumerate(["Algorithm", "N", "Time (ms)", "Comparisons"]):
            ctk.CTkLabel(col_hdr, text=h,
                         font=ctk.CTkFont(size=10, weight="bold"),
                         text_color=TEXT_MID,
            ).grid(row=0, column=c, padx=12, pady=8, sticky="w")

        self.results_box = ctk.CTkScrollableFrame(
            table_wrap, fg_color="transparent", label_text="")
        self.results_box.grid(row=1, column=0, sticky="nsew")
        self.results_box.grid_columnconfigure((0, 1, 2, 3), weight=1)
        ctk.CTkLabel(self.results_box,
                     text="Run a benchmark to see results.",
                     font=ctk.CTkFont(size=12), text_color=TEXT_LO,
        ).grid(row=0, column=0, columnspan=4, pady=40)

        # Charts
        chart_wrap = ctk.CTkFrame(content, fg_color=CARD,
                                   corner_radius=8, border_width=1,
                                   border_color=BORDER)
        chart_wrap.grid(row=0, column=1, sticky="nsew", padx=(8, 0))
        chart_wrap.grid_columnconfigure(0, weight=1)
        chart_wrap.grid_rowconfigure(0, weight=1)
        self.chart_panel = ChartPanel(chart_wrap, fig_height=3.4)
        self.chart_panel.grid(row=0, column=0, sticky="nsew", padx=8, pady=8)

    # ── Public helpers ─────────────────────────────────────────────────────────

    def set_validation_message(self, msg, is_error=True):
        self.validation_label.configure(
            text=msg, text_color=ERROR_RED if is_error else SUCCESS)

    def set_status(self, msg):
        self.status_label.configure(text=msg)

    def set_running(self, running):
        if running:
            self.run_btn.configure(state="disabled", text="Running…")
            self.progress.grid()
            self.progress.start()
        else:
            self.run_btn.configure(state="normal", text="Run Benchmark")
            self.progress.stop()
            self.progress.grid_remove()

    def clear_results(self):
        for w in self.results_box.winfo_children():
            w.destroy()

    def write_results_text(self, rows):
        ALGO_COLORS = {"Bubble Sort": A_BUBBLE, "Merge Sort": A_MERGE,
                       "Quick Sort": A_QUICK}
        FALLBACK = [ACCENT, "#CE93D8", "#80CBC4"]
        for idx, row in enumerate(rows):
            row_bg     = "#141928" if idx % 2 == 0 else CARD
            algo_color = ALGO_COLORS.get(row["algorithm"],
                                         FALLBACK[idx % len(FALLBACK)])
            name_text  = ("▲ " if row["is_fastest"] else "   ") + row["algorithm"]
            ctk.CTkLabel(self.results_box, text=name_text,
                         font=ctk.CTkFont(size=12, weight="bold"),
                         text_color=algo_color,
                         fg_color=row_bg, corner_radius=0, anchor="w",
            ).grid(row=idx, column=0, padx=12, pady=6, sticky="ew")
            for col, key in enumerate(["n", "time_ms", "comparisons"], start=1):
                ctk.CTkLabel(self.results_box, text=row[key],
                             font=ctk.CTkFont(family="Consolas", size=12),
                             text_color=TEXT_HI,
                             fg_color=row_bg, corner_radius=0, anchor="w",
                ).grid(row=idx, column=col, padx=12, pady=6, sticky="ew")

        base = len(rows)
        for i, row in enumerate(rows):
            ctk.CTkLabel(self.results_box,
                         text=f"   {row.get('sorted_preview', '')}",
                         font=ctk.CTkFont(family="Consolas", size=10),
                         text_color=TEXT_LO, fg_color="transparent", anchor="w",
            ).grid(row=base + i, column=0, columnspan=4,
                   padx=12, pady=(0, 4), sticky="ew")
        if rows:
            fastest = next((r for r in rows if r["is_fastest"]), rows[0])
            if fastest.get("speedup"):
                ctk.CTkLabel(self.results_box,
                             text=f"   {fastest['algorithm']} is fastest  —  {fastest['speedup']}",
                             font=ctk.CTkFont(size=10),
                             text_color=SUCCESS, fg_color="transparent", anchor="w",
                ).grid(row=base + len(rows), column=0, columnspan=4,
                       padx=12, pady=(4, 8), sticky="ew")

    def append_result_row(self, row_idx, result, dataset_size):
        algo_name = result.get("algorithm") or result.get("name", "—")
        colors    = [ACCENT, A_MERGE, A_QUICK]
        row_bg    = "#141928" if row_idx % 2 == 0 else CARD
        vals = [algo_name, f"{dataset_size:,}",
                f"{result['time_ms']:.4f}", f"{result['comparisons']:,}"]
        for col, val in enumerate(vals):
            ctk.CTkLabel(self.results_box, text=val,
                         font=ctk.CTkFont(family="Consolas" if col > 0 else None,
                                          size=12,
                                          weight="bold" if col == 0 else "normal"),
                         text_color=colors[row_idx % len(colors)] if col == 0 else TEXT_HI,
                         fg_color=row_bg, corner_radius=0, anchor="w",
            ).grid(row=row_idx, column=col, padx=12, pady=6, sticky="ew")


# ═══════════════════════════════════════════════════════════════════════════════
#  VIEW — Part 2: MST
# ═══════════════════════════════════════════════════════════════════════════════

class GraphView(ctk.CTkFrame):

    def __init__(self, parent, controller):
        super().__init__(parent, fg_color="transparent")
        self.controller = controller
        self._build()

    def _build(self):
        self.grid_columnconfigure(0, weight=0, minsize=310)
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)
        self._build_left()
        self._build_right()

    def _build_left(self):
        left = make_left_panel(self)
        left.grid_rowconfigure(11, weight=1)

        _module_header(left, "MST", "Kruskal's · Prim's Algorithm")

        section_label(left, "Configuration",
                      row=3, column=0, padx=24, pady=(0, 12), sticky="w")

        field_label(left, "Algorithm",
                    row=4, column=0, padx=24, pady=(0, 4), sticky="w")
        self.algo_var = ctk.StringVar(value="Kruskal")
        make_menu(left, self.algo_var, ["Kruskal", "Prim"],
                  width=180).grid(row=5, column=0, padx=24, pady=(0, 14), sticky="w")

        field_label(left, "Number of Vertices",
                    row=6, column=0, padx=24, pady=(0, 4), sticky="w")
        self.vertices_entry = make_entry(left, "e.g. 5", width=120)
        self.vertices_entry.grid(row=7, column=0, padx=24, pady=(0, 14), sticky="w")

        field_label(left, "Edges  (u  v  weight, one per line)",
                    row=8, column=0, padx=24, pady=(0, 4), sticky="w")
        self.edges_text = ctk.CTkTextbox(
            left, height=150,
            font=ctk.CTkFont(family="Consolas", size=12),
            fg_color=BG, text_color=TEXT_HI,
            border_color=BORDER, border_width=1, corner_radius=6)
        self.edges_text.grid(row=9, column=0, padx=24, pady=(0, 16), sticky="ew")
        self.edges_text.insert("end", "0 1 4\n0 2 3\n1 2 1\n1 3 2\n2 3 4")

        self.run_btn = make_run_btn(left, "Run MST", self.controller.on_run_graph)
        self.run_btn.grid(row=10, column=0, padx=24, pady=(0, 10), sticky="ew")

        self.validation_label = ctk.CTkLabel(
            left, text="", font=ctk.CTkFont(size=11),
            text_color=ERROR_RED, wraplength=240, justify="left")
        self.validation_label.grid(row=11, column=0, padx=24, pady=(0, 4), sticky="w")

        self.status_label = ctk.CTkLabel(
            left, text="Ready", font=ctk.CTkFont(size=10), text_color=TEXT_LO)
        self.status_label.grid(row=12, column=0, padx=24, pady=(0, 20), sticky="sw")

    def _build_right(self):
        right = ctk.CTkFrame(self, fg_color="transparent")
        right.grid(row=0, column=1, sticky="nsew", padx=(1, 0))
        right.grid_columnconfigure(0, weight=1)
        right.grid_rowconfigure(1, weight=1)

        hdr = ctk.CTkFrame(right, fg_color="transparent")
        hdr.grid(row=0, column=0, sticky="ew", padx=28, pady=(28, 12))
        ctk.CTkLabel(hdr, text="Simulation Log",
                     font=ctk.CTkFont(size=16, weight="bold"),
                     text_color=TEXT_HI,
        ).grid(row=0, column=0, sticky="w")

        # Stats bar
        stats = ctk.CTkFrame(hdr, fg_color=CARD, corner_radius=6,
                              border_width=1, border_color=BORDER)
        stats.grid(row=1, column=0, sticky="w", pady=(10, 0))
        self.stat_labels = {}
        for i, key in enumerate(["Time", "Vertices", "Edges", "Total Cost"]):
            ctk.CTkLabel(stats, text=key.upper(),
                         font=ctk.CTkFont(size=9, weight="bold"),
                         text_color=TEXT_LO,
            ).grid(row=0, column=i*2, padx=(16, 6), pady=(10, 2), sticky="w")
            val = ctk.CTkLabel(stats, text="—",
                               font=ctk.CTkFont(family="Consolas", size=13,
                                                weight="bold"),
                               text_color=TEXT_HI)
            val.grid(row=1, column=i*2, padx=(16, 6), pady=(0, 10), sticky="w")
            self.stat_labels[key] = val
            if i < 3:
                ctk.CTkFrame(stats, width=1, fg_color=BORDER,
                             corner_radius=0,
                ).grid(row=0, column=i*2+1, rowspan=2, sticky="ns", padx=0, pady=6)

        self.result_text = make_log_box(right)
        self.result_text.grid(row=1, column=0, sticky="nsew", padx=28, pady=(0, 28))
        self.result_text.insert("end",
            "Run an MST algorithm to see the simulation log here.")
        self.result_text.configure(state="disabled")

    def set_validation_message(self, msg, is_error=True):
        self.validation_label.configure(
            text=msg, text_color=ERROR_RED if is_error else SUCCESS)

    def set_status(self, msg):
        self.status_label.configure(text=msg)

    def set_running(self, running):
        self.run_btn.configure(
            state="disabled" if running else "normal",
            text="Running…" if running else "Run MST")

    def show_result(self, result):
        self.stat_labels["Time"].configure(
            text=f"{result['time_ms']:.4f} ms")
        self.stat_labels["Vertices"].configure(
            text=str(result.get("num_vertices", "?")))
        self.stat_labels["Edges"].configure(
            text=str(result.get("num_edges", "?")))
        self.stat_labels["Total Cost"].configure(
            text=str(result.get("total_cost", 0)), text_color=SUCCESS)

        self.result_text.configure(state="normal")
        self.result_text.delete("1.0", "end")
        self.result_text.insert("end", "\n".join(result["steps"]))
        self.result_text.configure(state="disabled")


# ═══════════════════════════════════════════════════════════════════════════════
#  VIEW — Part 3: Recursion
# ═══════════════════════════════════════════════════════════════════════════════

class RecursionView(ctk.CTkFrame):

    def __init__(self, parent, controller):
        super().__init__(parent, fg_color="transparent")
        self.controller = controller
        self._build()

    def _build(self):
        self.grid_columnconfigure(0, weight=0, minsize=310)
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)
        self._build_left()
        self._build_right()

    def _build_left(self):
        left = make_left_panel(self)
        left.grid_rowconfigure(10, weight=1)

        _module_header(left, "Recursion",
                       "Factorial · Fibonacci · Tower of Hanoi")

        section_label(left, "Configuration",
                      row=3, column=0, padx=24, pady=(0, 12), sticky="w")

        field_label(left, "Algorithm",
                    row=4, column=0, padx=24, pady=(0, 4), sticky="w")
        self.algo_var = ctk.StringVar(value="Factorial")
        make_menu(left, self.algo_var,
                  ["Factorial", "Fibonacci", "Tower of Hanoi"],
                  width=220).grid(row=5, column=0, padx=24, pady=(0, 14), sticky="w")

        field_label(left, "Value of n",
                    row=6, column=0, padx=24, pady=(0, 4), sticky="w")
        self.input_entry = make_entry(left, "e.g. 6", width=120)
        self.input_entry.grid(row=7, column=0, padx=24, pady=(0, 6), sticky="w")

        ctk.CTkLabel(left,
                     text="Factorial ≤ 20  ·  Fibonacci ≤ 30  ·  Hanoi ≤ 15",
                     font=ctk.CTkFont(size=10), text_color=TEXT_LO,
        ).grid(row=8, column=0, padx=24, pady=(0, 18), sticky="w")

        self.run_btn = make_run_btn(left, "Run Recursion",
                                    self.controller.on_run_recursion)
        self.run_btn.grid(row=9, column=0, padx=24, pady=(0, 10), sticky="ew")

        self.validation_label = ctk.CTkLabel(
            left, text="", font=ctk.CTkFont(size=11),
            text_color=ERROR_RED, wraplength=240, justify="left")
        self.validation_label.grid(row=10, column=0, padx=24, pady=(0, 4), sticky="w")

        self.status_label = ctk.CTkLabel(
            left, text="Ready", font=ctk.CTkFont(size=10), text_color=TEXT_LO)
        self.status_label.grid(row=11, column=0, padx=24, pady=(0, 20), sticky="sw")

    def _build_right(self):
        right = ctk.CTkFrame(self, fg_color="transparent")
        right.grid(row=0, column=1, sticky="nsew", padx=(1, 0))
        right.grid_columnconfigure(0, weight=1)
        right.grid_rowconfigure(1, weight=1)

        hdr = ctk.CTkFrame(right, fg_color="transparent")
        hdr.grid(row=0, column=0, sticky="ew", padx=28, pady=(28, 12))
        ctk.CTkLabel(hdr, text="Call Trace",
                     font=ctk.CTkFont(size=16, weight="bold"),
                     text_color=TEXT_HI,
        ).grid(row=0, column=0, sticky="w")

        # Result + time stat bar
        stats = ctk.CTkFrame(hdr, fg_color=CARD, corner_radius=6,
                              border_width=1, border_color=BORDER)
        stats.grid(row=1, column=0, sticky="w", pady=(10, 0))

        self.stat_result = ctk.CTkLabel(
            stats, text="Result  —",
            font=ctk.CTkFont(family="Consolas", size=13, weight="bold"),
            text_color=TEXT_HI)
        self.stat_result.grid(row=0, column=0, padx=16, pady=10)

        ctk.CTkFrame(stats, width=1, fg_color=BORDER,
                     corner_radius=0,
        ).grid(row=0, column=1, sticky="ns", padx=0, pady=6)

        self.stat_time = ctk.CTkLabel(
            stats, text="Time  —",
            font=ctk.CTkFont(family="Consolas", size=13),
            text_color=TEXT_MID)
        self.stat_time.grid(row=0, column=2, padx=16, pady=10)

        self.result_text = make_log_box(right)
        self.result_text.grid(row=1, column=0, sticky="nsew", padx=28, pady=(0, 28))
        self.result_text.insert("end",
            "Run a recursion algorithm to see the call trace here.")
        self.result_text.configure(state="disabled")

    def set_validation_message(self, msg, is_error=True):
        self.validation_label.configure(
            text=msg, text_color=ERROR_RED if is_error else SUCCESS)

    def set_status(self, msg):
        self.status_label.configure(text=msg)

    def set_running(self, running):
        self.run_btn.configure(
            state="disabled" if running else "normal",
            text="Running…" if running else "Run Recursion")

    def show_result(self, result):
        val = result.get("result", "—")
        self.stat_result.configure(
            text=f"Result  {val}", text_color=SUCCESS)
        self.stat_time.configure(
            text=f"Time  {result['time_ms']:.4f} ms")
        self.result_text.configure(state="normal")
        self.result_text.delete("1.0", "end")
        self.result_text.insert("end", "\n".join(result["steps"]))
        self.result_text.configure(state="disabled")


# ═══════════════════════════════════════════════════════════════════════════════
#  CONTROLLER — Part 1: Sorting
# ═══════════════════════════════════════════════════════════════════════════════

class SortingController:
    MIN_SIZE = 2
    MAX_SIZE = 50_000

    def __init__(self):
        self.view = None

    def attach_view(self, view):
        self.view = view

    def validate_size(self, raw):
        raw = raw.strip()
        if not raw:
            return False, None, "Dataset size cannot be empty."
        if not raw.isdigit():
            return False, None, "Dataset size must be a whole number."
        n = int(raw)
        if n < self.MIN_SIZE:
            return False, None, f"Minimum dataset size is {self.MIN_SIZE}."
        if n > self.MAX_SIZE:
            return False, None, f"Maximum is {self.MAX_SIZE:,} (entered {n:,})."
        return True, n, ""

    def on_run(self):
        v = self.view
        valid, n, msg = self.validate_size(v.size_entry.get())
        if not valid:
            v.set_validation_message(msg, is_error=True)
            return
        selected = self._get_selected_algorithms()
        if not selected:
            v.set_validation_message("Select at least one algorithm.", is_error=True)
            return
        order_label = v.order_menu.get()
        v.set_validation_message("")
        v.clear_results()
        v.set_running(True)
        v.set_status("Generating dataset and running sorts…")
        threading.Thread(target=self._run_sorts,
                         args=(n, order_label, selected), daemon=True).start()

    def _run_sorts(self, n, order_label, selected):
        dataset = generate_dataset(n, order_label)
        results = [benchmark(copy.deepcopy(dataset), fn) for _, fn in selected]
        self.view.after(0, self._update_ui, results, n, order_label)

    def _update_ui(self, results, n, order_label):
        v = self.view
        if not results:
            v.set_running(False)
            return
        fastest_time = min(r["time_ms"] for r in results)
        fastest_name = next(r["algorithm"] for r in results
                            if r["time_ms"] == fastest_time)
        display_rows = []
        for r in results:
            is_fastest = r["time_ms"] == fastest_time
            arr = r.get("sorted_array", [])
            if len(arr) <= 10:
                preview = str(arr)
            else:
                head = ", ".join(str(x) for x in arr[:8])
                tail = ", ".join(str(x) for x in arr[-2:])
                preview = f"[{head}  …  {tail}]  ({len(arr):,} elements)"
            speedup_str = ""
            if not is_fastest and fastest_time > 0:
                ratio = r["time_ms"] / fastest_time
                speedup_str = f"x{ratio:.1f} slower than fastest"
            display_rows.append({
                "algorithm":      r["algorithm"],
                "n":              f"{n:,}",
                "time_ms":        f"{r['time_ms']:.4f}",
                "comparisons":    f"{r['comparisons']:,}",
                "is_fastest":     is_fastest,
                "speedup":        speedup_str,
                "sorted_preview": preview,
            })
        v.write_results_text(display_rows)
        v.chart_panel.update_both(results)
        ts = datetime.now().strftime("%H:%M:%S")
        if len(results) > 1:
            slowest = max(results, key=lambda r: r["time_ms"])
            sp = slowest["time_ms"] / fastest_time if fastest_time > 0 else 0
            status = (f"[{ts}]  N={n:,}  ·  {order_label}  ·  "
                      f"Fastest: {fastest_name} ({fastest_time:.4f} ms)  ·  "
                      f"x{sp:.1f} faster than {slowest['algorithm']}")
        else:
            r1 = results[0]
            status = (f"[{ts}]  N={n:,}  ·  {r1['algorithm']}: "
                      f"{r1['time_ms']:.4f} ms  ·  {r1['comparisons']:,} comparisons")
        v.set_validation_message(f"{len(results)} benchmark(s) complete.", is_error=False)
        v.set_status(status)
        v.set_running(False)

    def _get_selected_algorithms(self):
        v = self.view
        candidates = [("Bubble Sort", bubble_sort, v.var_bubble),
                      ("Merge Sort",  merge_sort,  v.var_merge),
                      ("Quick Sort",  quick_sort,  v.var_quick)]
        return [(name, fn) for name, fn, var in candidates if var.get()]


# ═══════════════════════════════════════════════════════════════════════════════
#  CONTROLLER — Part 2: MST
# ═══════════════════════════════════════════════════════════════════════════════

class GraphController:

    def __init__(self):
        self.view = None

    def attach_view(self, view):
        self.view = view

    def validate_vertices(self, raw):
        raw = raw.strip()
        if not raw:
            return False, None, "Number of vertices cannot be empty."
        if not raw.isdigit():
            return False, None, "Must be a positive integer."
        n = int(raw)
        if n < 2:
            return False, None, "A graph needs at least 2 vertices."
        if n > 100:
            return False, None, "Maximum 100 vertices."
        return True, n, ""

    def on_run_graph(self):
        v = self.view
        valid, num_v, msg = self.validate_vertices(v.vertices_entry.get())
        if not valid:
            v.set_validation_message(msg, is_error=True)
            return
        raw_edges = v.edges_text.get("1.0", "end")
        try:
            edges = parse_edges(raw_edges)
        except ValueError as e:
            v.set_validation_message(f"Edge error: {e}", is_error=True)
            return
        if not edges:
            v.set_validation_message("No edges entered.", is_error=True)
            return
        for u, vert, w in edges:
            if u >= num_v or vert >= num_v:
                v.set_validation_message(
                    f"Edge ({u}–{vert}) references vertex outside 0–{num_v-1}.",
                    is_error=True)
                return
        v.set_validation_message("")
        v.set_running(True)
        v.set_status("Running MST algorithm…")
        algo = v.algo_var.get()
        try:
            result = run_kruskal(num_v, edges) if algo == "Kruskal" \
                     else run_prim(num_v, edges)
        except Exception as e:
            v.set_validation_message(f"Error: {e}", is_error=True)
            v.set_running(False)
            return
        v.show_result(result)
        v.set_validation_message(
            f"MST found — total cost {result['total_cost']}.", is_error=False)
        v.set_status(f"Done  —  {algo}  ·  Cost {result['total_cost']}  ·  "
                     f"{result['time_ms']:.4f} ms")
        v.set_running(False)


# ═══════════════════════════════════════════════════════════════════════════════
#  CONTROLLER — Part 3: Recursion
# ═══════════════════════════════════════════════════════════════════════════════

class RecursionController:

    def __init__(self):
        self.view = None

    def attach_view(self, view):
        self.view = view

    def validate_n(self, raw, algo):
        raw = raw.strip()
        if not raw:
            return False, None, "Value of n cannot be empty."
        try:
            n = int(raw)
        except ValueError:
            return False, None, "n must be a whole number."
        limits = {"Factorial": 20, "Fibonacci": 30, "Tower of Hanoi": 15}
        limit  = limits.get(algo, 20)
        if n < 0:
            return False, None, "n must be >= 0."
        if algo == "Tower of Hanoi" and n < 1:
            return False, None, "Tower of Hanoi requires at least 1 disk."
        if n > limit:
            return False, None, f"Maximum n for {algo} is {limit}."
        return True, n, ""

    def on_run_recursion(self):
        v    = self.view
        algo = v.algo_var.get()
        valid, n, msg = self.validate_n(v.input_entry.get(), algo)
        if not valid:
            v.set_validation_message(msg, is_error=True)
            return
        v.set_validation_message("")
        v.set_running(True)
        v.set_status(f"Computing {algo}({n})…")
        try:
            if algo == "Factorial":
                result = run_factorial(n)
            elif algo == "Fibonacci":
                result = run_fibonacci(n)
            else:
                result = run_hanoi(n)
        except Exception as e:
            v.set_validation_message(f"Error: {e}", is_error=True)
            v.set_running(False)
            return
        if result.get("result") is None:
            v.set_validation_message(
                result["steps"][0] if result["steps"] else "Unknown error.",
                is_error=True)
            v.set_running(False)
            return
        v.show_result(result)
        v.set_status(f"Done  —  {algo}({n}) = {result['result']}  ·  "
                     f"{result['time_ms']:.4f} ms")
        v.set_validation_message(f"{algo}({n}) = {result['result']}", is_error=False)
        v.set_running(False)


# ═══════════════════════════════════════════════════════════════════════════════
#  MAIN WINDOW
# ═══════════════════════════════════════════════════════════════════════════════

class AppWindow(ctk.CTk):

    SIDEBAR_W = 200

    def __init__(self):
        super().__init__()
        self.title("Algorithm Analysis & Simulation Toolkit")
        self.geometry("1280x760")
        self.minsize(960, 620)
        self.configure(fg_color=BG)

        self.sorting_controller   = SortingController()
        self.graph_controller     = GraphController()
        self.recursion_controller = RecursionController()

        self._build_layout()
        self._build_sidebar()
        self._build_content()

        self.sorting_controller.attach_view(self.sorting_view)
        self.graph_controller.attach_view(self.graph_view)
        self.recursion_controller.attach_view(self.recursion_view)

        self._show("sorting")

    def _build_layout(self):
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)

    def _build_sidebar(self):
        sb = ctk.CTkFrame(self, width=self.SIDEBAR_W,
                          fg_color=PANEL, corner_radius=0)
        sb.grid(row=0, column=0, sticky="nsew")
        sb.grid_propagate(False)
        sb.grid_columnconfigure(0, weight=1)
        sb.grid_rowconfigure(6, weight=1)

        # App name
        name_row = ctk.CTkFrame(sb, fg_color="transparent")
        name_row.grid(row=0, column=0, padx=20, pady=(28, 0), sticky="w")
        ctk.CTkLabel(name_row, text="AAST",
                     font=ctk.CTkFont(size=18, weight="bold"),
                     text_color=TEXT_HI,
        ).pack(side="left")
        ctk.CTkLabel(name_row, text="  v1.0",
                     font=ctk.CTkFont(size=11), text_color=TEXT_LO,
        ).pack(side="left", pady=(3, 0))

        ctk.CTkLabel(sb, text="Algorithm Toolkit",
                     font=ctk.CTkFont(size=10), text_color=TEXT_LO,
        ).grid(row=1, column=0, padx=20, pady=(2, 24), sticky="w")

        make_divider(sb, row=2, column=0, sticky="ew", padx=20, pady=(0, 16))

        ctk.CTkLabel(sb, text="MODULES",
                     font=ctk.CTkFont(size=9, weight="bold"), text_color=TEXT_LO,
        ).grid(row=3, column=0, padx=20, pady=(0, 8), sticky="w")

        self._nav_btns = {}
        for r, (key, label) in enumerate([
            ("sorting",   "01  Sorting"),
            ("mst",       "02  MST"),
            ("recursion", "03  Recursion"),
        ], start=4):
            btn = ctk.CTkButton(
                sb, text=label, anchor="w", height=38,
                corner_radius=6, font=ctk.CTkFont(size=13),
                fg_color="transparent", hover_color=BORDER,
                text_color=TEXT_MID, border_width=0,
                command=lambda k=key: self._show(k))
            btn.grid(row=r, column=0, padx=12, pady=2, sticky="ew")
            self._nav_btns[key] = btn

        ctk.CTkLabel(sb, text="Algorithms & Complexity\nTerm 2  ·  SY 2025–2026",
                     font=ctk.CTkFont(size=9), text_color=TEXT_LO, justify="left",
        ).grid(row=7, column=0, padx=20, pady=20, sticky="sw")

    def _build_content(self):
        content = ctk.CTkFrame(self, fg_color=BG, corner_radius=0)
        content.grid(row=0, column=1, sticky="nsew")
        content.grid_columnconfigure(0, weight=1)
        content.grid_rowconfigure(0, weight=1)

        self.sorting_view   = SortingView(content, self.sorting_controller)
        self.graph_view     = GraphView(content, self.graph_controller)
        self.recursion_view = RecursionView(content, self.recursion_controller)

        for frame in (self.sorting_view, self.graph_view, self.recursion_view):
            frame.grid(row=0, column=0, sticky="nsew")

        self._frames = {
            "sorting":   self.sorting_view,
            "mst":       self.graph_view,
            "recursion": self.recursion_view,
        }

    def _show(self, key):
        self._frames[key].tkraise()
        for k, btn in self._nav_btns.items():
            active = k == key
            btn.configure(
                fg_color=CARD      if active else "transparent",
                text_color=TEXT_HI if active else TEXT_MID,
                border_width=1     if active else 0,
                border_color=BORDER,
            )


def main():
    app = AppWindow()
    app.mainloop()


if __name__ == "__main__":
    main()
