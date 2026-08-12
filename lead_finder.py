"""
lead_finder.py
--------------
STAGE 1 of the agent: "Finds potential customers"

In a real product this module would pull leads from sources like
LinkedIn Sales Navigator, Apollo.io, Crunchbase, or a company's own
website form-fill data (all via their official APIs - never scrape
sites that forbid it in their ToS). For a college project, we simulate
that upstream source with a CSV file (data/leads_raw.csv) so the
pipeline is fully runnable offline.

The important engineering concept to explain in your viva is the
FILTER step: turning a big pile of "contacts" into a short list of
leads that actually match your Ideal Customer Profile (ICP).
"""

import csv
from dataclasses import dataclass, asdict
from typing import List

from config import RAW_LEADS_CSV, QUALIFIED_LEADS_CSV, ICP_FILTERS


@dataclass
class Lead:
    name: str
    title: str
    company: str
    industry: str
    company_size: int
    email: str
    website: str
    notes: str


def load_raw_leads(path: str = RAW_LEADS_CSV) -> List[Lead]:
    leads = []
    with open(path, newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            leads.append(
                Lead(
                    name=row["name"],
                    title=row["title"],
                    company=row["company"],
                    industry=row["industry"],
                    company_size=int(row["company_size"]),
                    email=row["email"],
                    website=row["website"],
                    notes=row["notes"],
                )
            )
    return leads


def matches_icp(lead: Lead, filters: dict = ICP_FILTERS) -> bool:
    if not (filters["min_company_size"] <= lead.company_size <= filters["max_company_size"]):
        return False
    if lead.industry not in filters["target_industries"]:
        return False
    return True


def find_qualified_leads(save: bool = True) -> List[Lead]:
    """Main entry point for Stage 1: load -> filter -> (optionally) save."""
    raw_leads = load_raw_leads()
    qualified = [lead for lead in raw_leads if matches_icp(lead)]

    if save:
        with open(QUALIFIED_LEADS_CSV, "w", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=list(asdict(qualified[0]).keys()) if qualified else [])
            if qualified:
                writer.writeheader()
                for lead in qualified:
                    writer.writerow(asdict(lead))

    return qualified


if __name__ == "__main__":
    leads = find_qualified_leads()
    print(f"Found {len(leads)} qualified leads out of the raw list:")
    for lead in leads:
        print(f"  - {lead.name} ({lead.title} at {lead.company}, {lead.industry}, {lead.company_size} employees)")
