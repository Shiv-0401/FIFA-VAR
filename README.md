# FIFA-VAR: AI Safety Audit of 2026 World Cup VAR/Offside Decisions

An independent audit of VAR (Video Assistant Referee) and semi-automated
offside technology (SAOT) failures at the 2026 FIFA World Cup, framed as an
AI safety incident log rather than a football commentary exercise. Each
incident is classified against the **NIST AI Risk Management Framework
(AI RMF)** and a CISA-style infrastructure risk rating, so the dataset reads
like a real-world AI failure register.

## Why NIST AI RMF

FIFA does not publish a VAR incident log, model documentation, or an error
taxonomy. The NIST AI RMF (Map / Measure / Manage / Govern) gives a
vendor-neutral way to describe *what kind* of failure occurred and *why the
oversight process did or didn't catch it*, without needing FIFA's internal
data:

- **Map** — the context the AI system operated in (stakes of the match,
  ambiguity of the incident, what the system was supposed to detect).
- **Measure** — what evidence existed (or didn't) to assess whether the
  system's output was correct — confidence scores, camera coverage, replay
  angles.
- **Manage** — the response once a possible error surfaced: was it caught,
  overridden, or did it stand uncorrected?
- **Govern** — the oversight structure around the decision: who had
  authority to intervene, and whether that process is auditable at all.

The `cisa_infrastructure_risk` column borrows CISA's framing of AI as
embedded in high-consequence, real-time decision infrastructure — useful
here because VAR/SAOT decisions are made live, under time pressure, and
materially change outcomes, much like other safety-critical automated
systems.

This is a fan/researcher-led audit, not an official FIFA, NIST, or CISA
publication.

## Project structure

```
FIFA-VAR/
├── data/
│   ├── raw/          # raw JSON pulled from football-data.org (gitignored content varies by run)
│   └── cleaned/       # cleaned matches CSV + the manually curated var_errors.csv
├── notebooks/
│   └── analysis.ipynb # loads var_errors.csv, stats, plots, bias screening
├── reports/            # exported charts / write-ups
├── src/
│   ├── config.py           # shared paths, constants, the var_errors.csv schema
│   ├── data_collection.py  # pulls match data from football-data.org; manual VAR entry placeholder
│   ├── data_cleaning.py    # normalizes raw match JSON into a tidy matches CSV
│   ├── classification.py   # NIST/CISA-mapped schema, validation, append_var_incident()
│   ├── analysis.py         # summary stats, severity aggregation, bias-pattern screening
│   └── visualization.py    # all plotting functions used by the notebook
├── requirements.txt
└── .env.example
```

## Data sources

1. **Match data** — [football-data.org](https://www.football-data.org/) API
   (competition code `WC`). Used for fixtures, scores, venues, and dates.
   Requires a free API key.
2. **VAR/offside incidents** — **manually entered**. FIFA does not publish a
   structured VAR log, so each incident in `var_errors.csv` has to be
   transcribed by hand from match footage, broadcast graphics, or post-match
   officiating reports, then added via `src.classification.append_var_incident()`.

## `var_errors.csv` schema

| Column | Meaning |
|---|---|
| `match_id` | Ties the incident to a match (matches `matches_cleaned.csv` if generated) |
| `date` | Match date |
| `teams` | e.g. `"Brazil vs Argentina"` |
| `incident_description` | Plain-language account of what happened |
| `ai_system` | Which system was involved (SAOT, goal-line technology, ball-tracking, etc.) |
| `failure_type` | See `FAILURE_TYPES` in `src/classification.py` (false positive/negative, sensor error, human override error, delayed decision, communication failure, rule misapplication, other) |
| `nist_map` / `nist_measure` / `nist_manage` / `nist_govern` | Free-text notes per NIST AI RMF function (see above) |
| `cisa_infrastructure_risk` | Qualitative risk rating (e.g. low/medium/high/critical) |
| `severity_score` | 1-5, see `SEVERITY_SCALE` in `src/classification.py` |
| `outcome_affected` | Whether the match result/decision changed because of the incident |
| `countermeasure_technical` | A technical fix that would have prevented/caught it |
| `countermeasure_policy` | A policy/process fix (oversight, transparency, appeals) |

## Setup

```bash
cd FIFA-VAR
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

cp .env.example .env   # then add your football-data.org API key
export $(grep -v '^#' .env | xargs)   # or use python-dotenv / direnv
```

## Running it

```bash
# 1. Pull raw match data (fixtures, scores, venues)
python -m src.data_collection

# 2. Clean the most recent raw pull into data/cleaned/matches_cleaned.csv
python -m src.data_cleaning

# 3. Add VAR incidents manually, e.g. in a Python shell:
python -c "
from src.classification import append_var_incident
append_var_incident({
    'match_id': 123456, 'date': '2026-06-15', 'teams': 'Brazil vs Argentina',
    'incident_description': 'SAOT flagged a marginal offside with no clear frame',
    'ai_system': 'Semi-Automated Offside Technology', 'failure_type': 'sensor_tracking_error',
    'nist_map': '...', 'nist_measure': '...', 'nist_manage': '...', 'nist_govern': '...',
    'cisa_infrastructure_risk': 'medium', 'severity_score': 4, 'outcome_affected': 'Yes',
    'countermeasure_technical': '...', 'countermeasure_policy': '...'
})
"

# 4. Explore the results
jupyter notebook notebooks/analysis.ipynb
```

`notebooks/analysis.ipynb` loads `var_errors.csv`, prints summary statistics,
plots the failure-type distribution and severity by match/team, and screens
for teams or venues whose incident rate or severity deviates well beyond the
field average (a lead for further review, not proof of bias — the sample is
small and self-reported).

## Adding data as the tournament progresses

Re-run `src/data_collection.py` after each matchday to refresh match data,
and append new incidents to `var_errors.csv` with `append_var_incident()` as
they're identified. Every module is independent, so re-running the notebook
picks up new rows automatically — nothing else needs to change.
