"""
engine/preprocess.py
====================
Text Normalization and Symbolic Preprocessing Pipeline.

Viva Explanation:
This module performs deterministic / rule-based cleaning before intent recognition:
1. Case normalization (converting all characters to lowercase).
2. Punctuation stripping (removes noise symbols while preserving intra-word dashes or dots).
3. Hinglish normalization (translates common conversational Hindi words into English equivalents).
4. Synonym expansion (replaces colloquial terms like 'CSE', 'kharcha', 'hosetl' with canonical forms).
5. Typo correction (uses Python's difflib SequenceMatcher to map misspelled words to known lexicon).
"""

import re
import json
import difflib
import string
import os
from config import BOT_VERSION, SYNONYMS_V1_PATH, SYNONYMS_V2_PATH

# Canonical vocabulary for difflib typo correction
CANONICAL_VOCAB = {
    "fees", "hostel", "scholarship", "eligibility", "documents", "programmes",
    "deadline", "admission", "process", "lpunest", "placements", "campus",
    "facilities", "contact", "phone", "email", "btech", "cse", "ece", "mechanical",
    "civil", "bca", "bba", "bsc", "mba", "mca", "mtech", "hello", "thanks", "bye"
}

# Hinglish phrase mapping (active in v2 or when Hinglish is enabled)
HINGLISH_MAP = {
    "kitni": "how much",
    "kitna": "how much",
    "paisa": "fees",
    "kharcha": "fees",
    "daakhila": "admission",
    "dakhila": "admission",
    "padhai": "study",
    "kahan": "where",
    "kaha": "where",
    "pata": "address",
    "kaise": "how",
    "karein": "do",
    "chahiye": "required",
    "milega": "available",
    "mil": "get",
    "batao": "tell",
    "bataiye": "please tell",
    "kamra": "room hostel",
    "kamre": "room hostel",
    "rehfe": "stay hostel",
    "rehna": "stay hostel"
}


def load_synonyms(version=None):
    """Load the appropriate synonym dictionary based on BOT_VERSION."""
    if version is None:
        version = BOT_VERSION

    target_path = SYNONYMS_V2_PATH if version == "v2" else SYNONYMS_V1_PATH
    if os.path.exists(target_path):
        try:
            with open(target_path, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception:
            return {}
    return {}


def correct_typo_word(word, vocab=CANONICAL_VOCAB, cutoff=0.78):
    """
    Find closest word using difflib if similarity is above cutoff.
    Ensures short words (< 3 chars) aren't accidentally distorted.
    """
    if len(word) < 4 or word in vocab:
        return word
    matches = difflib.get_close_matches(word, vocab, n=1, cutoff=cutoff)
    return matches[0] if matches else word


def preprocess(text: str, version: str = None) -> str:
    """
    Full text preprocessing pipeline:
    - Lowercase
    - Punctuation removal
    - Hinglish translation (v2 only)
    - Synonym canonicalization
    - Typo correction via difflib (v2 only)
    """
    if not text or not isinstance(text, str):
        return ""

    if version is None:
        version = BOT_VERSION

    # 1. Lowercase
    cleaned = text.lower().strip()

    # 2. In v2, normalize Hinglish terms before removing punctuation
    if version == "v2":
        for h_word, eng_trans in HINGLISH_MAP.items():
            cleaned = re.sub(r'\b' + re.escape(h_word) + r'\b', eng_trans, cleaned)

    # 3. Strip punctuation except periods and hyphens (to keep b.tech / 10+2)
    # Replace symbols with spaces
    cleaned = re.sub(r"[^\w\s\.\-\+]", " ", cleaned)
    cleaned = re.sub(r"\s+", " ", cleaned).strip()

    # 4. Load synonyms
    syn_map = load_synonyms(version)

    # 5. Tokenize
    tokens = cleaned.split()
    normalized_tokens = []

    for tok in tokens:
        # Check direct synonym lookup
        tok_clean = tok.strip(".-")
        if tok in syn_map:
            normalized_tokens.append(syn_map[tok])
        elif tok_clean in syn_map:
            normalized_tokens.append(syn_map[tok_clean])
        else:
            # In v2 apply typo correction
            if version == "v2":
                corrected = correct_typo_word(tok_clean)
                normalized_tokens.append(syn_map.get(corrected, corrected))
            else:
                normalized_tokens.append(tok)

    result = " ".join(normalized_tokens)

    # Multi-word synonym replacement
    for phrase, canonical in syn_map.items():
        if " " in phrase and phrase in result:
            result = result.replace(phrase, canonical)

    return result
