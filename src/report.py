"""Generates docs/incident_register.html: a broadcast-style VAR incident register.

Reads var_errors.csv as-is (no analysis is changed) and renders one row per
incident with a case ID, match, a referee-card severity chip and a one-line
summary, plus an expandable detail with the incident's NIST AI RMF notes
(MAP / MEASURE / MANAGE / GOVERN), its sources and, for disputed calls, the
verification note. Styling lives in docs/incident_register.css.

    python -m src.report
"""

import html
from urllib.parse import urlparse
from datetime import date

import pandas as pd

from src.classification import load_var_errors
from src.config import PROJECT_ROOT
from src.visualization import severity_tier

DOCS_DIR = PROJECT_ROOT / "docs"
REGISTER_HTML = DOCS_DIR / "incident_register.html"

NIST_FUNCTIONS = [
    ("MAP", "nist_map"),
    ("MEASURE", "nist_measure"),
    ("MANAGE", "nist_manage"),
    ("GOVERN", "nist_govern"),
]

SUMMARY_MAX_CHARS = 120


def case_id(row_index: int, year: int = 2026) -> str:
    """Stable case ID from the CSV row order, e.g. VAR-2026-014."""
    return f"VAR-{year}-{row_index + 1:03d}"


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


def _note(value) -> str:
    return "" if pd.isna(value) else str(value).strip()


def _sources(value) -> str:
    urls = _note(value).split()
    if not urls:
        return '<p class="sources"><span class="nist__empty">No source recorded</span></p>'
    links = "".join(
        f'<li><a href="{html.escape(u)}" rel="noopener">{html.escape(urlparse(u).netloc.removeprefix("www."))}</a></li>'
        for u in urls
    )
    return f'<div class="sources"><span class="sources__label">Sources</span><ul>{links}</ul></div>'


def _is_disputed(r: pd.Series) -> bool:
    return _note(r.get("disputed", "")).lower() == "yes"


def _incident(case: str, r: pd.Series) -> str:
    """One incident: the register row plus an expandable NIST AI RMF detail."""
    e = lambda v: html.escape(str(v))  # noqa: E731
    notes = "\n".join(
        f"""              <div class="nist__item">
                <dt class="nist__fn">{label}</dt>
                <dd>{e(_note(r[col])) or '<span class="nist__empty">No note recorded</span>'}</dd>
              </div>"""
        for label, col in NIST_FUNCTIONS
    )
    disputed = _is_disputed(r)
    disputed_tag = ' <span class="disputed">Disputed</span>' if disputed else ""
    dispute_note = (
        f'\n              <p class="dispute-note"><span class="sources__label">Disputed</span> {e(_note(r.get("verification_note", "")))}</p>'
        if disputed else ""
    )
    return f"""      <tbody class="incident">
        <tr class="incident__row">
          <td class="col-case" data-label="Case"><span class="mono">{e(case)}</span></td>
          <td class="col-match" data-label="Match">
            <span class="match">{e(r["teams"])}</span>
            <span class="mono date">{e(r["date"])}</span>
          </td>
          <td class="col-sev" data-label="Severity">{_chip(r["severity_score"])}</td>
          <td class="col-summary" data-label="Summary">{e(one_line_summary(r["incident_description"]))}{disputed_tag}</td>
        </tr>
        <tr class="incident__detail">
          <td colspan="4">
            <details class="nist">
              <summary>NIST AI RMF notes and sources<span class="visually-hidden"> for {e(case)}</span></summary>
              <dl class="nist__list">
{notes}
              </dl>{dispute_note}
              {_sources(r.get("source_url", ""))}
            </details>
          </td>
        </tr>
      </tbody>"""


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
    incidents = "\n".join(_incident(r["case_id"], r) for _, r in ordered.iterrows())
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
      <caption>VAR and offside AI incidents, ordered by match date. Open a row for its Map, Measure, Manage and Govern notes and its FIFA/ESPN sources. Disputed: sources judged the call correct. Severity: LOW 1&ndash;2, MODERATE 3, HIGH 4&ndash;5.</caption>
      <thead>
        <tr>
          <th scope="col">Case</th>
          <th scope="col">Match</th>
          <th scope="col">Severity</th>
          <th scope="col">Summary</th>
        </tr>
      </thead>
{incidents}
    </table>
  </main>

  <footer class="notes">
    <p>Every incident is checked against FIFA or ESPN reporting; the sources are listed under each row.</p>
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
