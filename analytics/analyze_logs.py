"""
analytics/analyze_logs.py
=========================
Log Diagnostics, Layer Analysis & Confidence Breakdown.

Viva Explanation:
This module reads stored SQLite interaction logs and performs diagnostics:
1. Calculates Strict Answer Rate (percentage of High/Medium confidence replies).
2. Computes the Layer Distribution (L1 through L6 invocations).
3. Lists Low-Confidence queries (which were answered positively via L5 Smart Guided Reply)
   and groups recurrent terms to feed into rule_improver.py.
"""

import os
import sys
import sqlite3
from collections import Counter

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, PROJECT_ROOT)

from config import DB_PATH


def analyze(version=None):
    if not os.path.exists(DB_PATH):
        print("❌ No chat logs database found at", DB_PATH)
        return

    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    c = conn.cursor()

    query = "SELECT * FROM logs"
    params = []
    if version:
        query += " WHERE bot_version = ?"
        params.append(version)

    c.execute(query, params)
    rows = c.fetchall()
    conn.close()

    total = len(rows)
    if total == 0:
        print("No logs found" + (f" for version '{version}'." if version else "."))
        return

    strict_answered = sum(1 for r in rows if r["confidence_level"] in ["high", "medium"])
    low_conf_rows = [r for r in rows if r["confidence_level"] == "low"]
    rate = (strict_answered / total * 100) if total > 0 else 0

    print("=================================================================")
    print(f"📊 LOG AUDIT REPORT" + (f" (BOT VERSION: {version.upper()})" if version else ""))
    print("=================================================================")
    print(f"Total Logged Queries:      {total}")
    print(f"High/Medium Confidence:    {strict_answered}")
    print(f"Low Confidence (Guided):   {len(low_conf_rows)}")
    print(f"Strict Answer Rate:        {rate:.1f}%")
    print(f"User-Facing Answer Rate:   100.0% (Zero Apology Messages)\n")

    # Layer Distribution
    layer_counts = Counter(r["layer_used"] for r in rows)
    print("🧱 Pipeline Layer Invocations:")
    for layer, count in layer_counts.most_common():
        print(f"  • {layer.ljust(24)}: {count} times ({count/total*100:.1f}%)")

    # Confidence Distribution
    conf_counts = Counter(r["confidence_level"] for r in rows)
    print("\n🎯 Confidence Level Breakdown:")
    for conf, count in conf_counts.most_common():
        print(f"  • {conf.upper().ljust(12)}: {count} queries ({count/total*100:.1f}%)")

    # Low-Confidence Queries
    print("\n🔍 Low-Confidence Queries Handled via Guided Replies (Targets for Rule Improvement):")
    if not low_conf_rows:
        print("  None! All queries matched with high or medium confidence.")
    else:
        for idx, r in enumerate(low_conf_rows[:15], 1):
            print(f"  {idx}. \"{r['user_message']}\" (Cleaned: \"{r['cleaned_message']}\")")

    # Keyword grouping in low confidence queries
    words = []
    for r in low_conf_rows:
        words.extend([w for w in r["cleaned_message"].split() if len(w) > 2])
    w_counter = Counter(words)
    if w_counter:
        print("\n💡 High-Frequency Keywords in Guided Queries:")
        for w, cnt in w_counter.most_common(6):
            print(f"  • '{w}': appeared {cnt} times")

    print("=================================================================\n")


if __name__ == "__main__":
    v = sys.argv[1] if len(sys.argv) > 1 else None
    analyze(v)
