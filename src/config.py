"""Shared paths and constants used across the src modules."""

from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
DATA_RAW_DIR = PROJECT_ROOT / "data" / "raw"
DATA_CLEANED_DIR = PROJECT_ROOT / "data" / "cleaned"
REPORTS_DIR = PROJECT_ROOT / "reports"

VAR_ERRORS_CSV = DATA_CLEANED_DIR / "var_errors.csv"

# football-data.org
FOOTBALL_DATA_BASE_URL = "https://api.football-data.org/v4"
WORLD_CUP_2026_COMPETITION_CODE = "WC"

VAR_ERRORS_COLUMNS = [
    "match_id",
    "date",
    "teams",
    "incident_description",
    "ai_system",
    "failure_type",
    "nist_map",
    "nist_measure",
    "nist_manage",
    "nist_govern",
    "cisa_infrastructure_risk",
    "severity_score",
    "outcome_affected",
    "countermeasure_technical",
    "countermeasure_policy",
]
