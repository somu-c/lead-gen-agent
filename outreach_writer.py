"""
outreach_writer.py
-------------------
STAGE 3 of the agent: "Writes personalized outreach"

Takes a ResearchBrief (lead + a few facts about them) and produces a
short personalized cold email. Two modes:

  - LLM mode (USE_LLM=True): calls the Anthropic API with a prompt that
    includes the lead's research brief + your product pitch, and asks
    Claude to write a short, non-spammy email.

  - Template mode (fallback): fills a hand-written template with the
    lead's details. No internet/API key needed - good for offline
    demos or if you don't want to spend API credits while testing.

This is the "AI" part of the project - in your report you can point to
this file as the LLM-integration component.
"""

from dataclasses import dataclass

from config import ANTHROPIC_API_KEY, MODEL_NAME, USE_LLM, PRODUCT_PITCH
from lead_researcher import ResearchBrief

if USE_LLM:
    import anthropic
    client = anthropic.Anthropic(api_key=ANTHROPIC_API_KEY)


@dataclass
class OutreachEmail:
    to_name: str
    to_email: str
    subject: str
    body: str
    mode: str  # "llm" or "template"


def _build_prompt(brief: ResearchBrief) -> str:
    lead = brief.lead
    value_props = "\n".join(f"- {vp}" for vp in PRODUCT_PITCH["value_props"])
    return f"""You are an SDR (sales development rep) writing a SHORT, warm,
non-pushy cold email. Rules:
- Under 120 words.
- Reference the specific research fact naturally, don't just repeat it verbatim.
- One clear call to action (a 15-min call).
- No hype words like "revolutionary" or "game-changing".
- Sign off as "Alex from {PRODUCT_PITCH['product_name']}".

Lead: {lead.name}, {lead.title} at {lead.company} ({lead.industry}, {lead.company_size} employees)
Research fact about them: {brief.summary}

What we sell: {PRODUCT_PITCH['product_name']} - {PRODUCT_PITCH['one_liner']}
Value props:
{value_props}

Write ONLY the email body text (no subject line, no preamble)."""


def write_with_llm(brief: ResearchBrief) -> OutreachEmail:
    prompt = _build_prompt(brief)
    response = client.messages.create(
        model=MODEL_NAME,
        max_tokens=300,
        messages=[{"role": "user", "content": prompt}],
    )
    body = response.content[0].text.strip()
    subject = f"Quick idea for {brief.lead.company}"
    return OutreachEmail(
        to_name=brief.lead.name,
        to_email=brief.lead.email,
        subject=subject,
        body=body,
        mode="llm",
    )


def write_with_template(brief: ResearchBrief) -> OutreachEmail:
    lead = brief.lead
    body = f"""Hi {lead.name.split()[0]},

Came across {lead.company} - {brief.summary}

I'm Alex from {PRODUCT_PITCH['product_name']}, {PRODUCT_PITCH['one_liner']}. \
Teams like yours usually care most about: {PRODUCT_PITCH['value_props'][0]}.

Worth a quick 15-min call this week to see if it's a fit for {lead.company}?

Best,
Alex"""
    subject = f"Quick idea for {lead.company}"
    return OutreachEmail(to_name=lead.name, to_email=lead.email, subject=subject, body=body, mode="template")


def write_outreach(brief: ResearchBrief) -> OutreachEmail:
    if USE_LLM:
        try:
            return write_with_llm(brief)
        except Exception as e:
            print(f"  [warn] LLM call failed ({e}), falling back to template.")
    return write_with_template(brief)


if __name__ == "__main__":
    from lead_finder import find_qualified_leads
    from lead_researcher import research_lead

    for lead in find_qualified_leads(save=False)[:2]:
        brief = research_lead(lead)
        email = write_outreach(brief)
        print(f"\n--- To: {email.to_name} <{email.to_email}> [{email.mode}] ---")
        print(f"Subject: {email.subject}\n")
        print(email.body)
