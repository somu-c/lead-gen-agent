# Lead Generation Agent

A 4-stage agent pipeline that finds leads, researches them, writes
personalized outreach emails, and manages follow-ups. Built as a final
year engineering project — runs fully offline in template mode, or
with real AI personalization if you add an Anthropic API key.

## How it works

```
data/leads_raw.csv
        │
        ▼
┌───────────────────┐
│  lead_finder.py    │  Stage 1: filter raw contacts against your
│  (Find)            │  Ideal Customer Profile (industry, company size)
└─────────┬──────────┘
          ▼
┌───────────────────┐
│ lead_researcher.py │  Stage 2: build a short research brief per lead
│  (Research)        │  (tries live website scrape, falls back to notes)
└─────────┬──────────┘
          ▼
┌───────────────────┐
│ outreach_writer.py │  Stage 3: write a personalized email
│  (Outreach)        │  (Claude API if key set, else template engine)
└─────────┬──────────┘
          ▼
┌───────────────────┐
│follow_up_manager.py│  Stage 4: log to SQLite pipeline DB,
│  (Follow-up)        │  decide who's due for a follow-up nudge
└───────────────────┘
          │
          ▼
  data/outreach_drafts/*.txt   +   data/pipeline.db
```

`main.py` is the orchestrator that runs all four stages in sequence.

## Project structure

```
lead_gen_agent/
├── config.py              # ICP filters, product pitch, API key, paths
├── lead_finder.py         # Stage 1
├── lead_researcher.py     # Stage 2
├── outreach_writer.py     # Stage 3
├── follow_up_manager.py   # Stage 4 (SQLite)
├── main.py                # Orchestrator - RUN THIS
├── requirements.txt
├── data/
│   ├── leads_raw.csv          # mock "CRM export" input
│   ├── qualified_leads.csv    # generated: leads that passed the ICP filter
│   ├── outreach_drafts/       # generated: one .txt email per lead
│   └── pipeline.db            # generated: SQLite state
└── README.md
```

## Where to run this

Anywhere with Python 3.9+: your laptop, a college lab PC, a VS Code
Codespace, or Replit. No cloud account is required for the base demo.

## Setup steps

1. **Install Python 3.9+** if you don't have it (check with `python3 --version`).

2. **Unzip the project** and open a terminal in the `lead_gen_agent/` folder.

3. **Create a virtual environment (recommended)**
   ```bash
   python3 -m venv venv
   source venv/bin/activate        # on Windows: venv\Scripts\activate
   ```

4. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

5. **(Optional) Enable real AI-written emails**
   Get a free-tier API key from https://console.anthropic.com and set it
   as an environment variable:
   ```bash
   export ANTHROPIC_API_KEY="sk-ant-..."       # on Windows: set ANTHROPIC_API_KEY=sk-ant-...
   ```
   If you skip this step, the agent automatically uses the built-in
   template writer instead — the whole pipeline still runs, it's just
   not LLM-personalized. This is intentional so you can demo it
   without a key or in front of a projector with no wifi.

6. **Run it**
   ```bash
   python3 main.py
   ```

7. **Check the output**
   - Console log shows all 4 stages running per lead.
   - `data/qualified_leads.csv` — leads that passed the ICP filter.
   - `data/outreach_drafts/*.txt` — one personalized email per lead.
   - `data/pipeline.db` — open with any SQLite viewer (e.g. "DB Browser
     for SQLite") to show your examiner the pipeline/follow-up state.

8. **Run again to see follow-up logic trigger**
   The follow-up schedule is `[3, 7, 14]` days (edit in `config.py`).
   To demo it without waiting days, either:
   - temporarily set `FOLLOW_UP_SCHEDULE_DAYS = [0]` in `config.py`, or
   - manually edit `last_contacted_at` in `pipeline.db` to a past date,
   then run `python3 follow_up_manager.py` to see leads flagged as due.

## Customizing for your own report/demo

- Swap `data/leads_raw.csv` for a different mock dataset (any industry).
- Edit `PRODUCT_PITCH` in `config.py` to "sell" whatever product your
  project is framed around.
- Edit `ICP_FILTERS` in `config.py` to change qualification rules.
- To go from "mock" to "real" lead sourcing, swap `lead_finder.py`'s
  CSV read for a call to a real API (e.g. Apollo.io, Crunchbase, or
  LinkedIn's official API) — the rest of the pipeline doesn't change.

## Responsible-use note (good to mention in your report)

This project only sends real emails if you wire up an SMTP/email API
yourself (not included) — as shipped it only writes `.txt` drafts to
disk. If you extend it to actually send email, make sure you comply
with anti-spam laws (e.g. CAN-SPAM, India's IT Act) and only contact
people who've consented to be reached, or use it on your own test
inboxes for the demo.
