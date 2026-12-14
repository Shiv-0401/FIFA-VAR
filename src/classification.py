"""Classification schema for VAR/offside AI failures, mapped against the
NIST AI Risk Management Framework (Map / Measure / Manage / Govern) and
CISA's critical-infrastructure risk framing.

Use `append_var_incident` to add one manually-reviewed incident at a time to
data/cleaned/var_errors.csv, after transcribing it from match footage or
post-match officiating reports (see src.data_collection.add_manual_var_incident).
"""

import pandas as pd

from src.config import VAR_ERRORS_COLUMNS, VAR_ERRORS_CSV, VAR_ERRORS_OPTIONAL_COLUMNS

# Controlled vocabulary for failure_type. Not enforced strictly (officiating
# incidents don't always fit neatly), but used as a reference when classifying.
FAILURE_TYPES = [
    "false_positive",       # flagged an incident that was not actually a violation
    "false_negative",       # missed a genuine violation
    "sensor_tracking_error",  # SAOT/limb-tracking/ball-tracking data was wrong
    "human_override_error",  # correct AI signal, incorrect referee/VAR decision
    "delayed_decision",     # correct outcome, disruptive delay
    "communication_failure",  # breakdown between VAR booth and on-field referee
    "rule_misapplication",  # correct data, wrong rule applied
    "other",
]

# 1 (cosmetic / no material effect) to 5 (directly changed the match outcome)
SEVERITY_SCALE = {
    1: "No effect on play or officiating decision",
    2: "Minor disruption, decision unaffected",
    3: "Contributed to an incorrect decision, outcome unclear",
    4: "Caused an incorrect decision with in-game consequences",
    5: "Directly changed a match outcome (goal, red card, result)",
}


def validate_incident(incident: dict) -> list[str]:
    """Returns a list of validation warnings for an incident dict (empty if clean)."""
    warnings = []
    missing = [c for c in VAR_ERRORS_COLUMNS if c not in incident]
    if missing:
        warnings.append(f"Missing fields: {missing}")
    if incident.get("failure_type") and incident["failure_type"] not in FAILURE_TYPES:
        warnings.append(
            f"failure_type '{incident['failure_type']}' not in controlled vocabulary {FAILURE_TYPES}"
        )
    severity = incident.get("severity_score")
    if severity is not None and severity not in SEVERITY_SCALE:
        warnings.append(f"severity_score {severity} must be one of {list(SEVERITY_SCALE)}")
    return warnings


def append_var_incident(incident: dict) -> pd.DataFrame:
    """Validates and appends one incident row to data/cleaned/var_errors.csv.

    Any column from VAR_ERRORS_COLUMNS or VAR_ERRORS_OPTIONAL_COLUMNS not
    supplied is left blank.
    """
    warnings = validate_incident(incident)
    if warnings:
        raise ValueError("Incident failed validation: " + "; ".join(warnings))

    df = load_var_errors()
    row = {col: incident.get(col, "") for col in VAR_ERRORS_COLUMNS + VAR_ERRORS_OPTIONAL_COLUMNS}
    df = pd.concat([df, pd.DataFrame([row])], ignore_index=True)
    df.to_csv(VAR_ERRORS_CSV, index=False)
    return df


def load_var_errors() -> pd.DataFrame:
    """Loads var_errors.csv, creating an empty templated file if it doesn't exist."""
    if not VAR_ERRORS_CSV.exists():
        VAR_ERRORS_CSV.parent.mkdir(parents=True, exist_ok=True)
        pd.DataFrame(columns=VAR_ERRORS_COLUMNS).to_csv(VAR_ERRORS_CSV, index=False)
    return pd.read_csv(VAR_ERRORS_CSV)
