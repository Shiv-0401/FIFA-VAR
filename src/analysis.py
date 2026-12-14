"""Summary statistics and bias-pattern detection over var_errors.csv."""

import pandas as pd

from src.classification import load_var_errors
from src.config import DATA_CLEANED_DIR


def summary_statistics(df: pd.DataFrame | None = None) -> dict:
    """Returns headline counts and rates for the incident log."""
    df = df if df is not None else load_var_errors()
    return {
        "total_incidents": len(df),
        "by_failure_type": df["failure_type"].value_counts().to_dict(),
        "by_ai_system": df["ai_system"].value_counts().to_dict(),
        "mean_severity": df["severity_score"].mean(),
        "outcome_affected_count": df["outcome_affected"].astype(str).str.lower().eq("yes").sum(),
    }


def _explode_teams(df: pd.DataFrame) -> pd.DataFrame:
    """Splits the 'teams' column (e.g. 'Brazil vs Argentina') into one row per team."""
    exploded = df.copy()
    exploded["team"] = exploded["teams"].astype(str).str.split(r"\s+vs\.?\s+|\s+v\s+", regex=True)
    exploded = exploded.explode("team")
    exploded["team"] = exploded["team"].str.strip()
    return exploded


def severity_by_team(df: pd.DataFrame | None = None) -> pd.Series:
    """Mean severity score per team, across all incidents involving them."""
    df = df if df is not None else load_var_errors()
    exploded = _explode_teams(df)
    return exploded.groupby("team")["severity_score"].mean().sort_values(ascending=False)


def severity_by_match(df: pd.DataFrame | None = None) -> pd.Series:
    """Mean severity score per match."""
    df = df if df is not None else load_var_errors()
    return df.groupby(["match_id", "teams"])["severity_score"].mean().sort_values(ascending=False)


def with_venue(df: pd.DataFrame | None = None) -> pd.DataFrame:
    """Joins var_errors.csv against data/cleaned/matches_cleaned.csv (produced by
    src.data_cleaning) on match_id, to attach a venue column. If that file
    hasn't been generated yet, returns df unchanged (no venue column).
    """
    df = df if df is not None else load_var_errors()
    matches_path = DATA_CLEANED_DIR / "matches_cleaned.csv"
    if not matches_path.exists():
        return df
    matches = pd.read_csv(matches_path)[["match_id", "venue"]]
    # var_errors.csv uses text IDs (e.g. "iran_egypt_group") while the API pull
    # uses integers, so compare both as strings rather than failing the merge.
    matches["match_id"] = matches["match_id"].astype(str)
    df = df.assign(match_id=df["match_id"].astype(str))
    return df.merge(matches, on="match_id", how="left")


def _flag_group(df: pd.DataFrame, group_col: str, z_threshold: float) -> pd.DataFrame:
    stats = df.groupby(group_col).agg(
        incident_count=(group_col, "count"),
        mean_severity=("severity_score", "mean"),
    )
    for col in ["incident_count", "mean_severity"]:
        mean, std = stats[col].mean(), stats[col].std()
        stats[f"{col}_z"] = (stats[col] - mean) / std if std else 0
    flagged = stats[
        (stats["incident_count_z"].abs() >= z_threshold)
        | (stats["mean_severity_z"].abs() >= z_threshold)
    ]
    return flagged.sort_values("mean_severity_z", ascending=False)


def flag_bias_patterns(df: pd.DataFrame | None = None, z_threshold: float = 1.5) -> dict:
    """Flags teams and venues whose incident rate or severity deviates well
    beyond the field average (z-score based), as a starting point for deeper
    review. Returns {"by_team": DataFrame, "by_venue": DataFrame}.

    This is a screening heuristic, not a statistical proof of bias: incident
    counts here are small-sample and self-reported, so flags should be read as
    "worth investigating" rather than "confirmed disparity".
    """
    df = with_venue(df) if df is None else df
    exploded = _explode_teams(df)

    by_team = _flag_group(exploded, "team", z_threshold)
    by_venue = _flag_group(df, "venue", z_threshold) if "venue" in df.columns else pd.DataFrame()
    return {"by_team": by_team, "by_venue": by_venue}


if __name__ == "__main__":
    stats = summary_statistics()
    print(stats)
