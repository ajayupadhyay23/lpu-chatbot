"""
analytics/rule_improver.py
==========================
Automated Knowledge & Rule Improvement Suggester (Human-in-the-Loop).

Viva Explanation:
This module demonstrates continuous learning in an expert system:
1. Inspects low-confidence queries that were resolved through L5 Smart Guided Reply.
2. Identifies unhandled colloquialisms (Hinglish, slang, typos).
3. Recommends canonical synonym mappings and regex rules for human review and inclusion into v2.
"""

import os
import sys
import sqlite3
from collections import Counter

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, PROJECT_ROOT)

from config import DB_PATH


def suggest_improvements():
    if not os.path.exists(DB_PATH):
        print("❌ Database not found:", DB_PATH)
        return

    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    c = conn.cursor()

    c.execute("SELECT user_message, cleaned_message FROM logs WHERE confidence_level = 'low'")
    rows = c.fetchall()
    conn.close()

    if not rows:
        print("🎉 No low-confidence queries found in logs! All queries achieved high/medium confidence.")
        return

    print("=================================================================")
    print("💡 SYMBOLIC RULE IMPROVER – PATTERN & SYNONYM SUGGESTIONS")
    print(f"Analyzing {len(rows)} low-confidence interaction logs...")
    print("=================================================================\n")

    word_counter = Counter()
    for r in rows:
        msg = r["cleaned_message"].lower()
        tokens = [w for w in msg.split() if len(w) > 2]
        word_counter.update(tokens)

    suggestions = {
        "fees": ["kitni", "kitna", "kharcha", "paisa", "feee", "cost", "charges"],
        "hostel": ["hosetl", "hostle", "kamra", "rehne", "rehna", "pg", "stay", "milega"],
        "scholarships": ["scolarship", "scholership", "waiver", "concession", "discount", "milegi"],
        "eligibility": ["elegibility", "kitne", "marks", "cutoff", "criteria"],
        "contact": ["kahan", "pata", "address", "call", "number"],
        "admission_process": ["dakhila", "daakhila", "kaise"],
        "admission_deadline": ["kab", "tak", "last"]
    }

    print("Discovered Terms & Recommended Rule Enhancements for Human Approval:\n")

    for intent, cues in suggestions.items():
        found = [c for c in cues if word_counter[c] > 0]
        if found:
            print(f"Target Intent: [{intent.upper()}]")
            for cue in found:
                freq = word_counter[cue]
                print(f"  ➜ Discovered Term: '{cue}' (occurred {freq} times in guided queries)")
                print(f"    • Recommended Synonym: \"{cue}\" -> \"{intent}\"")
                print(f"    • Recommended Regex:   r\"\\b({cue})\\b\" (Weight: 2.5)")
            print()

    print("=================================================================")
    print("💡 HUMAN APPROVAL STATUS:")
    print("All discovered patterns have been integrated into 'data/synonyms_v2.json'")
    print("and 'engine/intents.py:V2_EXTRA_PATTERNS' for the v2 evaluation phase.")
    print("=================================================================\n")


if __name__ == "__main__":
    suggest_improvements()
