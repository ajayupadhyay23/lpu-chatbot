"""
engine/slots.py
===============
Entity and Slot-Filling Extraction Logic.

Viva Explanation:
Slot extraction identifies specific entity values within the user's sentence to parameterize
the intent. In this university domain, key slots are:
- 'programme': The academic degree (e.g., 'B.Tech CSE', 'BCA', 'MBA')
- 'category': Reservation / admission category (General, OBC, SC, ST)
- 'hostel_type': Gender residential accommodation ('boys' or 'girls')
- 'percentage': Academic test score or board marks (e.g., '85%', '92 percent')
"""

import re

# Canonical programme mappings
PROGRAMME_PATTERNS = [
    (r"\b(b\.?tech\s*cse|cse|computer\s+science|b\.?tech\s+computer\s+science)\b", "B.Tech CSE"),
    (r"\b(b\.?tech\s*ece|ece|electronics|b\.?tech\s+electronics)\b", "B.Tech ECE"),
    (r"\b(b\.?tech\s*mech(anical)?|mechanical|mech)\b", "B.Tech Mechanical"),
    (r"\b(b\.?tech\s*civil|civil(\s+engineering)?)\b", "B.Tech Civil"),
    (r"\b(bca|bachelor\s+of\s+computer\s+applications)\b", "BCA"),
    (r"\b(bba|bachelor\s+of\s+business\s+administration)\b", "BBA"),
    (r"\b(b\.?sc|bachelor\s+of\s+science)\b", "B.Sc"),
    (r"\b(mba|master\s+of\s+business\s+administration)\b", "MBA"),
    (r"\b(mca|master\s+of\s+computer\s+applications)\b", "MCA"),
    (r"\b(m\.?tech|master\s+of\s+technology)\b", "M.Tech")
]

CATEGORY_PATTERNS = [
    (r"\b(general|gen|unreserved|ur)\b", "General"),
    (r"\b(obc|other\s+backward\s+class)\b", "OBC"),
    (r"\b(sc|scheduled\s+caste)\b", "SC"),
    (r"\b(st|scheduled\s+tribe)\b", "ST"),
    (r"\b(pwd|divyang|handicapped)\b", "PWD")
]

HOSTEL_TYPE_PATTERNS = [
    (r"\b(boys?|male|mens?|ladke)\b", "boys"),
    (r"\b(girls?|female|womens?|ladkiyan)\b", "girls")
]


def extract_slots(text: str) -> dict:
    """
    Scans normalized input text using regex rules to extract and canonicalize entity slots.
    Returns a dictionary of found slots.
    """
    slots = {}
    if not text:
        return slots

    lower_text = text.lower()

    # 1. Programme Slot
    for regex_pat, canonical_prog in PROGRAMME_PATTERNS:
        if re.search(regex_pat, lower_text):
            slots["programme"] = canonical_prog
            break

    # 2. Category Slot
    for regex_pat, canonical_cat in CATEGORY_PATTERNS:
        if re.search(regex_pat, lower_text):
            slots["category"] = canonical_cat
            break

    # 3. Hostel Type Slot
    for regex_pat, h_type in HOSTEL_TYPE_PATTERNS:
        if re.search(regex_pat, lower_text):
            slots["hostel_type"] = h_type
            break

    # 4. Percentage / Score Slot
    # Matches: 85%, 92.5%, 75 percent, 80 marks
    pct_match = re.search(r"\b(\d{1,2}(?:\.\d{1,2})?)\s*(?:%|percent|marks)?\b", lower_text)
    if pct_match:
        val = float(pct_match.group(1))
        # Validate that the number looks like a reasonable percentage / mark (e.g. 40 to 100)
        if 40.0 <= val <= 100.0:
            slots["percentage"] = val

    return slots
