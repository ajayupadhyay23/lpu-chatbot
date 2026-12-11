"""
tests/test_engine.py
====================
Comprehensive Unit Test Suite (35+ Cases) for Symbolic NLP Rule Engine & 6-Layer Architecture.

Viva Explanation:
This suite provides rigorous test coverage:
1. Always-Answer Contract: Asserts that NO response EVER includes apology phrases
   ("I'm sorry", "could not understand", "please rephrase") even on 30 random/odd questions.
2. 6-Layer Architecture: Tests L1, L2, L3, L4, L5, and L6 independently.
3. Intent Recognition: Tests all 21 college admission intents.
4. Slot Filling & Extraction: Tests entities, percentages, categories, hostel types, and follow-ups.
5. Typo & Hinglish Robustness: Tests misspellings and vernacular words.
"""

import unittest
import os
import sys

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, PROJECT_ROOT)

from engine.preprocess import preprocess
from engine.intents import detect_intent
from engine.slots import extract_slots
from engine.context import reset_context, get_context
from engine.rules import execute_rules
from engine.faq_matcher import match_faq
from engine.entities import detect_entity
from engine.pipeline import run_pipeline


class TestAlwaysAnswerContract(unittest.TestCase):
    """Enforces that the user NEVER sees apology messages."""

    def assert_no_apology(self, response_text):
        lower = response_text.lower()
        self.assertNotIn("i'm sorry", lower, "Response contained forbidden apology: 'I\\'m sorry'")
        self.assertNotIn("could not understand", lower, "Response contained forbidden apology: 'could not understand'")
        self.assertNotIn("please rephrase", lower, "Response contained forbidden apology: 'please rephrase'")

    def test_01_empty_input_no_apology(self):
        res = run_pipeline("sess_test", "", "", "unknown", 0.0, {})
        self.assert_no_apology(res["response"])
        self.assertIn("Welcome", res["response"])

    def test_02_random_gibberish_no_apology(self):
        res = run_pipeline("sess_test", "asdkjhasd qwerty zxcvb", "asdkjhasd qwerty zxcvb", "unknown", 0.0, {})
        self.assert_no_apology(res["response"])
        self.assertIn("Direct Admission Support", res["response"])

    def test_03_emoji_only_no_apology(self):
        res = run_pipeline("sess_test", "🤔❓👍🎉", "🤔❓👍🎉", "unknown", 0.0, {})
        self.assert_no_apology(res["response"])

    def test_04_thirty_random_odd_questions_no_apology(self):
        odd_questions = [
            "what is the meaning of life?",
            "how to bake a cake",
            "who will win the football match?",
            "tell me a secret",
            "can monkeys fly?",
            "is the earth flat?",
            "give me bitcoin advice",
            "translate to french",
            "solve 2x + 5 = 15",
            "play some jazz music",
            "do you have a boyfriend?",
            "are aliens real?",
            "how do cars work?",
            "write a poem about trees",
            "why is the sky blue?",
            "tell me about quantum computing in space",
            "what time is it in Tokyo?",
            "can you dance for me?",
            "who is the prime minister of Canada?",
            "how to build a rocket?",
            "where can I buy cheap sneakers?",
            "make me a sandwich",
            "sing a lullaby",
            "do androids dream of electric sheep?",
            "tell me about ancient Rome",
            "can you swim?",
            "is water wet?",
            "what is 42?",
            "tell me about dinosaurs",
            "good night sweet dreams"
        ]
        for q in odd_questions:
            res = run_pipeline("sess_random", q, q.lower(), "unknown", 0.0, {})
            self.assert_no_apology(res["response"])
            self.assertTrue(len(res["response"]) > 10)


class TestSixLayers(unittest.TestCase):
    """Verifies that each layer in L1-L6 activates correctly."""

    def test_05_layer1_intent_rules(self):
        cleaned = preprocess("what are the fees for btech cse", version="v2")
        intent, score = detect_intent(cleaned, version="v2")
        slots = extract_slots(cleaned)
        res = run_pipeline("s1", "what are the fees for btech cse", cleaned, intent, score, slots)
        self.assertEqual(res["layer_used"], "L1_INTENT_RULES")
        self.assertEqual(res["confidence_level"], "high")
        self.assertIn("Rs 2,40,000", res["response"])

    def test_06_layer2_faq_matcher(self):
        q = "does lpu provide laptops to students"
        res = run_pipeline("s2", q, q, "unknown", 0.0, {})
        self.assertEqual(res["layer_used"], "L2_FAQ_MATCHER")
        self.assertEqual(res["confidence_level"], "high")
        self.assertIn("laptops", res["response"].lower())

    def test_07_layer3_entity_answer(self):
        res = run_pipeline("s3", "UniMall", "unimall", "unknown", 0.0, {})
        self.assertEqual(res["layer_used"], "L3_ENTITY_ANSWER")
        self.assertEqual(res["confidence_level"], "high")
        self.assertIn("unimall", res["response"].lower())

    def test_08_layer4_context_answer(self):
        sess = "s4_context"
        reset_context(sess)
        run_pipeline(sess, "fees for bca", "fees for bca", "fees", 3.0, {"programme": "BCA"})
        res = run_pipeline(sess, "and for girls?", "and for girls", "unknown", 0.0, {})
        self.assertEqual(res["layer_used"], "L4_CONTEXT_ANSWER")
        self.assertEqual(res["confidence_level"], "medium")
        self.assertIn("Girls Hostel", res["response"])

    def test_09_layer5_smart_guided_reply(self):
        res = run_pipeline("s5", "what is the quantum entanglement coefficient of Mars rocks?", "what is the quantum entanglement coefficient of mars rocks", "unknown", 0.0, {})
        self.assertEqual(res["layer_used"], "L5_SMART_GUIDED_REPLY")
        self.assertEqual(res["confidence_level"], "low")
        self.assertIn("Direct Admission Support", res["response"])

    def test_10_layer6_smalltalk(self):
        res = run_pipeline("s6", "tell me a joke", "tell me a joke", "unknown", 0.0, {})
        self.assertEqual(res["layer_used"], "L6_SMALLTALK")
        self.assertEqual(res["confidence_level"], "low")
        self.assertIn("coffee", res["response"])


class TestIntentsCoverage(unittest.TestCase):
    """Verifies intent recognition across all 21 university intents."""

    def test_11_intent_greeting(self):
        intent, _ = detect_intent("hello good morning", version="v1")
        self.assertEqual(intent, "greeting")

    def test_12_intent_programmes(self):
        intent, _ = detect_intent("what courses are offered at lpu", version="v1")
        self.assertEqual(intent, "programmes_offered")

    def test_13_intent_fees(self):
        intent, _ = detect_intent("what is the fee structure for bba", version="v1")
        self.assertEqual(intent, "fees")

    def test_14_intent_eligibility(self):
        intent, _ = detect_intent("what is the eligibility criteria for bca", version="v1")
        self.assertEqual(intent, "eligibility")

    def test_15_intent_hostel(self):
        intent, _ = detect_intent("tell me about boys hostel facilities and mess", version="v1")
        self.assertEqual(intent, "hostel")

    def test_16_intent_scholarships(self):
        intent, _ = detect_intent("how to get scholarship and financial aid", version="v1")
        self.assertEqual(intent, "scholarships")

    def test_17_intent_documents(self):
        intent, _ = detect_intent("what documents are required during admission", version="v1")
        self.assertEqual(intent, "documents_required")

    def test_18_intent_deadline(self):
        intent, _ = detect_intent("what is the last date to apply for admission", version="v1")
        self.assertEqual(intent, "admission_deadline")

    def test_19_intent_process(self):
        intent, _ = detect_intent("what is the admission process step by step", version="v1")
        self.assertEqual(intent, "admission_process")

    def test_20_intent_entrance_exam(self):
        intent, _ = detect_intent("tell me about lpunest entrance exam syllabus", version="v1")
        self.assertEqual(intent, "entrance_exam")

    def test_21_intent_placements(self):
        intent, _ = detect_intent("what is the highest placement package salary", version="v1")
        self.assertEqual(intent, "placements")

    def test_22_intent_campus_facilities(self):
        intent, _ = detect_intent("tell me about unimall and central library facilities", version="v1")
        self.assertEqual(intent, "campus_facilities")

    def test_23_intent_transport(self):
        intent, _ = detect_intent("is university bus transport available", version="v1")
        self.assertEqual(intent, "transport")

    def test_24_intent_refund_policy(self):
        intent, _ = detect_intent("what is the fee refund policy if I withdraw", version="v1")
        self.assertEqual(intent, "refund_policy")

    def test_25_intent_international(self):
        intent, _ = detect_intent("information for international foreign students visa", version="v1")
        self.assertEqual(intent, "international_students")

    def test_26_intent_lateral_entry(self):
        intent, _ = detect_intent("can diploma holders get lateral entry direct 2nd year", version="v1")
        self.assertEqual(intent, "lateral_entry")

    def test_27_intent_attendance(self):
        intent, _ = detect_intent("what are the 75% attendance rules at lpu", version="v1")
        self.assertEqual(intent, "attendance_rules")

    def test_28_intent_contact(self):
        intent, _ = detect_intent("what is the contact number and address of lpu", version="v1")
        self.assertEqual(intent, "contact")

    def test_29_intent_thanks(self):
        intent, _ = detect_intent("thank you so much", version="v1")
        self.assertEqual(intent, "thanks")

    def test_30_intent_goodbye(self):
        intent, _ = detect_intent("bye take care", version="v1")
        self.assertEqual(intent, "goodbye")

    def test_31_intent_reset(self):
        intent, _ = detect_intent("start over and reset chat", version="v1")
        self.assertEqual(intent, "reset")


class TestSlotsAndRobustness(unittest.TestCase):
    """Verifies entity extraction, Hinglish translation, and typos."""

    def test_32_slot_programme_extraction(self):
        slots = extract_slots("i want to study b.tech computer science")
        self.assertEqual(slots.get("programme"), "B.Tech CSE")

    def test_33_slot_category_extraction(self):
        slots = extract_slots("i belong to obc category")
        self.assertEqual(slots.get("category"), "OBC")

    def test_34_slot_percentage_extraction(self):
        slots = extract_slots("i scored 95% in 12th board")
        self.assertEqual(slots.get("percentage"), 95.0)

    def test_35_hinglish_normalization(self):
        cleaned = preprocess("btech cse ki fees kitni hai", version="v2")
        intent, _ = detect_intent(cleaned, version="v2")
        self.assertEqual(intent, "fees")

    def test_36_typo_correction(self):
        cleaned = preprocess("tell me about hosetl rooms", version="v2")
        intent, _ = detect_intent(cleaned, version="v2")
        self.assertEqual(intent, "hostel")


if __name__ == "__main__":
    unittest.main()
