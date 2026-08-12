"""
main.py
-------
The orchestrator. This is the file you actually run.

Pipeline:
    1. lead_finder      -> find qualified leads (ICP filter)
    2. lead_researcher   -> research each lead
    3. outreach_writer   -> write a personalized email per lead
    4. follow_up_manager -> save the draft, log to the pipeline DB,
                             and separately report who's due for a
                             follow-up nudge today

Run with:  python main.py
"""

import os

from config import OUTREACH_DIR
from lead_finder import find_qualified_leads
from lead_researcher import research_lead
from outreach_writer import write_outreach
from follow_up_manager import init_db, record_outreach_sent, get_leads_due_for_follow_up


def run_pipeline():
    print("=" * 60)
    print("LEAD GENERATION AGENT - starting run")
    print("=" * 60)

    init_db()
    os.makedirs(OUTREACH_DIR, exist_ok=True)

    # ---- Stage 1: Find ----
    leads = find_qualified_leads()
    print(f"\n[Stage 1: Find]  {len(leads)} leads matched the ICP.\n")

    for lead in leads:
        print(f"--- Processing {lead.name} ({lead.company}) ---")

        # ---- Stage 2: Research ----
        brief = research_lead(lead)
        print(f"  [Stage 2: Research] source={brief.source} -> {brief.summary}")

        # ---- Stage 3: Write outreach ----
        email = write_outreach(brief)
        print(f"  [Stage 3: Outreach] mode={email.mode}, subject='{email.subject}'")

        # Save the draft to disk so you can show it in your demo/report
        draft_path = os.path.join(OUTREACH_DIR, f"{lead.company.replace(' ', '_')}.txt")
        with open(draft_path, "w", encoding="utf-8") as f:
            f.write(f"To: {email.to_name} <{email.to_email}>\n")
            f.write(f"Subject: {email.subject}\n\n")
            f.write(email.body)
        print(f"  [Saved draft] {draft_path}")

        # ---- Stage 4: Log to pipeline / follow-up tracker ----
        record_outreach_sent(email.to_email, email.to_name, lead.company)
        print("  [Stage 4: Follow-up manager] logged as CONTACTED\n")

    # Report anyone who is due for a follow-up nudge *today*
    due = get_leads_due_for_follow_up()
    print("=" * 60)
    if due:
        print(f"{len(due)} lead(s) are due for a follow-up today:")
        for row in due:
            print(f"  - {row['name']} at {row['company']} (follow-up #{row['follow_up_count'] + 1})")
    else:
        print("No leads are due for a follow-up today (all recently contacted).")
    print("=" * 60)


if __name__ == "__main__":
    run_pipeline()
