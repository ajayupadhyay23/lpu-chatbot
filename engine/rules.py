"""
engine/rules.py
===============
Symbolic IF-THEN Production Rule Engine for LPU Admission & Enquiry System.

Viva Explanation:
This module represents Layer 1 (L1) Production Rules.
Every rule follows the standard production rule format:
  IF (Premise / Condition) THEN (Action / Response)
"""

import json
import os
from config import KB_PATH
from engine.context import get_context, update_context, reset_context

def load_kb():
    if os.path.exists(KB_PATH):
        try:
            with open(KB_PATH, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception:
            return {}
    return {}

KB = load_kb()


def get_programme_info(prog_name: str):
    if not prog_name:
        return None
    prog_lower = prog_name.lower()
    for prog in KB.get("programmes", []):
        if prog["name"].lower() == prog_lower or prog["code"].lower() == prog_lower:
            return prog
        for alias in prog.get("aliases", []):
            if alias.lower() == prog_lower or alias.lower() in prog_lower:
                return prog
    return None


def execute_rules(session_id: str,
                  cleaned_text: str,
                  detected_intent: str,
                  score: float,
                  extracted_slots: dict):
    """
    Evaluates L1 IF-THEN rules. Returns structured response dict if matched,
    or None if no L1 rule is triggered (allowing L2-L6 fallback).
    """
    context = get_context(session_id)
    persisted_slots = dict(context.get("slots", {}))
    persisted_slots.update(extracted_slots)

    last_intent = context.get("last_intent")
    pending_intent = context.get("pending_intent")

    # RULE 0: RESET / START OVER
    # IF intent is 'reset' THEN purge memory state and restart dialogue.
    if detected_intent == "reset":
        reset_context(session_id)
        return {
            "response": "Dialogue history and slots have been reset. How may I assist you with Lovely Professional University admissions today?",
            "chips": ["Programmes Offered", "Fee Structure", "Hostel & Mess", "LPUNEST Exam", "Scholarships"],
            "answered": 1,
            "intent": "reset",
            "slots": {},
            "layer_used": "L1_INTENT_RULES",
            "confidence_level": "high"
        }

    # RULE 1: SLOT RESOLUTION FOR PENDING INTENTS
    # IF there is a pending intent (e.g. 'fees' awaiting 'programme') AND user supplied the slot THEN fulfill it.
    if pending_intent and "programme" in extracted_slots:
        detected_intent = pending_intent
        pending_intent = None

    # RULE 2: ELLIPTICAL FOLLOW-UP INTENT INHERITANCE
    # IF intent is unknown/weak BUT a new programme slot was provided AND last_intent was fees/eligibility,
    # THEN carry forward the last intent to the new programme!
    if (detected_intent == "unknown" or detected_intent == "programmes_offered") and "programme" in extracted_slots:
        if last_intent in ["fees", "eligibility"]:
            detected_intent = last_intent

    # RULE 3: GREETING
    # IF intent is 'greeting' THEN provide university intro and common navigation chips.
    if detected_intent == "greeting":
        resp = ("Hello! Welcome to Lovely Professional University (LPU) Admission & Enquiry Helpdesk. "
                "I am your rule-based AI assistant. How can I help you today?")
        chips = ["Programmes Offered", "Fee Structure", "Hostel Details", "Scholarships", "LPUNEST 2026"]
        update_context(session_id, detected_intent, persisted_slots, None, cleaned_text, resp)
        return {"response": resp, "chips": chips, "answered": 1, "intent": detected_intent, "slots": persisted_slots, "layer_used": "L1_INTENT_RULES", "confidence_level": "high"}

    # RULE 4: PROGRAMMES OFFERED
    # IF intent is 'programmes_offered' THEN list available degrees with chips for deep dive.
    if detected_intent == "programmes_offered":
        prog_list = [p["name"] for p in KB.get("programmes", [])]
        resp = ("Lovely Professional University offers over 150+ contemporary programmes. Top undergraduate & postgraduate options include:\n• " +
                "\n• ".join(prog_list[:8]) +
                "\n\nWhich course would you like to explore regarding eligibility, fees, or curriculum?")
        chips = ["B.Tech CSE", "BCA", "BBA", "MBA", "MCA", "B.Tech ECE"]
        update_context(session_id, detected_intent, persisted_slots, None, cleaned_text, resp)
        return {"response": resp, "chips": chips, "answered": 1, "intent": detected_intent, "slots": persisted_slots, "layer_used": "L1_INTENT_RULES", "confidence_level": "high"}

    # RULE 5: FEES (WITH SLOT FILLING)
    # IF intent is 'fees' AND 'programme' is supplied THEN return fee from KB.
    # ELSE IF 'programme' is missing THEN prompt user to choose a course and set pending_intent='fees'.
    if detected_intent == "fees":
        prog_name = persisted_slots.get("programme")
        if prog_name:
            prog_data = get_programme_info(prog_name)
            if prog_data:
                resp = (f"The fee structure for **{prog_data['name']}** at LPU is:\n"
                        f"• **Annual Fee:** {prog_data['annual_fee']}\n"
                        f"• **Duration:** {prog_data['duration']}\n"
                        f"• **Available Seats:** {prog_data['seats']}\n"
                        f"💡 *Note:* You can avail up to 50% scholarship through LPUNEST or top board percentage!")
                chips = ["Check Eligibility", "Hostel Fees", "Scholarship Slabs", "Admission Process"]
                update_context(session_id, detected_intent, persisted_slots, None, cleaned_text, resp)
                return {"response": resp, "chips": chips, "answered": 1, "intent": detected_intent, "slots": persisted_slots, "layer_used": "L1_INTENT_RULES", "confidence_level": "high"}

        # Programme missing: request slot filling
        resp = "For which programme would you like to know the fee structure? Please select an option below or type the course name:"
        chips = ["B.Tech CSE", "BCA", "BBA", "MBA", "MCA", "B.Sc"]
        update_context(session_id, detected_intent, persisted_slots, "fees", cleaned_text, resp)
        return {"response": resp, "chips": chips, "answered": 1, "intent": detected_intent, "slots": persisted_slots, "layer_used": "L1_INTENT_RULES", "confidence_level": "high"}

    # RULE 6: ELIGIBILITY (WITH SLOT FILLING)
    # IF intent is 'eligibility' AND 'programme' is known THEN return criteria.
    if detected_intent == "eligibility":
        prog_name = persisted_slots.get("programme")
        if prog_name:
            prog_data = get_programme_info(prog_name)
            if prog_data:
                resp = (f"Eligibility criteria for **{prog_data['name']}**:\n"
                        f"• **Requirement:** {prog_data['eligibility']}\n"
                        f"• **Curriculum Focus:** {prog_data.get('curriculum_highlights', 'Industry aligned')}\n"
                        f"• **Program Duration:** {prog_data['duration']}")
                chips = [f"Fees for {prog_data['name']}", "Scholarship Criteria", "LPUNEST Details", "Apply Now"]
                update_context(session_id, detected_intent, persisted_slots, None, cleaned_text, resp)
                return {"response": resp, "chips": chips, "answered": 1, "intent": detected_intent, "slots": persisted_slots, "layer_used": "L1_INTENT_RULES", "confidence_level": "high"}

        resp = "Please tell me which course eligibility you want to check (e.g. B.Tech CSE, BCA, MBA):"
        chips = ["B.Tech CSE", "BBA", "BCA", "MBA", "M.Tech"]
        update_context(session_id, detected_intent, persisted_slots, "eligibility", cleaned_text, resp)
        return {"response": resp, "chips": chips, "answered": 1, "intent": detected_intent, "slots": persisted_slots, "layer_used": "L1_INTENT_RULES", "confidence_level": "high"}

    # RULE 7: HOSTEL & RESIDENTIAL FACILITIES
    if detected_intent == "hostel":
        h_data = KB.get("hostel", {})
        h_type = persisted_slots.get("hostel_type", "boys")
        options = h_data.get(h_type, {}).get("options", [])
        opt_str = "\n".join([f"• {opt['type']}: **{opt['fee']}**" for opt in options[:4]])

        resp = (f"**LPU Hostel & Residential Accommodation ({h_type.capitalize()}):**\n"
                f"{h_data.get('overview')}\n\n"
                f"**Standard Room Slabs:**\n{opt_str}\n\n"
                f"• **Mess:** {h_data.get('mess_plans', {}).get('standard_mess')}\n"
                f"• **Rules & Safety:** {h_data.get('rules')}")
        chips = ["Girls Hostel Fees" if h_type == "boys" else "Boys Hostel Fees", "Mess Facilities", "Campus Life", "Contact Admissions"]
        update_context(session_id, detected_intent, persisted_slots, None, cleaned_text, resp)
        return {"response": resp, "chips": chips, "answered": 1, "intent": detected_intent, "slots": persisted_slots, "layer_used": "L1_INTENT_RULES", "confidence_level": "high"}

    # RULE 8: SCHOLARSHIPS
    if detected_intent == "scholarships":
        sch_data = KB.get("scholarships", {})
        pct = persisted_slots.get("percentage")

        prefix = ""
        if pct:
            if pct >= 95.0:
                prefix = f"🎯 Based on your score of **{pct}%**, you qualify for **Phase-1 Top Bracket (Up to 50% tuition waiver)**!\n\n"
            elif pct >= 90.0:
                prefix = f"🎯 Based on your score of **{pct}%**, you qualify for **Phase-2 Bracket (Up to 40% tuition waiver)**!\n\n"
            elif pct >= 80.0:
                prefix = f"🎯 Based on your score of **{pct}%**, you qualify for **Phase-3 Bracket (Up to 30% tuition waiver)**!\n\n"
            else:
                prefix = f"🎯 With a score of **{pct}%**, you can also earn high scholarships by appearing for **LPUNEST**!\n\n"

        slabs_str = "\n".join([f"• **{s['category']}:** {s['benefit']}" for s in sch_data.get("slabs", [])])
        spec_str = "\n".join([f"• **{s['name']}:** {s['benefit']}" for s in sch_data.get("special_schemes", [])[:2]])

        resp = (f"{prefix}**LPU Scholarship Schemes & Slabs:**\n{slabs_str}\n\n"
                f"**Special Scholarships:**\n{spec_str}")
        chips = ["LPUNEST Exam", "B.Tech CSE Fees", "Admission Process", "Contact Admissions"]
        update_context(session_id, detected_intent, persisted_slots, None, cleaned_text, resp)
        return {"response": resp, "chips": chips, "answered": 1, "intent": detected_intent, "slots": persisted_slots, "layer_used": "L1_INTENT_RULES", "confidence_level": "high"}

    # RULE 9: DOCUMENTS REQUIRED
    if detected_intent == "documents_required":
        docs = KB.get("documents_required", [])
        resp = ("**Mandatory Documents for LPU Admission Verification:**\n• " +
                "\n• ".join(docs[:7]) +
                "\n\n*Note:* Self-attested digital scans are uploaded online on admission.lpu.in.")
        chips = ["Admission Process", "Deadlines", "Fee Payment", "Contact Admissions"]
        update_context(session_id, detected_intent, persisted_slots, None, cleaned_text, resp)
        return {"response": resp, "chips": chips, "answered": 1, "intent": detected_intent, "slots": persisted_slots, "layer_used": "L1_INTENT_RULES", "confidence_level": "high"}

    # RULE 10: ADMISSION DEADLINE
    if detected_intent == "admission_deadline":
        deadlines = KB.get("admission_deadline", {})
        resp = (f"**Important Admission Deadlines ({deadlines.get('current_session')}):**\n"
                f"• **Phase 1 (Best Scholarship):** {deadlines.get('phase_1_deadline')}\n"
                f"• **Phase 2 (Regular Intake):** {deadlines.get('phase_2_deadline')}\n"
                f"• **Final Seat Confirmation:** {deadlines.get('last_date_for_seat_confirmation')}\n"
                f"• **Session Commencement:** {deadlines.get('classes_commencement')}")
        chips = ["How to Apply", "LPUNEST Registration", "Documents Required", "Programmes Offered"]
        update_context(session_id, detected_intent, persisted_slots, None, cleaned_text, resp)
        return {"response": resp, "chips": chips, "answered": 1, "intent": detected_intent, "slots": persisted_slots, "layer_used": "L1_INTENT_RULES", "confidence_level": "high"}

    # RULE 11: ADMISSION PROCESS
    if detected_intent == "admission_process":
        steps = KB.get("admission_process", [])
        resp = ("**Step-by-Step LPU Admission Procedure:**\n" +
                "\n".join([f"**{s}**" if s.startswith("Step") else f"• {s}" for s in steps]) +
                "\n\nOfficial Portal: [admission.lpu.in](https://admission.lpu.in)")
        chips = ["Admission Deadlines", "LPUNEST Test", "Fee Structure", "Contact Helpline"]
        update_context(session_id, detected_intent, persisted_slots, None, cleaned_text, resp)
        return {"response": resp, "chips": chips, "answered": 1, "intent": detected_intent, "slots": persisted_slots, "layer_used": "L1_INTENT_RULES", "confidence_level": "high"}

    # RULE 12: ENTRANCE EXAM (LPUNEST)
    if detected_intent == "entrance_exam":
        nest = KB.get("entrance_exam", {})
        accepted = ", ".join(nest.get("other_accepted_exams", []))
        resp = (f"**{nest.get('name')}:**\n"
                f"{nest.get('description')}\n\n"
                f"• **Examination Modes:** {', '.join(nest.get('modes', []))}\n"
                f"• **National Exams Accepted:** {accepted}\n"
                f"• **Slot Booking:** {nest.get('slot_booking')}\n"
                f"• **Syllabus:** {nest.get('syllabus')}")
        chips = ["Scholarship Slabs", "Apply for LPUNEST", "B.Tech CSE Eligibility", "Sample Question Papers"]
        update_context(session_id, detected_intent, persisted_slots, None, cleaned_text, resp)
        return {"response": resp, "chips": chips, "answered": 1, "intent": detected_intent, "slots": persisted_slots, "layer_used": "L1_INTENT_RULES", "confidence_level": "high"}

    # RULE 13: PLACEMENTS
    if detected_intent == "placements":
        plc = KB.get("placements", {})
        recs = ", ".join(plc.get("top_recruiters", [])[:6])
        resp = (f"**LPU Placement Highlights:**\n"
                f"• **Overview:** {plc.get('overview')}\n"
                f"• **Highest Package:** {plc.get('highest_package')}\n"
                f"• **Average Package:** {plc.get('average_package')}\n"
                f"• **Top Multinational Recruiters:** {recs}\n"
                f"• **Internships:** {plc.get('internships')}")
        chips = ["B.Tech CSE Placement", "Programmes Offered", "Scholarships", "Campus Tour"]
        update_context(session_id, detected_intent, persisted_slots, None, cleaned_text, resp)
        return {"response": resp, "chips": chips, "answered": 1, "intent": detected_intent, "slots": persisted_slots, "layer_used": "L1_INTENT_RULES", "confidence_level": "high"}

    # RULE 14: CAMPUS FACILITIES
    if detected_intent == "campus_facilities":
        fac = KB.get("campus_facilities", {})
        resp = ("**LPU 600-Acre Smart Campus Infrastructure:**\n"
                f"• **UniMall:** {fac.get('unimall')}\n"
                f"• **Sports Arena:** {fac.get('sports')}\n"
                f"• **UniHospital:** {fac.get('hospital')}\n"
                f"• **Central Library:** {fac.get('library')}\n"
                f"• **Connectivity:** {fac.get('connectivity')}")
        chips = ["Hostel Accommodation", "Campus Address", "Programmes Offered", "Admissions 2026"]
        update_context(session_id, detected_intent, persisted_slots, None, cleaned_text, resp)
        return {"response": resp, "chips": chips, "answered": 1, "intent": detected_intent, "slots": persisted_slots, "layer_used": "L1_INTENT_RULES", "confidence_level": "high"}

    # RULE 15: TRANSPORT
    if detected_intent == "transport":
        t = KB.get("transport", {})
        resp = (f"**LPU Day-Scholar Transport Fleet:**\n"
                f"{t.get('overview')}\n\n"
                f"• **Routes Covered:** {t.get('routes')}\n"
                f"• **Annual Transport Fee:** {t.get('annual_fee')}\n"
                f"• **Bus Pass:** {t.get('day_scholar_pass')}")
        chips = ["Campus Address", "Hostel Facilities", "Fee Structure", "Contact Helpline"]
        update_context(session_id, detected_intent, persisted_slots, None, cleaned_text, resp)
        return {"response": resp, "chips": chips, "answered": 1, "intent": detected_intent, "slots": persisted_slots, "layer_used": "L1_INTENT_RULES", "confidence_level": "high"}

    # RULE 16: REFUND POLICY
    if detected_intent == "refund_policy":
        r = KB.get("refund_policy", {})
        slabs_str = "\n".join([f"• {s}" for s in r.get("slabs", [])[:3]])
        resp = (f"**LPU Fee Refund & Cancellation Policy:**\n"
                f"{r.get('overview')}\n\n"
                f"**Statutory Refund Slabs:**\n{slabs_str}\n\n"
                f"• **Process:** {r.get('process')}")
        chips = ["Admission Process", "Fee Payment", "Deadlines", "Contact Admissions"]
        update_context(session_id, detected_intent, persisted_slots, None, cleaned_text, resp)
        return {"response": resp, "chips": chips, "answered": 1, "intent": detected_intent, "slots": persisted_slots, "layer_used": "L1_INTENT_RULES", "confidence_level": "high"}

    # RULE 17: INTERNATIONAL STUDENTS
    if detected_intent == "international_students":
        intl = KB.get("international_students", {})
        resp = (f"**International & NRI Student Admissions:**\n"
                f"{intl.get('overview')}\n\n"
                f"• **English Requirement:** {intl.get('english_requirement')}\n"
                f"• **Visa Support:** {intl.get('visa_support')}\n"
                f"• **Hostel Accommodation:** {intl.get('hostel')}")
        chips = ["Programmes Offered", "Fee Structure", "Hostel Details", "Contact Admissions"]
        update_context(session_id, detected_intent, persisted_slots, None, cleaned_text, resp)
        return {"response": resp, "chips": chips, "answered": 1, "intent": detected_intent, "slots": persisted_slots, "layer_used": "L1_INTENT_RULES", "confidence_level": "high"}

    # RULE 18: LATERAL ENTRY
    if detected_intent == "lateral_entry":
        le = KB.get("lateral_entry", {})
        progs = ", ".join(le.get("programmes", []))
        resp = (f"**LPU Lateral Entry (Direct 2nd Year Admission):**\n"
                f"{le.get('overview')}\n\n"
                f"• **Available Programmes:** {progs}\n"
                f"• **Eligibility:** {le.get('eligibility')}\n"
                f"• **Programme Duration:** {le.get('duration')}")
        chips = ["B.Tech CSE Fees", "Eligibility Criteria", "Apply Online", "Contact Helpline"]
        update_context(session_id, detected_intent, persisted_slots, None, cleaned_text, resp)
        return {"response": resp, "chips": chips, "answered": 1, "intent": detected_intent, "slots": persisted_slots, "layer_used": "L1_INTENT_RULES", "confidence_level": "high"}

    # RULE 19: ATTENDANCE RULES
    if detected_intent == "attendance_rules":
        att = KB.get("attendance_rules", {})
        resp = (f"**LPU Academic Attendance Regulations:**\n"
                f"{att.get('overview')}\n\n"
                f"• **Mandatory Requirement:** {att.get('mandatory_percentage')}\n"
                f"• **Medical Relaxation:** {att.get('medical_relaxation')}\n"
                f"• **Examination Consequence:** {att.get('consequence')}")
        chips = ["Hostel Rules", "Campus Life", "Programmes Offered", "Contact Admissions"]
        update_context(session_id, detected_intent, persisted_slots, None, cleaned_text, resp)
        return {"response": resp, "chips": chips, "answered": 1, "intent": detected_intent, "slots": persisted_slots, "layer_used": "L1_INTENT_RULES", "confidence_level": "high"}

    # RULE 20: CONTACT & LOCATION
    if detected_intent == "contact":
        c = KB.get("contact", {})
        resp = ("**Lovely Professional University - Admissions Contact Information:**\n"
                f"• **Address:** {c.get('address')}\n"
                f"• **Toll-Free Helpline:** {c.get('toll_free')}\n"
                f"• **Direct Lines:** {c.get('phone')}\n"
                f"• **Email:** {c.get('email')}\n"
                f"• **Official Website:** {c.get('website')}\n"
                f"• **Counseling Hours:** {c.get('working_hours')}")
        chips = ["How to Apply", "Fee Structure", "Hostel Details", "Campus Facilities"]
        update_context(session_id, detected_intent, persisted_slots, None, cleaned_text, resp)
        return {"response": resp, "chips": chips, "answered": 1, "intent": detected_intent, "slots": persisted_slots, "layer_used": "L1_INTENT_RULES", "confidence_level": "high"}

    # RULE 21: THANKS
    if detected_intent == "thanks":
        resp = "You are most welcome! Let me know if you have any more questions about LPU admissions, courses, or hostel life."
        chips = ["Fee Structure", "Hostel Fees", "Scholarships", "Contact Information"]
        update_context(session_id, detected_intent, persisted_slots, None, cleaned_text, resp)
        return {"response": resp, "chips": chips, "answered": 1, "intent": detected_intent, "slots": persisted_slots, "layer_used": "L1_INTENT_RULES", "confidence_level": "high"}

    # RULE 22: GOODBYE
    if detected_intent == "goodbye":
        resp = "Thank you for inquiring about Lovely Professional University. Have a wonderful day and best of luck with your academic journey!"
        chips = ["Start Over", "Contact Admissions"]
        update_context(session_id, detected_intent, persisted_slots, None, cleaned_text, resp)
        return {"response": resp, "chips": chips, "answered": 1, "intent": detected_intent, "slots": persisted_slots, "layer_used": "L1_INTENT_RULES", "confidence_level": "high"}

    return None
