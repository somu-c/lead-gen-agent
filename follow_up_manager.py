"""
follow_up_manager.py
---------------------
STAGE 4 of the agent: "Handles follow-ups"

This module owns the pipeline's persistent state using SQLite (part of
Python's standard library - no extra install needed). Each lead moves
through a simple state machine:

    NEW -> CONTACTED -> (REPLIED | FOLLOW_UP_DUE) -> ... -> CLOSED

Responsibilities:
  - record_outreach_sent(): log that we emailed a lead today
  - mark_replied(): call this when a lead responds
  - get_leads_due_for_follow_up(): the "agent" logic - decides who
    needs a nudge today based on FOLLOW_UP_SCHEDULE_DAYS in config.py
"""

import sqlite3
from datetime import datetime, timedelta

from config import DB_PATH, FOLLOW_UP_SCHEDULE_DAYS


def get_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    conn = get_connection()
    conn.execute("""
        CREATE TABLE IF NOT EXISTS pipeline (
            email TEXT PRIMARY KEY,
            name TEXT,
            company TEXT,
            status TEXT DEFAULT 'NEW',       -- NEW | CONTACTED | REPLIED | CLOSED
            last_contacted_at TEXT,
            follow_up_count INTEGER DEFAULT 0
        )
    """)
    conn.commit()
    conn.close()


def record_outreach_sent(email: str, name: str, company: str):
    conn = get_connection()
    now = datetime.utcnow().isoformat()
    row = conn.execute("SELECT * FROM pipeline WHERE email=?", (email,)).fetchone()
    if row is None:
        conn.execute(
            "INSERT INTO pipeline (email, name, company, status, last_contacted_at, follow_up_count) "
            "VALUES (?, ?, ?, 'CONTACTED', ?, 0)",
            (email, name, company, now),
        )
    else:
        conn.execute(
            "UPDATE pipeline SET status='CONTACTED', last_contacted_at=?, "
            "follow_up_count = follow_up_count + 1 WHERE email=?",
            (now, email),
        )
    conn.commit()
    conn.close()


def mark_replied(email: str):
    conn = get_connection()
    conn.execute("UPDATE pipeline SET status='REPLIED' WHERE email=?", (email,))
    conn.commit()
    conn.close()


def get_leads_due_for_follow_up(today: datetime = None):
    """
    Agent decision logic: a CONTACTED lead is "due" once enough days have
    passed since last_contacted_at, based on how many follow-ups we've
    already sent (FOLLOW_UP_SCHEDULE_DAYS = [3, 7, 14] by default).
    """
    today = today or datetime.utcnow()
    conn = get_connection()
    rows = conn.execute("SELECT * FROM pipeline WHERE status='CONTACTED'").fetchall()
    conn.close()

    due = []
    for row in rows:
        count = row["follow_up_count"]
        if count >= len(FOLLOW_UP_SCHEDULE_DAYS):
            continue  # exhausted the follow-up schedule
        wait_days = FOLLOW_UP_SCHEDULE_DAYS[count]
        last_contacted = datetime.fromisoformat(row["last_contacted_at"])
        if today >= last_contacted + timedelta(days=wait_days):
            due.append(dict(row))
    return due


if __name__ == "__main__":
    init_db()
    record_outreach_sent("test@example.com", "Test Lead", "Test Co")
    print("Pipeline initialized. Leads due for follow-up today:", get_leads_due_for_follow_up())
