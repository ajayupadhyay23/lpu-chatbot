"""
engine/faq_matcher.py
=====================
Layer 2 (L2): Weighted Keyword-Overlap Scorer for 150+ Knowledge Base FAQs.

Viva Explanation:
Instead of opaque dense vector embeddings or neural similarity models, L2 uses
a deterministic, symbolic Keyword-Overlap scoring function:
1. Tokenizes user query and calculates intersection with each FAQ entry's keywords and synonyms.
2. Direct keyword matches award +1.0 point; synonym matches award +0.8 point; exact multi-word
   phrase overlap awards bonus +1.5 points.
3. If max overlap score >= FAQ_THRESHOLD, the best-matching FAQ answer is returned with HIGH confidence.
4. No ML libraries are used; entirely pure Python symbolic matching.
"""

import json
import os
import re
from config import FAQ_PATH, FAQ_THRESHOLD_V1, FAQ_THRESHOLD_V2, BOT_VERSION

def load_faqs():
    if os.path.exists(FAQ_PATH):
        try:
            with open(FAQ_PATH, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception:
            return []
    return []

FAQS = load_faqs()


def match_faq(cleaned_text: str, version: str = None):
    """
    Score cleaned user query against all FAQ entries.
    Returns (best_faq_entry, best_score).
    """
    if not cleaned_text or not FAQS:
        return None, 0.0

    if version is None:
        version = BOT_VERSION

    threshold = FAQ_THRESHOLD_V2 if version == "v2" else FAQ_THRESHOLD_V1

    user_tokens = set(re.findall(r"\b\w+\b", cleaned_text.lower()))
    best_entry = None
    best_score = 0.0

    for entry in FAQS:
        score = 0.0
        kw_set = set(k.lower() for k in entry.get("keywords", []))
        syn_set = set(s.lower() for s in entry.get("synonyms", []))

        # Direct keyword overlaps
        kw_overlap = user_tokens.intersection(kw_set)
        score += len(kw_overlap) * 1.0

        # Synonym overlaps
        syn_overlap = user_tokens.intersection(syn_set)
        score += len(syn_overlap) * 0.8

        # Question title phrase overlap bonus
        q_clean = entry.get("question", "").lower()
        if cleaned_text in q_clean or q_clean in cleaned_text:
            score += 2.0

        for kw in kw_set:
            if " " in kw and kw in cleaned_text:
                score += 1.5

        if score > best_score:
            best_score = score
            best_entry = entry

    if best_score >= threshold and best_entry is not None:
        return best_entry, best_score

    return None, best_score


def get_top_faq_matches(cleaned_text: str, top_k: int = 2) -> list[dict]:
    """
    Returns top-K closest FAQ candidates even if below threshold,
    utilized by Layer 5 (Smart Guided Reply).
    """
    if not cleaned_text or not FAQS:
        return []

    user_tokens = set(re.findall(r"\b\w+\b", cleaned_text.lower()))
    scored_list = []

    for entry in FAQS:
        score = 0.0
        kw_set = set(k.lower() for k in entry.get("keywords", []))
        syn_set = set(s.lower() for s in entry.get("synonyms", []))

        kw_overlap = user_tokens.intersection(kw_set)
        score += len(kw_overlap) * 1.0

        syn_overlap = user_tokens.intersection(syn_set)
        score += len(syn_overlap) * 0.8

        q_clean = entry.get("question", "").lower()
        if any(tok in q_clean for tok in user_tokens if len(tok) > 3):
            score += 0.5

        if score > 0:
            scored_list.append((score, entry))

    scored_list.sort(key=lambda x: x[0], reverse=True)
    return [item[1] for item in scored_list[:top_k]]
