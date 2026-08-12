"""
config.py
---------
All the knobs for the Lead Generation Agent live here so you don't have
to hunt through every file to change something for your demo/viva.
"""

import os

# ---------------------------------------------------------------------
# 1. Ideal Customer Profile (ICP) - the Lead Finder filters raw leads
#    against these rules. Edit this to match whatever "product" your
#    project is pretending to sell (e.g. a CRM tool, an AI chatbot, etc.)
# ---------------------------------------------------------------------
ICP_FILTERS = {
    "min_company_size": 10,
    "max_company_size": 500,
    "target_industries": [
        "E-commerce", "FinTech", "HealthTech", "EdTech", "Education",
        "Logistics", "Gaming", "FMCG", "Real Estate",
    ],
}

# What you are "selling" - this gets injected into the outreach prompt
# so the personalization actually makes sense.
PRODUCT_PITCH = {
    "product_name": "FlowCRM",
    "one_liner": "an AI-powered CRM that automates lead follow-ups",
    "value_props": [
        "cuts manual follow-up work by 70%",
        "auto-drafts personalized emails using each lead's public info",
        "gives a single dashboard for the whole sales pipeline",
    ],
}

# ---------------------------------------------------------------------
# 2. File paths
# ---------------------------------------------------------------------
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
RAW_LEADS_CSV = os.path.join(BASE_DIR, "data", "leads_raw.csv")
QUALIFIED_LEADS_CSV = os.path.join(BASE_DIR, "data", "qualified_leads.csv")
DB_PATH = os.path.join(BASE_DIR, "data", "pipeline.db")
OUTREACH_DIR = os.path.join(BASE_DIR, "data", "outreach_drafts")

# ---------------------------------------------------------------------
# 3. LLM settings
#    The agent uses the Anthropic API to write personalized copy.
#    If no API key is set, it automatically falls back to a
#    template-based writer so the whole pipeline still runs end-to-end
#    (useful for a live demo without depending on internet/API quota).
# ---------------------------------------------------------------------
ANTHROPIC_API_KEY = os.environ.get("ANTHROPIC_API_KEY", "")
MODEL_NAME = "claude-sonnet-4-6"
USE_LLM = bool(ANTHROPIC_API_KEY)

# ---------------------------------------------------------------------
# 4. Follow-up cadence (in days) - how long to wait before nudging
#    a lead again if they haven't replied.
# ---------------------------------------------------------------------
FOLLOW_UP_SCHEDULE_DAYS = [3, 7, 14]  # 1st, 2nd, 3rd follow-up
