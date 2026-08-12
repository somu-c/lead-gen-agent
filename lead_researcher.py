"""
lead_researcher.py
-------------------
STAGE 2 of the agent: "Researches leads"

Given a qualified Lead, this module builds a short "research brief" -
a few bullet points about the person/company that the Outreach Writer
can use to personalize the message instead of sending something generic.

Two research strategies are implemented:

1. live_research()   -> tries to fetch the lead's company website and
                         pull the <title> + meta description as a real
                         signal. Requires internet + `requests`/`bs4`.
2. offline_research() -> falls back to the "notes" column already in
                         our CSV (pretend this is what a human SDR
                         jotted down after checking LinkedIn).

live_research() automatically falls back to offline_research() if the
site can't be reached, so the pipeline never breaks during a live demo
even with flaky wifi.
"""

from dataclasses import dataclass
from typing import Optional

from lead_finder import Lead

try:
    import requests
    from bs4 import BeautifulSoup
    HAS_WEB_LIBS = True
except ImportError:
    HAS_WEB_LIBS = False


@dataclass
class ResearchBrief:
    lead: Lead
    summary: str
    source: str  # "live" or "offline"


def live_research(lead: Lead, timeout: int = 5) -> Optional[str]:
    """Attempt to pull a real one-line summary from the lead's company site."""
    if not HAS_WEB_LIBS:
        return None
    try:
        resp = requests.get(lead.website, timeout=timeout)
        resp.raise_for_status()
        soup = BeautifulSoup(resp.text, "html.parser")

        title = soup.title.string.strip() if soup.title and soup.title.string else ""
        meta = soup.find("meta", attrs={"name": "description"})
        description = meta["content"].strip() if meta and meta.get("content") else ""

        parts = [p for p in [title, description] if p]
        return " - ".join(parts) if parts else None
    except Exception:
        # Site unreachable, blocked, or example.com placeholder - fall back.
        return None


def offline_research(lead: Lead) -> str:
    """Use whatever context we already have (CSV notes) as the research brief."""
    return lead.notes


def research_lead(lead: Lead) -> ResearchBrief:
    live_summary = live_research(lead)
    if live_summary:
        return ResearchBrief(lead=lead, summary=live_summary, source="live")
    return ResearchBrief(lead=lead, summary=offline_research(lead), source="offline")


if __name__ == "__main__":
    from lead_finder import find_qualified_leads

    for lead in find_qualified_leads(save=False):
        brief = research_lead(lead)
        print(f"[{brief.source}] {lead.name} @ {lead.company}: {brief.summary}")
