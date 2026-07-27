"""Pulls match data from the football-data.org API and stores raw JSON responses.

VAR/offside incident details are not published by FIFA in any structured feed,
so those must be entered manually via `add_manual_var_incident` after watching
match footage or reading post-match reports.
"""

import json
import os
from datetime import datetime, timezone

import requests
import certifi
import os
os.environ['SSL_CERT_FILE'] = certifi.where()
from dotenv import load_dotenv
load_dotenv()

import urllib3
urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

from src.config import (
    DATA_RAW_DIR,
    FOOTBALL_DATA_BASE_URL,
    WORLD_CUP_2026_COMPETITION_CODE,
)


def _auth_headers() -> dict:
    api_key = os.environ.get("FOOTBALL_DATA_API_KEY")
    if not api_key:
        raise RuntimeError(
            "FOOTBALL_DATA_API_KEY is not set. Copy .env.example to .env, "
            "add your key, and load it into the environment before running."
        )
    return {"X-Auth-Token": api_key}


def fetch_matches(competition_code: str = WORLD_CUP_2026_COMPETITION_CODE) -> dict:
    """Fetches all matches for a competition from football-data.org."""
    url = f"{FOOTBALL_DATA_BASE_URL}/competitions/{competition_code}/matches"
    response = requests.get(url, headers=_auth_headers(), timeout=30, verify=False)
    response.raise_for_status()
    return response.json()


def save_raw_response(payload: dict, label: str) -> str:
    """Saves a raw JSON API response to data/raw with a timestamped filename."""
    DATA_RAW_DIR.mkdir(parents=True, exist_ok=True)
    timestamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    out_path = DATA_RAW_DIR / f"{label}_{timestamp}.json"
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(payload, f, indent=2)
    return str(out_path)


def collect_world_cup_matches(competition_code: str = WORLD_CUP_2026_COMPETITION_CODE) -> str:
    """Fetches match data and saves the raw response. Returns the saved file path."""
    payload = fetch_matches(competition_code)
    return save_raw_response(payload, label=f"matches_{competition_code}")


def add_manual_var_incident(**incident_fields) -> None:
    """Placeholder for manually entering a VAR/offside incident.

    FIFA does not publish a public VAR incident log, so each entry has to be
    transcribed by hand (e.g. from match footage or post-match reports) and
    appended to data/cleaned/var_errors.csv using this schema:
    match_id, date, teams, incident_description, ai_system, failure_type,
    nist_map, nist_measure, nist_manage, nist_govern, cisa_infrastructure_risk,
    severity_score, outcome_affected, countermeasure_technical, countermeasure_policy.

    Use src.classification.append_var_incident(incident_fields) to actually
    write a validated row to the CSV.
    """
    raise NotImplementedError(
        "Manual entry is not automated. Use src.classification.append_var_incident() "
        "with the incident fields once you've reviewed the match footage."
    )


if __name__ == "__main__":
    saved_to = collect_world_cup_matches()
    print(f"Saved raw match data to {saved_to}")
