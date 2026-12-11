"""
engine/pipeline.py
==================
6-Layer Symbolic Conversational Pipeline Orchestrator.

Viva Explanation:
This module enforces the "ALWAYS ANSWER" architecture.
The user must NEVER see negative apology phrases like "I'm sorry" or "could not understand".
Every message is evaluated through 6 deterministic symbolic layers in strict sequential order:

  L1. INTENT RULES: Weighted regex/keyword matching + slot filling (exact answers from KB).
  L2. FAQ MATCHER: 150+ Knowledge Base FAQs scored by hand-written weighted keyword overlap.
  L3. ENTITY ANSWER: Entity extraction generating fact cards for courses, hostel, exams, locations.
  L4. CONTEXT ANSWER: Dialogue state tracking using last_intent and filled slots for short/vague messages.
  L5. SMART GUIDED REPLY: Positive synthesis of closest FAQ match + related topic chips + official admissions contact.
  L6. SMALL TALK / OUT-OF-SCOPE: Friendly handling of greetings, jokes, identity, abuse, and off-topic questions.

Confidence Levels:
- "high":   L1, L2, L3
- "medium": L4
- "low":    L5, L6
Strict Answer Rate = (high + medium) / total * 100
"""

import json
import os
import re
from config import BOT_VERSION, SMALLTALK_PATH, KB_PATH
from engine.rules import execute_rules, get_programme_info
from engine.faq_matcher import match_faq, get_top_faq_matches
from engine.entities import detect_entity
from engine.context import get_context, update_context

def load_smalltalk():
    if os.path.exists(SMALLTALK_PATH):
        try:
            with open(SMALLTALK_PATH, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception:
            return {}
    return {}

SMALLTALK = load_smalltalk()

def load_kb():
    if os.path.exists(KB_PATH):
        try:
            with open(KB_PATH, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception:
            return {}
    return {}

KB = load_kb()


def match_smalltalk(cleaned_text: str):
    """Helper to check smalltalk.json for conversational pleasantries."""
    if not cleaned_text:
        return None
    for category, item in SMALLTALK.items():
        for pat in item.get("patterns", []):
            if re.search(r"\b" + re.escape(pat) + r"\b", cleaned_text, re.IGNORECASE):
                return {
                    "response": item["response"],
                    "chips": item.get("chips", ["Programmes Offered", "Fees", "Hostel", "Scholarships", "Contact"]),
                    "intent": f"smalltalk_{category}"
                }
    return None


def run_pipeline(session_id: str,
                 raw_text: str,
                 cleaned_text: str,
                 detected_intent: str,
                 score: float,
                 extracted_slots: dict,
                 version: str = None) -> dict:
    """
    Executes the 6-layer fallback cascade.
    Guarantees an informative, positive, helpful response on EVERY input.
    """
    if version is None:
        version = BOT_VERSION

    context = get_context(session_id)
    persisted_slots = dict(context.get("slots", {}))
    persisted_slots.update(extracted_slots)

    # Handle completely empty or whitespace input
    if not cleaned_text or not cleaned_text.strip():
        resp = ("Welcome to Lovely Professional University (LPU) Admission & Student Helpdesk! "
                "How can I assist you with academic programmes, fees, scholarships, or hostel accommodation?")
        chips = ["Programmes Offered", "Fee Structure", "Hostel Details", "LPUNEST Exam", "Scholarships", "Contact Admissions"]
        update_context(session_id, "greeting", persisted_slots, None, raw_text, resp)
        return {
            "response": resp,
            "chips": chips,
            "intent": "greeting",
            "layer_used": "L6_SMALLTALK",
            "confidence_level": "low",
            "answered": 1,
            "slots": persisted_slots
        }

    # Handle pure entity input first if the message is brief (e.g. course code or entity name)
    # so entity summary cards are triggered directly when the user enters just an entity.
    entity_card = detect_entity(cleaned_text + " " + raw_text)
    if entity_card and len(cleaned_text.split()) <= 4:
        resp = entity_card["content"]
        chips = entity_card.get("chips", ["Check Eligibility", "Hostel Fees", "Scholarship Slabs", "Apply Now"])
        update_context(session_id, f"entity_{entity_card['type']}", persisted_slots, None, cleaned_text, resp)
        return {
            "response": resp,
            "chips": chips,
            "intent": f"entity_{entity_card['type']}",
            "layer_used": "L3_ENTITY_ANSWER",
            "confidence_level": "high",
            "answered": 1,
            "slots": persisted_slots
        }

    # =========================================================================
    # LAYER 1: INTENT PRODUCTION RULES
    # =========================================================================
    if detected_intent and detected_intent != "unknown" and score >= 1.0:
        l1_result = execute_rules(
            session_id=session_id,
            cleaned_text=cleaned_text,
            detected_intent=detected_intent,
            score=score,
            extracted_slots=extracted_slots
        )
        if l1_result:
            l1_result["layer_used"] = "L1_INTENT_RULES"
            l1_result["confidence_level"] = "high"
            return l1_result

    # =========================================================================
    # LAYER 2: FAQ MATCHER (150+ Knowledge Base Entries)
    # =========================================================================
    faq_entry, faq_score = match_faq(cleaned_text, version=version)
    if faq_entry:
        resp = f"📌 **{faq_entry['question']}**\n{faq_entry['answer']}"
        chips = ["Fee Structure", "Hostel Details", "LPUNEST Exam", "Scholarships", "Contact Admissions"]
        update_context(session_id, "faq_answer", persisted_slots, None, cleaned_text, resp)
        return {
            "response": resp,
            "chips": chips,
            "intent": f"faq_{faq_entry.get('category', 'general').lower()}",
            "layer_used": "L2_FAQ_MATCHER",
            "confidence_level": "high",
            "answered": 1,
            "slots": persisted_slots,
            "score": faq_score
        }

    # =========================================================================
    # LAYER 3: ENTITY ANSWER (Summary Cards for Courses, Hostels, Exams, Facilities)
    # =========================================================================
    entity_card = detect_entity(cleaned_text + " " + raw_text)
    if entity_card:
        resp = entity_card["content"]
        chips = entity_card.get("chips", ["Check Eligibility", "Hostel Fees", "Scholarship Slabs", "Apply Now"])
        update_context(session_id, f"entity_{entity_card['type']}", persisted_slots, None, cleaned_text, resp)
        return {
            "response": resp,
            "chips": chips,
            "intent": f"entity_{entity_card['type']}",
            "layer_used": "L3_ENTITY_ANSWER",
            "confidence_level": "high",
            "answered": 1,
            "slots": persisted_slots
        }

    # =========================================================================
    # LAYER 4: CONTEXT ANSWER (Interpreting Short / Vague Messages via Working Memory)
    # =========================================================================
    last_intent = context.get("last_intent")
    tokens = cleaned_text.split()

    # If message is short (<= 4 words) or elliptical like "and for girls?", "how much?", "that one"
    if len(tokens) <= 5 and (last_intent or persisted_slots):
        # Elliptical gender question: "and for girls?", "what about boys?"
        if "girl" in cleaned_text or "female" in cleaned_text:
            persisted_slots["hostel_type"] = "girls"
            h_data = KB.get("hostel", {}).get("girls", {}).get("options", [])
            opt_str = "\n".join([f"• {opt['type']}: **{opt['fee']}**" for opt in h_data[:3]])
            resp = (f"🏢 **LPU Girls Hostel Accommodation Details:**\n{opt_str}\n\n"
                    f"• **Curfew:** 7:30 PM turnstile biometric entry.\n"
                    f"• **Mess:** 4 meals/day included in standard mess plan.")
            chips = ["Boys Hostel Fees", "Mess Facilities", "Hostel Rules", "Contact Admissions"]
            update_context(session_id, "hostel", persisted_slots, None, cleaned_text, resp)
            return {
                "response": resp,
                "chips": chips,
                "intent": "hostel",
                "layer_used": "L4_CONTEXT_ANSWER",
                "confidence_level": "medium",
                "answered": 1,
                "slots": persisted_slots
            }

        # Elliptical "how much?" or "fees?"
        if any(w in cleaned_text for w in ["how much", "cost", "kitna", "fee"]):
            prog = persisted_slots.get("programme")
            if prog:
                p_data = get_programme_info(prog)
                if p_data:
                    resp = f"The annual tuition fee for **{p_data['name']}** is **{p_data['annual_fee']}** ({p_data['duration']})."
                    chips = ["Hostel Fees", "Scholarships", "Eligibility Criteria", "Apply Now"]
                    update_context(session_id, "fees", persisted_slots, None, cleaned_text, resp)
                    return {
                        "response": resp,
                        "chips": chips,
                        "intent": "fees",
                        "layer_used": "L4_CONTEXT_ANSWER",
                        "confidence_level": "medium",
                        "answered": 1,
                        "slots": persisted_slots
                    }

        # If previous intent was scholarship and user types percentage
        if last_intent == "scholarships" and "percentage" in extracted_slots:
            pct = extracted_slots["percentage"]
            slab = "Phase 1 (Up to 50% waiver)" if pct >= 95 else ("Phase 2 (Up to 40% waiver)" if pct >= 90 else "Phase 3 (Up to 30% waiver)")
            resp = f"With **{pct}% marks**, you qualify for **{slab}** on your tuition fees per semester at LPU!"
            chips = ["B.Tech CSE Fees", "LPUNEST Registration", "Hostel Fees", "Contact Helpline"]
            update_context(session_id, "scholarships", persisted_slots, None, cleaned_text, resp)
            return {
                "response": resp,
                "chips": chips,
                "intent": "scholarships",
                "layer_used": "L4_CONTEXT_ANSWER",
                "confidence_level": "medium",
                "answered": 1,
                "slots": persisted_slots
            }

    # =========================================================================
    # LAYER 6 (EVALUATED BEFORE L5): SMALL TALK & OUT-OF-SCOPE
    # (Greetings, "how are you", jokes, identity, abuse)
    # =========================================================================
    st_result = match_smalltalk(cleaned_text)
    if st_result:
        update_context(session_id, st_result["intent"], persisted_slots, None, cleaned_text, st_result["response"])
        return {
            "response": st_result["response"],
            "chips": st_result["chips"],
            "intent": st_result["intent"],
            "layer_used": "L6_SMALLTALK",
            "confidence_level": "low",
            "answered": 1,
            "slots": persisted_slots
        }

    # =========================================================================
    # LAYER 5: SMART GUIDED REPLY (Positive Guidance - NEVER An Apology)
    # =========================================================================
    top_matches = get_top_faq_matches(cleaned_text, top_k=2)
    contact = KB.get("contact", {})

    faq_snippets = ""
    if top_matches:
        snippets_list = []
        for m in top_matches:
            snippets_list.append(f"• **{m['question']}**: {m['answer']}")
        faq_snippets = "\n\n**Here is the closest information from our university database:**\n" + "\n".join(snippets_list)

    resp = (
        f"Here are the most relevant admission and campus details for your inquiry:{faq_snippets}\n\n"
        f"📞 **Direct Admission Support:**\n"
        f"• **Phone:** {contact.get('toll_free', '1800 102 4430')} / {contact.get('phone', '+91-1822-285555')}\n"
        f"• **Email:** {contact.get('email', 'admissions@lpu.in')}\n"
        f"• **Official Portal:** [admission.lpu.in]({contact.get('website', 'https://www.lpu.in')})\n\n"
        f"Feel free to select one of the topics below for instant verified details:"
    )

    chips = ["Programmes Offered", "Fee Structure", "Hostel Details", "LPUNEST Exam", "Scholarships", "Contact Admissions"]
    update_context(session_id, "guided_reply", persisted_slots, None, cleaned_text, resp)

    return {
        "response": resp,
        "chips": chips,
        "intent": "guided_reply",
        "layer_used": "L5_SMART_GUIDED_REPLY",
        "confidence_level": "low",
        "answered": 1,
        "slots": persisted_slots
    }
