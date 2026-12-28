"""Plotting functions for the VAR error log, styled as a VAR review room
replay graphic.

Colour is assigned by the job it does:
- failure types are categories -> neutral bars, so colour never implies risk.
- severity is referee-card coloured (green / yellow / red) and always paired
  with a card-shaped marker and a LOW / MODERATE / HIGH label.
- bias z-scores are signed deviation -> red above / green below the field
  average, always paired with an up/down arrow and the signed value.

Every function returns the Matplotlib Figure so it can be displayed inline in
a notebook or saved to reports/ via fig.savefig(...).
"""

import functools
import os
import urllib.request
from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd
from matplotlib import font_manager
from matplotlib.lines import Line2D
from matplotlib.path import Path as MplPath

from src.classification import FAILURE_TYPES, load_var_errors

# ---------------------------------------------------------------------------
# Shared "VAR review room" style
# ---------------------------------------------------------------------------
# Dark broadcast screens, a pitch-green offside grid, referee card colours for
# severity. Every chart in this module is drawn inside `_var_style`, so the
# palette below is the single source of truth (src.report reuses it too).

SCREEN = "#0F1419"      # figure background
PANEL = "#1A2129"       # plot area
GRID = "#2C3640"        # neutral grid lines, spines
TEXT = "#EDEFF2"
MUTED = "#9AA5B1"
PITCH_GREEN = "#3FA34D"  # low risk + offside lines
YELLOW_CARD = "#F2C230"  # moderate
RED_CARD = "#E5484D"     # high
BROADCAST = "#00B4D8"    # titles accent, the "VAR" tag

TITLE_FONT = "Barlow Condensed"
MONO_FONT = "IBM Plex Mono"

# Severity tiers on the 1-5 severity_score scale. Colour is never used alone:
# every tier also carries its label and a card-shaped marker.
SEVERITY_TIERS = [
    ("LOW", PITCH_GREEN, "1-2"),
    ("MODERATE", YELLOW_CARD, "3"),
    ("HIGH", RED_CARD, "4-5"),
]


def severity_tier(score: float) -> tuple[str, str]:
    """Maps a (possibly averaged) 1-5 severity score to (label, colour)."""
    if score < 2.5:
        label, color, _ = SEVERITY_TIERS[0]
    elif score < 3.5:
        label, color, _ = SEVERITY_TIERS[1]
    else:
        label, color, _ = SEVERITY_TIERS[2]
    return label, color


# A referee card held up at a slight tilt, usable as a Matplotlib marker.
def _card_path(tilt_deg: float = 10.0) -> MplPath:
    import math

    w, h = 0.30, 0.5
    t = math.radians(tilt_deg)
    corners = [(-w, -h), (w, -h), (w, h), (-w, h), (-w, -h)]
    rotated = [(x * math.cos(t) - y * math.sin(t), x * math.sin(t) + y * math.cos(t)) for x, y in corners]
    codes = [MplPath.MOVETO] + [MplPath.LINETO] * 3 + [MplPath.CLOSEPOLY]
    return MplPath(rotated, codes)


CARD_MARKER = _card_path()

# Fonts come from the Google Fonts repository and are cached locally on first
# use. Offline, Matplotlib falls back to its default font (with a warning).
_FONT_CACHE = Path(os.environ.get("FIFA_VAR_FONT_CACHE", Path.home() / ".cache" / "fifa-var" / "fonts"))
_GOOGLE_FONTS = {
    "BarlowCondensed-Regular.ttf": "ofl/barlowcondensed/BarlowCondensed-Regular.ttf",
    "BarlowCondensed-Medium.ttf": "ofl/barlowcondensed/BarlowCondensed-Medium.ttf",
    "BarlowCondensed-SemiBold.ttf": "ofl/barlowcondensed/BarlowCondensed-SemiBold.ttf",
    "IBMPlexMono-Regular.ttf": "ofl/ibmplexmono/IBMPlexMono-Regular.ttf",
    "IBMPlexMono-Medium.ttf": "ofl/ibmplexmono/IBMPlexMono-Medium.ttf",
}


@functools.lru_cache(maxsize=1)
def _register_fonts() -> None:
    for filename, repo_path in _GOOGLE_FONTS.items():
        target = _FONT_CACHE / filename
        if not target.exists():
            try:
                _FONT_CACHE.mkdir(parents=True, exist_ok=True)
                url = f"https://github.com/google/fonts/raw/main/{repo_path}"
                with urllib.request.urlopen(url, timeout=10) as resp:
                    target.write_bytes(resp.read())
            except OSError:
                continue
        font_manager.fontManager.addfont(str(target))


def _rc() -> dict:
    _register_fonts()
    return {
        "figure.facecolor": SCREEN,
        "savefig.facecolor": SCREEN,
        "axes.facecolor": PANEL,
        "axes.edgecolor": GRID,
        "axes.labelcolor": MUTED,
        "axes.titlecolor": TEXT,
        "axes.spines.top": False,
        "axes.spines.right": False,
        "axes.axisbelow": True,
        "text.color": TEXT,
        "xtick.color": MUTED,
        "ytick.color": MUTED,
        "xtick.labelcolor": MUTED,
        "ytick.labelcolor": MUTED,
        "font.family": TITLE_FONT,
        "font.size": 12,
        "axes.labelsize": 12,
        "xtick.labelsize": 11,
        "ytick.labelsize": 12,
        "legend.frameon": False,
        "legend.labelcolor": TEXT,
        "grid.color": GRID,
        "grid.linewidth": 1,
    }


def _var_style(func):
    """Runs a plotting function inside the shared VAR style."""

    @functools.wraps(func)
    def wrapper(*args, **kwargs):
        with plt.rc_context(_rc()):
            return func(*args, **kwargs)

    return wrapper


def _mono(size: float = 10, weight: str = "regular") -> dict:
    return {"fontfamily": MONO_FONT, "fontsize": size, "fontweight": weight}


def _broadcast_title(fig, title: str, subtitle: str | None = None) -> None:
    """TV replay graphic header: cyan VAR tag, uppercase title, muted subtitle."""
    tag = fig.text(
        0.02, 0.965, "VAR", ha="left", va="top", color=SCREEN, fontsize=13, fontweight="semibold",
        bbox={"boxstyle": "square,pad=0.35", "facecolor": BROADCAST, "edgecolor": "none"},
    )
    fig.canvas.draw()  # resolve the tag's size so the title can sit beside it
    bbox = tag.get_window_extent().transformed(fig.transFigure.inverted())
    fig.text(bbox.x1 + 0.018, 0.965, title.upper(), ha="left", va="top",
             color=TEXT, fontsize=17, fontweight="semibold")
    if subtitle:
        fig.text(0.02, 0.965 - bbox.height - 0.03, subtitle, ha="left", va="top", color=MUTED, fontsize=12)


def _offside_grid(ax, positions) -> None:
    """Thin pitch-green vertical lines behind the data, like broadcast offside lines."""
    for x in positions:
        ax.axvline(x, color=PITCH_GREEN, linewidth=0.8, alpha=0.55, zorder=0)


def _finish(fig, height_in: float) -> None:
    """Leaves a fixed band at the top of the figure for the broadcast header."""
    fig.tight_layout(rect=(0, 0, 1, 1 - 0.95 / height_in))


def _severity_legend(ax, loc: str = "lower right") -> None:
    handles = [
        Line2D([], [], linestyle="none", marker=CARD_MARKER, markersize=13, markerfacecolor=color,
               markeredgecolor=SCREEN, label=f"{label} ({rng})")
        for label, color, rng in SEVERITY_TIERS
    ]
    ax.legend(handles=handles, loc=loc, fontsize=11, handletextpad=0.3, borderaxespad=0.6)

@_var_style
def plot_failure_type_distribution(df: pd.DataFrame | None = None):
    """Incident counts per failure_type, in the fixed FAILURE_TYPES order.

    Failure types are categories, not severity, so the bars stay neutral and
    green/yellow/red are kept for severity only.
    """
    df = df if df is not None else load_var_errors()
    counts = df["failure_type"].value_counts().reindex(FAILURE_TYPES).fillna(0)

    height = 5.4
    fig, ax = plt.subplots(figsize=(9, height))
    labels = [name.replace("_", " ").upper() for name in counts.index]
    ax.barh(labels, counts.values, color=MUTED, height=0.58)
    ax.invert_yaxis()
    for y, value in enumerate(counts.values):
        ax.text(value + 0.08, y, f"{int(value):02d}", va="center", ha="left", color=TEXT, **_mono(11, "medium"))

    _offside_grid(ax, range(1, int(counts.max()) + 2))
    ax.set_xlim(0, counts.max() + 1)
    ax.set_xlabel("Incident count")
    ax.spines["left"].set_visible(False)
    ax.spines["bottom"].set_color(GRID)
    ax.tick_params(axis="y", length=0)
    _broadcast_title(fig, "Failures by type", "VAR / offside AI incidents, 2026 World Cup")
    _finish(fig, height)
    return fig


def _severity_barh(ax, labels, values) -> None:
    """Horizontal severity bars: card colour + card marker + tier label per bar."""
    tiers = [severity_tier(v) for v in values]
    # Position by index, not label: two matches can share a "teams" label.
    ax.barh(range(len(values)), values, color=[color for _, color in tiers], height=0.62)
    ax.set_yticks(range(len(values)), list(labels))
    ax.invert_yaxis()
    for y, (value, (label, color)) in enumerate(zip(values, tiers)):
        ax.plot(value + 0.16, y, linestyle="none", marker=CARD_MARKER, markersize=14,
                markerfacecolor=color, markeredgecolor=SCREEN, markeredgewidth=1)
        ax.text(value + 0.32, y, f"{label}  {value:.1f}", va="center", ha="left", color=TEXT, **_mono(10, "medium"))

    _offside_grid(ax, range(1, 6))
    ax.set_xlim(0, 6.6)
    ax.set_xticks(range(0, 6))
    ax.set_xlabel("Mean severity score (1-5)")
    ax.spines["left"].set_visible(False)
    ax.spines["bottom"].set_bounds(0, 5)
    ax.tick_params(axis="y", length=0)


@_var_style
def plot_severity_by_match(df: pd.DataFrame | None = None, top_n: int = 15):
    """Mean severity per match, coloured and labelled by referee-card tier."""
    df = df if df is not None else load_var_errors()
    by_match = (
        df.groupby(["match_id", "teams"])["severity_score"]
        .mean()
        .sort_values(ascending=False)
        .head(top_n)
    )

    height = max(4.5, 1.6 + 0.42 * len(by_match))
    fig, ax = plt.subplots(figsize=(9, height))
    _severity_barh(ax, by_match.index.get_level_values("teams"), by_match.values)
    _severity_legend(ax)
    _broadcast_title(fig, "Severity by match", f"Mean severity score, top {len(by_match)} matches")
    _finish(fig, height)
    return fig


@_var_style
def plot_severity_by_team(df: pd.DataFrame | None = None):
    """Mean severity per team, coloured and labelled by referee-card tier."""
    from src.analysis import severity_by_team

    by_team = severity_by_team(df).dropna()
    height = max(4.5, 1.6 + 0.36 * len(by_team))
    fig, ax = plt.subplots(figsize=(9, height))
    _severity_barh(ax, by_team.index, by_team.values)
    _severity_legend(ax)
    _broadcast_title(fig, "Severity by team", "Mean severity across every incident a team was involved in")
    _finish(fig, height)
    return fig


@_var_style
def plot_bias_flags(flagged: pd.DataFrame, title: str = "Flagged Deviation from Field Average"):
    """Diverging bar chart of z-scores for teams/venues flagged by
    src.analysis.flag_bias_patterns. Red/up = more severe than the field
    average, green/down = less severe.
    """
    height = max(3.6, 1.9 + 0.5 * len(flagged))
    fig, ax = plt.subplots(figsize=(9, height))
    _broadcast_title(fig, title, "Red, arrow up: more severe than the field average.  Green, arrow down: less severe.")
    if flagged.empty:
        ax.text(0.5, 0.5, "NO GROUPS CROSSED THE FLAG THRESHOLD", ha="center", va="center",
                transform=ax.transAxes, color=MUTED, fontsize=14)
        ax.set_xticks([])
        ax.set_yticks([])
        ax.spines["left"].set_visible(False)
        ax.spines["bottom"].set_visible(False)
        _finish(fig, height)
        return fig

    values = flagged["mean_severity_z"]
    colors = [RED_CARD if v >= 0 else PITCH_GREEN for v in values]
    ax.barh(range(len(values)), values.values, color=colors, height=0.56)
    ax.set_yticks(range(len(values)), list(values.index))
    ax.invert_yaxis()

    reach = max(2.5, values.abs().max() + 1.4)
    for y, v in enumerate(values.values):
        arrow, side = ("\u2191", "ABOVE") if v >= 0 else ("\u2193", "BELOW")
        sign = "+" if v >= 0 else "\u2212"
        ax.text(v + (0.08 if v >= 0 else -0.08), y, f"{arrow} {sign}{abs(v):.2f} {side}",
                va="center", ha="left" if v >= 0 else "right", color=TEXT, **_mono(10, "medium"))

    _offside_grid(ax, [x for x in range(-int(reach), int(reach) + 1) if x != 0])
    ax.axvline(0, color=TEXT, linewidth=1.2, zorder=3)
    ax.set_xlim(-reach, reach)
    ax.set_xlabel("Severity z-score vs. field average")
    ax.spines["left"].set_visible(False)
    ax.tick_params(axis="y", length=0)
    _finish(fig, height)
    return fig


def save_all_charts(out_dir: Path, df: pd.DataFrame | None = None, dpi: int = 150) -> list[Path]:
    """Renders every chart to PNG in out_dir (for the README / reports)."""
    from src.analysis import flag_bias_patterns

    df = df if df is not None else load_var_errors()
    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    flags = flag_bias_patterns(df)
    charts = {
        "chart_failure_types.png": plot_failure_type_distribution(df),
        "chart_severity_by_match.png": plot_severity_by_match(df),
        "chart_severity_by_team.png": plot_severity_by_team(df),
        "chart_bias_flags_teams.png": plot_bias_flags(flags["by_team"], title="Flagged teams: severity deviation"),
        "chart_bias_flags_venues.png": plot_bias_flags(flags["by_venue"], title="Flagged venues: severity deviation"),
    }
    paths = []
    for name, fig in charts.items():
        fig.savefig(out_dir / name, dpi=dpi)
        plt.close(fig)
        paths.append(out_dir / name)
    return paths


if __name__ == "__main__":
    from src.config import PROJECT_ROOT

    for path in save_all_charts(PROJECT_ROOT / "docs" / "screenshots"):
        print(f"wrote {path.relative_to(PROJECT_ROOT)}")
