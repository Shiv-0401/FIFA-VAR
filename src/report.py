"""Generates docs/incident_register.html: a broadcast-style VAR incident register.

Reads var_errors.csv as-is (no analysis is changed) and renders one row per
incident with a case ID, match, minute, a referee-card severity chip, a NIST
AI RMF function and a one-line summary. Styling lives in
docs/incident_register.css.

    python -m src.report
"""

import html
import re
from datetime import date

import pandas as pd

from src.classification import load_var_errors
from src.config import PROJECT_ROOT
from src.visualization import severity_tier

DOCS_DIR = PROJECT_ROOT / "docs"
REGISTER_HTML = DOCS_DIR / "incident_register.html"

# var_errors.csv carries free-text notes for all four NIST AI RMF functions
# but no single "category". For the register, each failure_type is filed under
# the function where that kind of failure primarily shows up.
NIST_FUNCTION_BY_FAILURE = {
    "false_positive": "MEASURE",        # the system's output was wrong
    "false_negative": "MEASURE",
    "sensor_tracking_error": "MEASURE",
    "human_override_error": "MANAGE",   # the response to the output went wrong
    "delayed_decision": "MANAGE",
    "communication_failure": "MANAGE",
    "rule_misapplication": "GOVERN",    # the rules/oversight around it failed
    "other": "MAP",                     # context the system was deployed into
}

SUMMARY_MAX_CHARS = 120


def case_id(row_index: int, year: int = 2026) -> str:
    """Stable case ID from the CSV row order, e.g. VAR-2026-014."""
    return f"VAR-{year}-{row_index + 1:03d}"


def match_minute(description: str) -> str:
    """Minute of the incident if the description states it, else an em dash."""
    found = re.search(r"\b(\d{1,3})(?:st|nd|rd|th)[- ]minute", description)
    if found:
        return f"{found.group(1)}'"
    if re.search(r"stoppage[- ]time", description, re.IGNORECASE):
        return "90+'"
    return "—"


def one_line_summary(description: str, limit: int = SUMMARY_MAX_CHARS) -> str:
    """First clause of the description, trimmed to a single readable line."""
    text = " ".join(str(description).split())
    comma = text.find(", ", 40)
    if 0 < comma <= limit:
        return text[:comma]
    if len(text) <= limit:
        return text
    return text[: text.rfind(" ", 0, limit)].rstrip(",;") + "…"


def _chip(score) -> str:
    label, _ = severity_tier(float(score))
    return (
        f'<span class="chip chip--{label.lower()}">'
        f'<span class="chip__card" aria-hidden="true"></span>'
        f'<span class="chip__label">{label}</span>'
        f'<span class="chip__score" aria-label="severity {int(score)} of 5">{int(score)}/5</span>'
        f"</span>"
    )


def _row(case: str, r: pd.Series) -> str:
    e = lambda v: html.escape(str(v))  # noqa: E731
    failure = str(r["failure_type"])
    nist = NIST_FUNCTION_BY_FAILURE.get(failure, "MAP")
    minute = match_minute(str(r["incident_description"]))
    minute_attr = ' aria-label="minute not recorded"' if minute == "—" else ""
    return f"""      <tr>
        <td class="col-case" data-label="Case"><span class="mono">{e(case)}</span></td>
        <td class="col-match" data-label="Match">
          <span class="match">{e(r["teams"])}</span>
          <span class="mono date">{e(r["date"])}</span>
        </td>
        <td class="col-min" data-label="Min"><span class="mono"{minute_attr}>{e(minute)}</span></td>
        <td class="col-sev" data-label="Severity">{_chip(r["severity_score"])}</td>
        <td class="col-nist" data-label="NIST AI RMF">
          <span class="nist">{nist}</span>
          <span class="failure">{e(failure.replace("_", " "))}</span>
        </td>
        <td class="col-summary" data-label="Summary">{e(one_line_summary(r["incident_description"]))}</td>
      </tr>"""


def build_register(df: pd.DataFrame | None = None) -> str:
    df = df if df is not None else load_var_errors()
    df = df.reset_index(drop=True)
    df["case_id"] = [case_id(i) for i in df.index]
    ordered = df.sort_values(["date", "case_id"])

    tiers = [severity_tier(float(s))[0] for s in df["severity_score"]]
    tally = "\n".join(
        f'        <li class="tally__item chip--{label.lower()}">'
        f'<span class="chip__card" aria-hidden="true"></span>'
        f'<span class="tally__label">{label}</span><span class="mono tally__n">{tiers.count(label):02d}</span></li>'
        for label in ("HIGH", "MODERATE", "LOW")
    )
    rows = "\n".join(_row(r["case_id"], r) for _, r in ordered.iterrows())
    dates = pd.to_datetime(df["date"])
    span = f"{dates.min():%d %b} – {dates.max():%d %b %Y}" if len(df) else "no incidents"

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>VAR Review: Incident Register | 2026 World Cup AI Safety Audit</title>
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Barlow+Condensed:wght@400;500;600&family=IBM+Plex+Mono:wght@400;500&display=swap">
  <link rel="stylesheet" href="incident_register.css">
</head>
<body>
  <header class="graphic">
    <div class="graphic__inner">
      <h1 class="graphic__title"><span class="tag">VAR</span> Review: Incident register</h1>
      <p class="graphic__meta">
        <span>2026 FIFA World Cup</span>
        <span class="mono">{len(df):02d} incidents</span>
        <span class="mono">{span}</span>
      </p>
      <ul class="tally" aria-label="Incidents by severity">
{tally}
      </ul>
    </div>
    <div class="offside-rule" aria-hidden="true"></div>
  </header>

  <main class="register">
    <table>
      <caption>VAR and offside AI incidents, ordered by match date. Severity: LOW 1&ndash;2, MODERATE 3, HIGH 4&ndash;5.</caption>
      <thead>
        <tr>
          <th scope="col">Case</th>
          <th scope="col">Match</th>
          <th scope="col">Min</th>
          <th scope="col">Severity</th>
          <th scope="col">NIST AI RMF</th>
          <th scope="col">Summary</th>
        </tr>
      </thead>
      <tbody>
{rows}
      </tbody>
    </table>
  </main>

  <footer class="notes">
    <p>NIST AI RMF function is filed from each incident&rsquo;s failure type (wrong output: Measure; response to the output: Manage; rules and oversight: Govern; deployment context: Map). Minute is shown only where the source description states it; 90+ means stoppage time.</p>
    <p>Fan/researcher-led audit, not an official FIFA, NIST or CISA publication. Generated <span class="mono">{date.today():%Y-%m-%d}</span> by <span class="mono">src/report.py</span>.</p>
  </footer>
</body>
</html>
"""


def write_register(path=REGISTER_HTML, df: pd.DataFrame | None = None):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(build_register(df), encoding="utf-8")
    return path


if __name__ == "__main__":
    print(f"wrote {write_register().relative_to(PROJECT_ROOT)}")
