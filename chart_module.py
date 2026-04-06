"""
chart_module.py
===============
Visualization layer — Algorithm Analysis and Simulation Toolkit
Developer 1: System Architect & Sorting Lead

Provides a self-contained CTkFrame subclass that embeds a live Matplotlib
figure directly inside the customtkinter Sorting Module frame.

Public API
──────────
    ChartPanel(parent, **kwargs)          → CTkFrame subclass, drop it in any layout
    ChartPanel.update_time_chart(data)    → redraw the execution-time bar chart
    ChartPanel.update_comparison_chart(data) → redraw the comparisons bar chart
    ChartPanel.update_both(results)       → convenience: update both from a
                                            list[BenchmarkResult] in one call
    ChartPanel.clear()                    → reset to empty placeholder state

Input contract (matches sorting_module.BenchmarkResult)
───────────────────────────────────────────────────────
    data : dict[str, float | int]
        Keys   → algorithm names  (e.g. "Bubble Sort", "Merge Sort", "Quick Sort")
        Values → numeric metric   (time_ms  OR  comparisons)

    results : list[BenchmarkResult]
        Each element is the TypedDict produced by sorting_module.benchmark().
"""

from __future__ import annotations

import tkinter as tk
from typing import Sequence

import customtkinter as ctk
import matplotlib
import matplotlib.pyplot as plt
import matplotlib.ticker as mticker
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from matplotlib.figure import Figure

# Use the non-interactive Agg backend so Matplotlib never opens its own window.
matplotlib.use("Agg")


# ─────────────────────────────────────────────────────────────────────────────
#  Design tokens  (must stay in sync with main_program.py palette)
# ─────────────────────────────────────────────────────────────────────────────

_BG          = "#181B28"   # matches AppWindow CONTENT_BG
_CARD        = "#252840"   # matches SortingView CARD
_SURFACE     = "#1E2130"   # matches SortingView SURFACE
_ACCENT      = "#4FC3F7"   # sky blue
_TEXT_MAIN   = "#D0D8EE"
_TEXT_DIM    = "#556070"
_GRID_LINE   = "#2A2F45"

# Per-algorithm accent colours — consistent with result-row colours in View
_ALGO_COLORS: dict[str, str] = {
    "Bubble Sort": "#EF5350",   # red   (slowest expectation)
    "Merge Sort":  "#FFA726",   # amber (middle)
    "Quick Sort":  "#66BB6A",   # green (fastest expectation)
}
_FALLBACK_COLORS = ["#4FC3F7", "#CE93D8", "#80CBC4", "#FFCC02", "#FF7043"]


# ─────────────────────────────────────────────────────────────────────────────
#  Helpers
# ─────────────────────────────────────────────────────────────────────────────

def _algo_color(name: str, idx: int) -> str:
    """Return a deterministic bar colour for *name*, with a fallback palette."""
    return _ALGO_COLORS.get(name, _FALLBACK_COLORS[idx % len(_FALLBACK_COLORS)])


def _apply_dark_style(ax: plt.Axes, fig: Figure) -> None:
    """
    Apply the dark-theme style to an Axes and its parent Figure.
    Called after every chart redraw so styles survive cla().
    """
    fig.patch.set_facecolor(_BG)
    ax.set_facecolor(_CARD)

    for spine in ax.spines.values():
        spine.set_edgecolor(_GRID_LINE)

    ax.tick_params(colors=_TEXT_MAIN, labelsize=9)
    ax.xaxis.label.set_color(_TEXT_MAIN)
    ax.yaxis.label.set_color(_TEXT_MAIN)
    ax.title.set_color(_ACCENT)
    ax.grid(axis="y", color=_GRID_LINE, linewidth=0.6, linestyle="--", alpha=0.7)
    ax.set_axisbelow(True)


def _bar_chart(
    ax: plt.Axes,
    fig: Figure,
    data: dict[str, float],
    title: str,
    ylabel: str,
    value_fmt: str = "{:.4f}",
) -> None:
    """
    Render a styled horizontal bar chart onto *ax*.

    Parameters
    ----------
    ax        : Axes to draw on (already cleared by caller).
    fig       : Parent Figure (needed for background colour).
    data      : {algorithm_name: numeric_value}
    title     : Chart title string.
    ylabel    : Y-axis label.
    value_fmt : Python format string applied to each bar label.
    """
    if not data:
        ax.text(
            0.5, 0.5, "No data — run a benchmark first.",
            ha="center", va="center", color=_TEXT_DIM,
            fontsize=11, transform=ax.transAxes,
        )
        _apply_dark_style(ax, fig)
        return

    labels = list(data.keys())
    values = list(data.values())
    colors = [_algo_color(name, i) for i, name in enumerate(labels)]

    bars = ax.bar(
        labels, values,
        color=colors,
        width=0.45,
        zorder=3,
        edgecolor=_BG,
        linewidth=1.2,
    )

    # Rounded-top glow effect: a thin translucent cap on each bar
    for bar, color in zip(bars, colors):
        cap_h = max(bar.get_height() * 0.04, 0.001)
        ax.bar(
            bar.get_x() + bar.get_width() / 2,
            cap_h,
            bottom=bar.get_height() - cap_h,
            width=bar.get_width(),
            color=color,
            alpha=0.55,
            zorder=4,
        )

    # Value labels above each bar
    max_val = max(values) if values else 1
    for bar, val in zip(bars, values):
        label_text = value_fmt.format(val)
        ax.text(
            bar.get_x() + bar.get_width() / 2,
            bar.get_height() + max_val * 0.015,
            label_text,
            ha="center", va="bottom",
            color=_TEXT_MAIN, fontsize=8.5,
            fontfamily="monospace",
        )

    # Pad y-axis top so labels are not clipped
    ax.set_ylim(0, max_val * 1.18)
    ax.set_title(title, fontsize=11, fontweight="bold", pad=10)
    ax.set_ylabel(ylabel, fontsize=9)
    ax.set_xlabel("")

    # Format large y-axis numbers with commas
    ax.yaxis.set_major_formatter(mticker.FuncFormatter(
        lambda x, _: f"{x:,.0f}" if x >= 1000 else f"{x:.4g}"
    ))

    _apply_dark_style(ax, fig)


# ─────────────────────────────────────────────────────────────────────────────
#  ChartPanel  — the embeddable widget
# ─────────────────────────────────────────────────────────────────────────────

class ChartPanel(ctk.CTkFrame):
    """
    A customtkinter frame that hosts two live Matplotlib charts side-by-side:
      • Left  — Execution Time (ms) bar chart
      • Right — Comparisons bar chart

    Drop-in usage inside SortingView
    ─────────────────────────────────
        self.chart_panel = ChartPanel(self)
        self.chart_panel.grid(row=N, column=0, sticky="nsew", padx=24, pady=8)

    Updating from the Controller
    ─────────────────────────────
        self.view.chart_panel.update_both(results)   # list[BenchmarkResult]

    The panel is completely self-contained: it manages its own Figure,
    FigureCanvasTkAgg, and resize behaviour.  Callers only interact through
    the three public update methods.
    """

    def __init__(self, parent, fig_height: float = 3.2, **kwargs):
        """
        Parameters
        ----------
        parent     : Any tkinter/customtkinter container.
        fig_height : Matplotlib figure height in inches.  Width is derived
                     automatically from the widget's pixel width at draw time.
        """
        super().__init__(parent, fg_color=_BG, corner_radius=12, **kwargs)
        self._fig_height = fig_height
        self._build()

    # ── Construction ──────────────────────────────────────────────────────────

    def _build(self) -> None:
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(1, weight=1)

        # ── Section header ────────────────────────────────────────────────────
        hdr = ctk.CTkFrame(self, fg_color=_SURFACE, corner_radius=8)
        hdr.grid(row=0, column=0, sticky="ew", padx=12, pady=(12, 0))
        hdr.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(
            hdr,
            text="📊  Performance Charts",
            font=ctk.CTkFont(size=13, weight="bold"),
            text_color=_ACCENT,
            anchor="w",
        ).grid(row=0, column=0, padx=14, pady=8, sticky="w")

        ctk.CTkLabel(
            hdr,
            text="Updates automatically after each benchmark run",
            font=ctk.CTkFont(size=10),
            text_color=_TEXT_DIM,
            anchor="e",
        ).grid(row=0, column=1, padx=14, pady=8, sticky="e")

        # ── Matplotlib Figure ─────────────────────────────────────────────────
        # Two subplots side-by-side: [time_ms | comparisons]
        self._fig, (self._ax_time, self._ax_cmp) = plt.subplots(
            1, 2,
            figsize=(10, self._fig_height),
            facecolor=_BG,
        )
        self._fig.subplots_adjust(left=0.07, right=0.97, top=0.88, bottom=0.12, wspace=0.35)

        # Draw empty placeholder state
        self._draw_placeholder(self._ax_time, self._fig, "Execution Time (ms)")
        self._draw_placeholder(self._ax_cmp,  self._fig, "Comparisons")

        # ── Embed canvas ──────────────────────────────────────────────────────
        # FigureCanvasTkAgg bridges Matplotlib ↔ Tkinter.
        # master= must be a plain tk widget; we use self._tk_host as the anchor.
        self._tk_host = tk.Frame(self, bg=_BG)
        self._tk_host.grid(row=1, column=0, sticky="nsew", padx=12, pady=(6, 12))
        self._tk_host.columnconfigure(0, weight=1)
        self._tk_host.rowconfigure(0, weight=1)

        self._canvas = FigureCanvasTkAgg(self._fig, master=self._tk_host)
        self._canvas_widget = self._canvas.get_tk_widget()
        self._canvas_widget.configure(bg=_BG, highlightthickness=0)
        self._canvas_widget.grid(row=0, column=0, sticky="nsew")

        # Bind resize so the figure fills the panel width dynamically
        self._canvas_widget.bind("<Configure>", self._on_resize)

        self._canvas.draw()

    # ── Resize handler ────────────────────────────────────────────────────────

    def _on_resize(self, event: tk.Event) -> None:
        """
        Reflow the Figure dimensions whenever the containing widget resizes.
        Converting pixel dimensions to inches requires the screen DPI.
        """
        dpi = self._fig.dpi
        new_w = max(event.width / dpi, 4.0)
        new_h = max(event.height / dpi, self._fig_height)
        self._fig.set_size_inches(new_w, new_h, forward=False)
        self._canvas.draw_idle()   # draw_idle is cheaper than draw; defers if busy

    # ── Internal draw helpers ─────────────────────────────────────────────────

    @staticmethod
    def _draw_placeholder(ax: plt.Axes, fig: Figure, subtitle: str) -> None:
        ax.cla()
        ax.text(
            0.5, 0.5,
            f"Run a benchmark to see\n{subtitle}",
            ha="center", va="center",
            color=_TEXT_DIM, fontsize=10,
            transform=ax.transAxes,
            multialignment="center",
        )
        _apply_dark_style(ax, fig)

    def _redraw(self) -> None:
        """
        Flush the Matplotlib canvas to screen.
        Must always be called after modifying axes so changes appear.
        """
        self._fig.subplots_adjust(left=0.07, right=0.97, top=0.88, bottom=0.12, wspace=0.35)
        self._canvas.draw_idle()

    # ── Public API ────────────────────────────────────────────────────────────

    def update_time_chart(self, data: dict[str, float]) -> None:
        """
        Redraw the left (execution time) chart.

        Parameters
        ----------
        data : dict[str, float]
            { "Bubble Sort": 52.3, "Merge Sort": 3.1, "Quick Sort": 1.8 }
            Keys must be algorithm names; values are times in milliseconds.
        """
        self._ax_time.cla()
        _bar_chart(
            ax=self._ax_time,
            fig=self._fig,
            data=data,
            title="Execution Time",
            ylabel="Time (ms)",
            value_fmt="{:.4f}",
        )
        self._redraw()

    def update_comparison_chart(self, data: dict[str, int]) -> None:
        """
        Redraw the right (comparisons) chart.

        Parameters
        ----------
        data : dict[str, int]
            { "Bubble Sort": 499500, "Merge Sort": 8714, "Quick Sort": 7231 }
            Keys must be algorithm names; values are integer comparison counts.
        """
        self._ax_cmp.cla()
        _bar_chart(
            ax=self._ax_cmp,
            fig=self._fig,
            data=data,
            title="Element Comparisons",
            ylabel="Comparisons",
            value_fmt="{:,.0f}",
        )
        self._redraw()

    def update_both(self, results: list[dict]) -> None:
        """
        Convenience method: update both charts from a list of BenchmarkResult
        dicts as returned by sorting_module.benchmark() or run_full_suite().

        Parameters
        ----------
        results : list[BenchmarkResult]
            Each dict must contain at minimum:
                "algorithm"  : str
                "time_ms"    : float
                "comparisons": int
        """
        time_data: dict[str, float] = {r["algorithm"]: r["time_ms"]    for r in results}
        cmp_data:  dict[str, int]   = {r["algorithm"]: r["comparisons"] for r in results}

        # Update both axes, then flush once — avoids two redraws
        self._ax_time.cla()
        _bar_chart(
            ax=self._ax_time, fig=self._fig,
            data=time_data,
            title="Execution Time",
            ylabel="Time (ms)",
            value_fmt="{:.4f}",
        )
        self._ax_cmp.cla()
        _bar_chart(
            ax=self._ax_cmp, fig=self._fig,
            data=cmp_data,
            title="Element Comparisons",
            ylabel="Comparisons",
            value_fmt="{:,.0f}",
        )
        self._redraw()

    def clear(self) -> None:
        """Reset both charts to their empty placeholder state."""
        self._draw_placeholder(self._ax_time, self._fig, "Execution Time (ms)")
        self._draw_placeholder(self._ax_cmp,  self._fig, "Comparisons")
        self._redraw()

    def destroy(self) -> None:
        """
        Clean up Matplotlib resources before the widget is destroyed.
        Prevents ResourceWarning leaks on window close.
        """
        plt.close(self._fig)
        super().destroy()
