"""
engine/entities.py
==================
Layer 3 (L3): Entity Detection and Informational Summary Cards.

Viva Explanation:
If a user simply types the name of an entity (e.g. 'B.Tech CSE', 'Girls Hostel',
'LPUNEST', 'Phagwara', 'Migration Certificate', 'Sports Scholarship', 'UniMall')
without an explicit verb, L3 catches it immediately and generates a structured
summary card containing key university facts.
"""

import os
import json
import re
from config import KB_PATH

def load_kb():
    if os.path.exists(KB_PATH):
        try:
            with open(KB_PATH, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception:
            return {}
    return {}

KB = load_kb()


def detect_entity(text: str):
    """
    Scans text for known university entities across programmes, hostel types,
    scholarships, exams, campus facilities, locations, and documents.
    Returns a structured summary card dictionary or None.
    """
    if not text:
        return None

    lower_text = text.lower()

    # 1. Programmes
    for prog in KB.get("programmes", []):
        prog_name = prog["name"].lower()
        if prog_name in lower_text or prog["code"].lower() in lower_text:
            return {
                "type": "programme",
                "title": prog["name"],
                "content": (
                    f"🎓 **{prog['name']}**\n"
                    f"• **Duration:** {prog['duration']}\n"
                    f"• **Annual Fee:** {prog['annual_fee']}\n"
                    f"• **Eligibility:** {prog['eligibility']}\n"
                    f"• **Available Seats:** {prog['seats']}\n"
                    f"• **Highlights:** {prog.get('curriculum_highlights', 'Industry aligned')}"
                ),
                "chips": [f"Fees for {prog['name']}", "Scholarship Criteria", "LPUNEST Details", "Hostel Fees"]
            }
        for alias in prog.get("aliases", []):
            if re.search(r"\b" + re.escape(alias.lower()) + r"\b", lower_text):
                return {
                    "type": "programme",
                    "title": prog["name"],
                    "content": (
                        f"🎓 **{prog['name']}**\n"
                        f"• **Duration:** {prog['duration']}\n"
                        f"• **Annual Fee:** {prog['annual_fee']}\n"
                        f"• **Eligibility:** {prog['eligibility']}\n"
                        f"• **Available Seats:** {prog['seats']}\n"
                        f"• **Highlights:** {prog.get('curriculum_highlights', 'Industry aligned')}"
                    ),
                    "chips": [f"Fees for {prog['name']}", "Scholarship Criteria", "LPUNEST Details", "Hostel Fees"]
                }

    # 2. Hostel Types
    if re.search(r"\b(hostel|boys hostel|girls hostel|ac hostel|dormitory)\b", lower_text):
        h = KB.get("hostel", {})
        is_girls = "girl" in lower_text
        gender_key = "girls" if is_girls else "boys"
        options = h.get(gender_key, {}).get("options", [])
        opt_str = "\n".join([f"• {o['type']}: **{o['fee']}**" for o in options[:3]])
        return {
            "type": "hostel",
            "title": f"Hostel Accommodation ({gender_key.capitalize()})",
            "content": (
                f"🏢 **LPU {gender_key.capitalize()} Residential Facilities:**\n"
                f"{h.get('overview')}\n\n"
                f"**Key Room Options:**\n{opt_str}\n\n"
                f"• **Mess:** {h.get('mess_plans', {}).get('standard_mess')}\n"
                f"• **Curfew & Safety:** {h.get('curfew')}"
            ),
            "chips": ["Girls Hostel Fees" if not is_girls else "Boys Hostel Fees", "Mess Facilities", "Hostel Rules", "Contact Admissions"]
        }

    # 3. Entrance Exam (LPUNEST)
    if re.search(r"\b(lpunest|nest|entrance exam)\b", lower_text):
        nest = KB.get("entrance_exam", {})
        return {
            "type": "exam",
            "title": nest.get("name"),
            "content": (
                f"📝 **{nest.get('name')}:**\n"
                f"{nest.get('description')}\n\n"
                f"• **Exam Modes:** {', '.join(nest.get('modes', []))}\n"
                f"• **Slot Booking:** {nest.get('slot_booking')}\n"
                f"• **Syllabus:** {nest.get('syllabus')}\n"
                f"• **Kit Fee:** {nest.get('application_fee', 'Rs 1,000 for Boys, Rs 500 for Girls')}"
            ),
            "chips": ["Scholarship Slabs", "Apply for LPUNEST", "B.Tech CSE Eligibility", "Deadlines"]
        }

    # 4. Campus Landmarks
    if re.search(r"\b(unimall|sports arena|hospital|unihospital|library)\b", lower_text):
        fac = KB.get("campus_facilities", {})
        landmark = "unimall" if "unimall" in lower_text else ("hospital" if "hospital" in lower_text else "sports")
        val = fac.get(landmark, fac.get("unimall"))
        return {
            "type": "facility",
            "title": f"Campus Landmark: {landmark.capitalize()}",
            "content": f"🏛️ **LPU Campus Infrastructure:**\n• **{landmark.capitalize()}:** {val}",
            "chips": ["Hostel Facilities", "Campus Tour", "Location Address", "Contact Admissions"]
        }

    # 5. Location / Phagwara / Punjab
    if re.search(r"\b(phagwara|jalandhar|punjab|gt road|location|address)\b", lower_text):
        c = KB.get("contact", {})
        return {
            "type": "location",
            "title": "University Location",
            "content": (
                f"📍 **LPU Campus Address & Connectivity:**\n"
                f"• **Address:** {c.get('address')}\n"
                f"• **Nearest Railway Station:** Phagwara Junction (8 km) and Jalandhar Cantt (12 km).\n"
                f"• **Toll-Free Helpline:** {c.get('toll_free')}\n"
                f"• **Admissions Desk:** {c.get('phone')}"
            ),
            "chips": ["Programmes Offered", "Hostel Details", "How to Apply", "Contact Admissions"]
        }

    return None
