"""
engine/intents.py
=================
Symbolic Intent Recognition Engine with Weighted Pattern Matching.

Viva Explanation:
This module defines 21 distinct university intents (each with 5+ weighted regex patterns):
1. greeting
2. programmes_offered
3. eligibility
4. fees
5. hostel
6. scholarships
7. documents_required
8. admission_deadline
9. admission_process
10. entrance_exam (LPUNEST)
11. placements
12. campus_facilities
13. transport
14. refund_policy
15. international_students
16. lateral_entry
17. attendance_rules
18. contact
19. thanks
20. goodbye
21. reset
"""

import re
from config import MIN_SCORE, BOT_VERSION

# Base intent patterns: each intent has at least 5 regex patterns with empirical weights
BASE_PATTERNS = {
    "greeting": [
        (r"\b(hi|hello|hey|hola|greetings)\b", 2.0),
        (r"\bgood\s+(morning|afternoon|evening|day)\b", 2.0),
        (r"\bwhats\s*up\b", 1.5),
        (r"\bnamaste\b", 2.0),
        (r"\bstart\s+chat\b", 1.5),
        (r"^hi$", 2.5)
    ],
    "programmes_offered": [
        (r"\b(what|which)\s+(programmes|courses|degrees|branches)\b", 2.5),
        (r"\b(courses|programmes|branches)\s+(offered|available|list)\b", 2.5),
        (r"\bwhat\s+can\s+i\s+study\b", 2.0),
        (r"\ball\s+(courses|programmes)\b", 2.0),
        (r"\blist\s+of\s+degrees\b", 2.0),
        (r"\boptions\s+for\s+(ug|pg|bachelors|masters)\b", 2.0)
    ],
    "eligibility": [
        (r"\beligibility\s*(criteria|for|condition)?\b", 2.5),
        (r"\bminimum\s+(marks|percentage|cutoff|qualification)\b", 2.5),
        (r"\bam\s+i\s+eligible\b", 2.5),
        (r"\bhow\s+much\s+(percent|percentage|marks)\s+(required|needed)\b", 2.5),
        (r"\brequirements\s+for\s+admission\b", 2.0),
        (r"\bwho\s+can\s+apply\b", 2.0)
    ],
    "fees": [
        (r"\b(fees?|tuition|cost|charges?|price)\b", 2.5),
        (r"\bhow\s+much\s+does\s+it\s+cost\b", 2.5),
        (r"\bannual\s+fee\b", 2.5),
        (r"\bsemester\s+fee\b", 2.5),
        (r"\bfee\s+structure\b", 3.0),
        (r"\bcost\s+of\s+studying\b", 2.0)
    ],
    "hostel": [
        (r"\b(hostel|dormitory|dorm|stay|boarding|lodging)\b", 2.5),
        (r"\baccommodation\b", 2.5),
        (r"\bhostel\s+(fee|rooms?|charges?|facility)\b", 3.0),
        (r"\brooms?\s+(available|types?)\b", 2.0),
        (r"\bmess\s+(food|charges?|menu|facility)\b", 2.0),
        (r"\bcurfew\s+(time|rules?)\b", 2.0)
    ],
    "scholarships": [
        (r"\bscholarships?\b", 2.5),
        (r"\bfee\s+(waiver|concession|discount)\b", 2.5),
        (r"\bfinancial\s+aid\b", 2.5),
        (r"\bscholarship\s+(slabs?|criteria|eligibility)\b", 3.0),
        (r"\bhow\s+to\s+get\s+scholarship\b", 2.0),
        (r"\bsports\s+scholarship\b", 2.5)
    ],
    "documents_required": [
        (r"\b(documents?|documents_required|papers?|certificates?)\b", 2.5),
        (r"\bdocuments?\s*(required|needed|to\s+bring|list)?\b", 2.5),
        (r"\bpapers?\s+(required|needed)\b", 2.0),
        (r"\bcertificates?\s+required\b", 2.5),
        (r"\bwhich\s+docs\s+do\s+i\s+need\b", 2.5),
        (r"\bverification\s+documents\b", 2.0)
    ],
    "admission_deadline": [
        (r"\b(deadline|last\s+date|last\s+day|closing\s+date|admission_deadline)\b", 3.0),
        (r"\bwhen\s+does\s+admission\s+close\b", 2.5),
        (r"\blast\s+date\s+to\s+apply\b", 3.0),
        (r"\bimportant\s+dates\b", 2.0),
        (r"\badmission\s+schedule\b", 2.5),
        (r"\btill\s+when\s+can\s+i\s+register\b", 2.5)
    ],
    "admission_process": [
        (r"\b(admission_process|(?:admission|application)\s+(?:process|procedure|steps?))\b", 3.0),
        (r"\b(form\s+online|online\s+form|admission\s+form|apply\s+form|fill\s+form|registration\s+form|use\s+form)\b", 3.5),
        (r"\bhow\s+to\s+apply\b", 3.0),
        (r"\bsteps?\s+for\s+admission\b", 2.5),
        (r"\badmission\s+procedure\b", 3.0),
        (r"\bregistration\s+procedure\b", 2.5),
        (r"\bhow\s+to\s+take\s+admission\b", 2.5)
    ],
    "entrance_exam": [
        (r"\b(lpunest|entrance_exam)\b", 3.5),
        (r"\bentrance\s+(exam|test)\b", 3.0),
        (r"\bexam\s+syllabus\b", 2.0),
        (r"\bslot\s+booking\b", 2.0),
        (r"\bjee\s+main\s+accepted\b", 2.0),
        (r"\bcuet\s+(exam|score|accepted)\b", 2.0)
    ],
    "placements": [
        (r"\bplacements?\b", 3.0),
        (r"\bhighest\s+package\b", 2.5),
        (r"\baverage\s+package\b", 2.5),
        (r"\btop\s+recruiters\b", 2.5),
        (r"\bjob\s+(opportunities|stats|records?)\b", 2.0),
        (r"\bcompanies\s+visiting\b", 2.0)
    ],
    "campus_facilities": [
        (r"\b(campus|facilities|campus_facilities|infrastructure|unimall|library|gym|sports)\b", 2.5),
        (r"\bhospital\s+facility\b", 2.0),
        (r"\bswimming\s+pool\b", 2.0),
        (r"\blab\s+facilities\b", 2.0),
        (r"\bcampus\s+life\b", 2.0),
        (r"\bhow\s+big\s+is\s+campus\b", 2.0)
    ],
    "transport": [
        (r"\b(bus|transport|commuting|commute|shuttle)\b", 3.0),
        (r"\bbus\s+(facility|service|charges?|fee|routes?)\b", 3.0),
        (r"\bhow\s+to\s+reach\s+by\s+bus\b", 2.5),
        (r"\bday\s+scholar\s+transport\b", 2.5),
        (r"\btransportation\s+available\b", 2.5),
        (r"\bbus\s+pass\b", 2.5)
    ],
    "refund_policy": [
        (r"\b(refund|cancellation|money\s+back|fee\s+refund)\b", 3.0),
        (r"\bwithdraw\s+(admission|seat)\b", 3.0),
        (r"\bif\s+i\s+cancel\s+admission\b", 2.5),
        (r"\brefund\s+rules\b", 2.5),
        (r"\bugc\s+refund\s+policy\b", 2.5),
        (r"\bfee\s+return\b", 2.5)
    ],
    "international_students": [
        (r"\b(international|nri|foreign|overseas)\s*(students?|admission)?\b", 3.0),
        (r"\bvisa\s+support\b", 2.5),
        (r"\bfrro\s+registration\b", 2.5),
        (r"\bforeign\s+nationals\b", 2.5),
        (r"\bstudying\s+from\s+abroad\b", 2.5),
        (r"\bielts\s+required\b", 2.0)
    ],
    "lateral_entry": [
        (r"\blateral\s+entry\b", 3.5),
        (r"\bdirect\s+2nd\s+year\b", 3.0),
        (r"\bdiploma\s+to\s+degree\b", 2.5),
        (r"\bpolytechnic\s+lateral\b", 2.5),
        (r"\bjoin\s+in\s+second\s+year\b", 2.5),
        (r"\bbtech\s+le\b", 2.5)
    ],
    "attendance_rules": [
        (r"\b(attendance|attendance\s+rules?|shortage)\b", 3.0),
        (r"\b75\s*%\s*attendance\b", 3.0),
        (r"\bminimum\s+attendance\b", 2.5),
        (r"\bmedical\s+leave\s+attendance\b", 2.5),
        (r"\bwhat\s+if\s+attendance\s+is\s+low\b", 2.5),
        (r"\bdebarred\s+due\s+to\s+attendance\b", 2.5)
    ],
    "contact": [
        (r"\b(contact|phone|call|helpline|toll\s*free|email)\b", 2.5),
        (r"\bhow\s+to\s+reach\b", 2.0),
        (r"\baddress\s+of\s+lpu\b", 2.5),
        (r"\bwhere\s+is\s+lpu\s+located\b", 2.5),
        (r"\badmission\s+office\s+number\b", 3.0),
        (r"\bcampus\s+address\b", 2.5)
    ],
    "thanks": [
        (r"\b(thanks|thank\s+you|thx|appreciate\s+it)\b", 2.5),
        (r"\bthank\s+you\s+so\s+much\b", 3.0),
        (r"\bmany\s+thanks\b", 2.5),
        (r"\bthanks\s+a\s+lot\b", 2.5),
        (r"\bvery\s+helpful\b", 2.0)
    ],
    "goodbye": [
        (r"\b(bye|goodbye|cya|see\s+you|take\s+care)\b", 2.5),
        (r"\bexit\b", 2.0),
        (r"\bquit\b", 2.0),
        (r"\bhave\s+a\s+good\s+day\b", 2.0),
        (r"\btalk\s+later\b", 2.0)
    ],
    "reset": [
        (r"\b(start\s+over|reset|clear|restart|new\s+conversation)\b", 3.0),
        (r"\bbegin\s+again\b", 2.5),
        (r"\bclear\s+chat\b", 2.5),
        (r"\bstart\s+from\s+beginning\b", 2.5),
        (r"\breset\s+bot\b", 3.0)
    ]
}

# V2 EXTRA PATTERNS: Hinglish, slang, and common colloquial phrasing
V2_EXTRA_PATTERNS = {
    "fees": [
        (r"\b(paisa|kharcha|kitna\s+lagega|kitni\s+fees|kitna\s+paisa)\b", 3.0),
        (r"\bhow\s+much\s+(paisa|money)\b", 2.5),
        (r"\bfee\b", 2.0),
        (r"\b(rate|pricing)\b", 1.8)
    ],
    "eligibility": [
        (r"\b(cut\s*off|cutoff)\b", 2.5),
        (r"\bminimum\s+percent\b", 2.5),
        (r"\bkitne\s+(marks|percent)\s+chahiye\b", 3.0),
        (r"\bmarks\s+needed\b", 2.2)
    ],
    "hostel": [
        (r"\b(rehna|kamra|pg|stay)\b", 2.5),
        (r"\b(ac|non-ac)\s+room\b", 2.5),
        (r"\bhostel\s+charges\b", 3.0),
        (r"\bgirls\s+hostel|boys\s+hostel\b", 2.8),
        (r"\bhostel\s+milega\s+kya\b", 3.0)
    ],
    "contact": [
        (r"\b(pata|kahan\s+hai|kaha\s+hai|location)\b", 2.5),
        (r"\bnumber\s+batao\b", 2.8),
        (r"\bhow\s+to\s+contact\b", 2.5)
    ],
    "admission_process": [
        (r"\b(dakhila|daakhila|kaise\s+le)\b", 3.0),
        (r"\bhow\s+can\s+i\s+join\b", 2.5),
        (r"\bapply\s+online\b", 2.5),
        (r"\bkaise\s+apply\s+karein\b", 3.0)
    ],
    "scholarships": [
        (r"\b(waiver|concession|discount)\b", 2.5),
        (r"\bcan\s+i\s+get\s+scholarship\b", 2.5),
        (r"\bscholarship\s+milegi\b", 2.8)
    ],
    "admission_deadline": [
        (r"\b(kab\s+tak|last\s+day|kab\s+tak\s+last\s+date)\b", 3.0),
        (r"\bdate\s+to\s+apply\b", 2.5)
    ]
}


def get_patterns(version=None):
    """Retrieve full intent dictionary based on BOT_VERSION."""
    if version is None:
        version = BOT_VERSION

    patterns = {}
    for intent, pat_list in BASE_PATTERNS.items():
        patterns[intent] = list(pat_list)

    if version == "v2":
        for intent, extra_list in V2_EXTRA_PATTERNS.items():
            if intent in patterns:
                patterns[intent].extend(extra_list)

    return patterns


def detect_intent(cleaned_text: str, version: str = None) -> tuple[str, float]:
    """
    Match text against intent rules and return (detected_intent, score).
    If highest score < MIN_SCORE, return ('unknown', score).
    """
    if not cleaned_text or not cleaned_text.strip():
        return ("unknown", 0.0)

    patterns = get_patterns(version)
    intent_scores = {}

    for intent, pat_list in patterns.items():
        score = 0.0
        for pattern_str, weight in pat_list:
            if re.search(pattern_str, cleaned_text, re.IGNORECASE):
                score += weight
        if score > 0:
            intent_scores[intent] = score

    if not intent_scores:
        return ("unknown", 0.0)

    best_intent = max(intent_scores, key=intent_scores.get)
    best_score = intent_scores[best_intent]

    if best_score < MIN_SCORE:
        return ("unknown", best_score)

    return (best_intent, best_score)
