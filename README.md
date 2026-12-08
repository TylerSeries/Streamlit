# Clinical trial operations explorer

A small Streamlit dashboard that compares operational patterns in clinical trials across four therapeutic areas: oncology, cardiology, metabolic disease and the central nervous system. I built it as a short project to practise querying relational data with SQL (Structured Query Language) and presenting it in an interactive app.

**Live app:** [app-medpace.streamlit.app](https://app-medpace.streamlit.app)

## What it shows

- Trial counts by status and therapeutic area
- Early stopping rate by area
- Average duration of completed trials by phase
- The most common recorded reasons for stopping a trial
- Filters for therapeutic area, sponsor class and start year

All numbers come from parameterised SQL queries run on the data in an in-memory SQLite database.

## Data

- **Source:** ClinicalTrials.gov API v2 (Application Programming Interface), pulled on 8 December 2026.
- **Search terms:** breast cancer (oncology), heart failure (cardiology), type 2 diabetes (metabolic) and Parkinson disease (central nervous system). Each was passed to the API's `query.cond` parameter with `pageSize=500`.
- **Sample:** Up to 500 studies per area, 2,000 in total, taken in the order the API returns them (by relevance). This is a demonstration sample and is not representative of all trials, so don't read the results as population-level findings.
- `trials.csv` is the saved data, so the app doesn't depend on a live API call.

## Definitions

- **Stopped early:** a trial with status TERMINATED or WITHDRAWN.
- **Early stopping rate:** stopped-early trials as a percentage of closed trials, meaning those with status COMPLETED, TERMINATED or WITHDRAWN. Trials that are still open are excluded because their outcome isn't known yet.
- **Duration:** months from start date to completion date, calculated only for COMPLETED trials. Completion dates for ongoing trials are estimates, so they aren't used. Negative durations are treated as missing.
- Phase groups with fewer than five completed trials are hidden.

## Limitations

- The sample is not random, so differences between areas may reflect how the search returned results and not real differences between trials.
- Registry records are entered by sponsors and are often incomplete or inconsistent. Stop reasons are free text and vary in wording.
- The dashboard describes patterns and doesn't explain why trials stop. It shows no causal relationships.
- Some start dates are recorded only to the month.

## Run it locally

```bash
pip install -r requirements.txt
streamlit run app.py
```

## Files

| File | Purpose |
|---|---|
| `app.py` | The Streamlit app and SQL queries |
| `trials.csv` | Data pulled from ClinicalTrials.gov |
| `requirements.txt` | Python packages for deployment |

## Possible next steps

- Draw a larger or randomised sample, or use the AACT (Aggregate Analysis of ClinicalTrials.gov) database for full coverage.
- Add a model that predicts early termination from design features, with a careful look at how well it generalises.
- Add enrolment against planned enrolment.

Built by Tyler Wilson.
