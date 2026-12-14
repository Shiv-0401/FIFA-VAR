"""Loads raw football-data.org JSON from data/raw and normalizes it into
a flat matches table saved to data/cleaned.

This is separate from the manually-curated var_errors.csv, which holds the
VAR/offside incident classifications themselves.
"""

import json
from pathlib import Path

import pandas as pd

from src.config import DATA_CLEANED_DIR, DATA_RAW_DIR


def load_raw_json(filename: str) -> dict:
    """Loads a single raw JSON file saved by src.data_collection."""
    path = DATA_RAW_DIR / filename
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


def load_all_raw_json(pattern: str = "*.json") -> list[dict]:
    """Loads every raw JSON file in data/raw matching the given glob pattern."""
    return [json.loads(p.read_text(encoding="utf-8")) for p in sorted(DATA_RAW_DIR.glob(pattern))]


def matches_to_dataframe(raw_payload: dict) -> pd.DataFrame:
    """Flattens a football-data.org /matches response into a tidy DataFrame."""
    matches = raw_payload.get("matches", [])
    rows = []
    for m in matches:
        rows.append(
            {
                "match_id": m.get("id"),
                "date": m.get("utcDate"),
                "status": m.get("status"),
                "matchday": m.get("matchday"),
                "stage": m.get("stage"),
                "venue": m.get("venue"),
                "home_team": (m.get("homeTeam") or {}).get("name"),
                "away_team": (m.get("awayTeam") or {}).get("name"),
                "home_score": (m.get("score", {}).get("fullTime") or {}).get("home"),
                "away_score": (m.get("score", {}).get("fullTime") or {}).get("away"),
            }
        )
    return pd.DataFrame(rows)


CURATED_FIELDS = ["venue", "source_url"]


def keep_curated_fields(df: pd.DataFrame, existing_path: Path) -> pd.DataFrame:
    """Carries hand-sourced venue/source_url values over from an existing
    cleaned file, so a rebuild from the API (which has no venues) doesn't wipe
    them. A value the API does provide wins over the curated one.
    """
    if not existing_path.exists():
        return df
    existing = pd.read_csv(existing_path, dtype={"venue": "object"})
    keep = [c for c in CURATED_FIELDS if c in existing.columns]
    if not keep:
        return df
    curated = existing.set_index("match_id")[keep]
    df = df.copy()
    for col in keep:
        from_file = df["match_id"].map(curated[col])
        df[col] = df[col].where(df[col].notna(), from_file) if col in df.columns else from_file
    return df


def clean_and_save_matches(raw_filename: str, out_filename: str = "matches_cleaned.csv") -> str:
    """Cleans one raw matches JSON file and writes it to data/cleaned."""
    raw_payload = load_raw_json(raw_filename)
    df = matches_to_dataframe(raw_payload)
    DATA_CLEANED_DIR.mkdir(parents=True, exist_ok=True)
    out_path = DATA_CLEANED_DIR / out_filename
    df = keep_curated_fields(df, out_path)
    df.to_csv(out_path, index=False)
    return str(out_path)


if __name__ == "__main__":
    raw_files = sorted(DATA_RAW_DIR.glob("matches_*.json"))
    if not raw_files:
        print("No raw match files found in data/raw. Run src/data_collection.py first.")
    else:
        saved_to = clean_and_save_matches(raw_files[-1].name)
        print(f"Saved cleaned matches to {saved_to}")
