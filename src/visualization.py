"""Plotting functions for the VAR error log.

Color is assigned by the job it does, not by default cycling:
- failure types are categorical identities -> fixed-order categorical hues.
- severity is a magnitude -> single-hue sequential ramp (light = low, dark = high).
- bias z-scores are a deviation from zero in either direction -> diverging blue/red.

Every function returns the Matplotlib Figure so it can be displayed inline in
a notebook or saved to reports/ via fig.savefig(...).
"""

import matplotlib.pyplot as plt
import pandas as pd

from src.classification import FAILURE_TYPES, load_var_errors

# Fixed-order categorical palette (first slots of the validated default set).
CATEGORICAL = ["#2a78d6", "#eb6834", "#1baf7a", "#eda100", "#e87ba4", "#008300", "#4a3aa7", "#e34948"]

# Single-hue sequential ramp, light -> dark, for magnitude (severity).
SEQUENTIAL_BLUE = ["#cde2fb", "#9ec5f4", "#6da7ec", "#3987e5", "#256abf", "#184f95", "#0d366b"]

# Diverging pair for signed deviation (z-scores): blue = below average, red = above.
DIVERGING_NEG, DIVERGING_MID, DIVERGING_POS = "#2a78d6", "#c3c2b7", "#e34948"

MUTED = "#898781"
GRIDLINE = "#e1e0d9"
TEXT_PRIMARY = "#0b0b0b"


def _style_axes(ax):
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.spines["left"].set_visible(False)
    ax.tick_params(colors=MUTED)
    ax.yaxis.grid(True, color=GRIDLINE, linewidth=1)
    ax.set_axisbelow(True)


def plot_failure_type_distribution(df: pd.DataFrame | None = None):
    """Bar chart of incident counts per failure_type, in a fixed category order."""
    df = df if df is not None else load_var_errors()
    counts = df["failure_type"].value_counts().reindex(FAILURE_TYPES).fillna(0)

    fig, ax = plt.subplots(figsize=(9, 5))
    colors = CATEGORICAL[: len(counts)]
    bars = ax.bar(counts.index, counts.values, color=colors, width=0.6)
    for bar, value in zip(bars, counts.values):
        if value > 0:
            ax.text(bar.get_x() + bar.get_width() / 2, value, f"{int(value)}",
                     ha="center", va="bottom", color=TEXT_PRIMARY, fontsize=9)

    ax.set_title("VAR/Offside AI Failures by Type", color=TEXT_PRIMARY, fontsize=13)
    ax.set_ylabel("Incident count", color=MUTED)
    ax.set_xticks(range(len(counts.index)))
    ax.set_xticklabels(counts.index, rotation=30, ha="right")
    _style_axes(ax)
    fig.tight_layout()
    return fig


def plot_severity_by_match(df: pd.DataFrame | None = None, top_n: int = 15):
    """Horizontal bar chart of mean severity per match, darker = more severe."""
    df = df if df is not None else load_var_errors()
    by_match = (
        df.groupby(["match_id", "teams"])["severity_score"]
        .mean()
        .sort_values(ascending=False)
        .head(top_n)
    )

    fig, ax = plt.subplots(figsize=(9, max(4, 0.4 * len(by_match))))
    norm = by_match / 5.0  # severity_score is on a 1-5 scale
    colors = [SEQUENTIAL_BLUE[min(int(n * (len(SEQUENTIAL_BLUE) - 1)), len(SEQUENTIAL_BLUE) - 1)] for n in norm]
    ax.barh(by_match.index.get_level_values("teams"), by_match.values, color=colors)
    ax.invert_yaxis()

    ax.set_title("Mean Severity by Match", color=TEXT_PRIMARY, fontsize=13)
    ax.set_xlabel("Mean severity score (1-5)", color=MUTED)
    ax.xaxis.grid(True, color=GRIDLINE, linewidth=1)
    ax.set_axisbelow(True)
    ax.yaxis.grid(False)
    for spine in ["top", "right", "left"]:
        ax.spines[spine].set_visible(False)
    ax.tick_params(colors=MUTED)
    fig.tight_layout()
    return fig


def plot_severity_by_team(df: pd.DataFrame | None = None):
    """Bar chart of mean severity per team, darker = more severe."""
    from src.analysis import severity_by_team

    by_team = severity_by_team(df).dropna()
    fig, ax = plt.subplots(figsize=(9, 5))
    norm = by_team / 5.0
    colors = [SEQUENTIAL_BLUE[min(int(n * (len(SEQUENTIAL_BLUE) - 1)), len(SEQUENTIAL_BLUE) - 1)] for n in norm]
    ax.bar(by_team.index, by_team.values, color=colors, width=0.6)

    ax.set_title("Mean Severity by Team", color=TEXT_PRIMARY, fontsize=13)
    ax.set_ylabel("Mean severity score (1-5)", color=MUTED)
    ax.set_xticklabels(by_team.index, rotation=30, ha="right")
    _style_axes(ax)
    fig.tight_layout()
    return fig


def plot_bias_flags(flagged: pd.DataFrame, title: str = "Flagged Deviation from Field Average"):
    """Diverging bar chart of z-scores for teams/venues flagged by
    src.analysis.flag_bias_patterns. Blue = below average, red = above.
    """
    fig, ax = plt.subplots(figsize=(9, max(3, 0.4 * len(flagged))))
    if flagged.empty:
        ax.text(0.5, 0.5, "No groups crossed the flag threshold", ha="center", va="center", color=MUTED)
        ax.axis("off")
        return fig

    values = flagged["mean_severity_z"]
    colors = [DIVERGING_POS if v >= 0 else DIVERGING_NEG for v in values]
    ax.barh(values.index, values.values, color=colors)
    ax.axvline(0, color=DIVERGING_MID, linewidth=1)
    ax.invert_yaxis()

    ax.set_title(title, color=TEXT_PRIMARY, fontsize=13)
    ax.set_xlabel("Severity z-score vs. field average", color=MUTED)
    for spine in ["top", "right", "left"]:
        ax.spines[spine].set_visible(False)
    ax.tick_params(colors=MUTED)
    ax.xaxis.grid(True, color=GRIDLINE, linewidth=1)
    ax.set_axisbelow(True)
    fig.tight_layout()
    return fig
