# 🎓 LPU Helpdesk 3D – Complete Technical Architecture & System Blueprint
**Institution:** Lovely Professional University (LPU), Phagwara, Punjab  
**Discipline:** Symbolic Artificial Intelligence & Deterministic NLP Systems  
**Core Guarantee:** "ALWAYS ANSWER" (Zero Apology Messages)

---

## 1. High-Level Architecture Diagram (Component Map)

```
==================================================================================================
                                    CLIENT / BROWSER LAYER
==================================================================================================
     ┌─────────────────────────────────────────────────────────┐
     │ 3D Interactive Chat Interface (templates/index.html)    │
     │  • Three.js WebGL 3D Canvas (static/three_scene.js)     │
     │    - Particle Starfield (400 mobile / 1200 desktop)     │
     │    - Floating 3D Graduation Cap (Mortarboard + Halo)    │
     │    - Mouse Parallax Reactivity & 60 FPS VisibilityLoop  │
     │  • Glassmorphism Dialogue Panel (static/style.css)      │
     │  • Dynamic Chat Controller (static/chat.js)             │
     │    - Markdown Formatter, 3D Tilt Perspective Chips      │
     │    - Thumbs Up/Down Feedback Dispatcher                 │
     └────────────────────────────┬────────────────────────────┘
                                  │ JSON POST /chat, /feedback
                                  ▼
==================================================================================================
                              FLASK WEB CONTROLLER LAYER (app.py)
==================================================================================================
     ┌─────────────────────────────────────────────────────────┐
     │ app.py (Port Auto-Selection: 5005 / 5000)               │
     │  • Session State Initialization & UUID Assignment       │
     │  • Preprocessing Invocation                             │
     │  • Slot & Entity Extraction                             │
     │  • 6-Layer Pipeline Coordinator                         │
     │  • SQLite Interaction Logger (engine/logger.py)         │
     │  • Admin Analytics Endpoint (/admin/data)               │
     │  • Full CSV Interaction Audit Exporter (/admin/export)  │
     └────────────────────────────┬────────────────────────────┘
                                  │
                                  ▼
==================================================================================================
                      6-LAYER "ALWAYS ANSWER" SYMBOLIC PIPELINE (engine/pipeline.py)
==================================================================================================
 ┌─────────────────────────────────────────────────────────────────────────────────────────────┐
 │  LAYER 1: INTENT PRODUCTION RULES (engine/rules.py & engine/intents.py)                    │
 │   • 21 Defined University Intents (5+ Regex Patterns each with Empirical Weight Scoring)    │
 │   • Evaluates if Score >= MIN_SCORE (1.0) & Slot Completeness                              │
 │   • Retrieves exact verified facts from data/knowledge_base.json                           │
 │   • Confidence: HIGH                                                                       │
 └──────────────────────────────────────────────┬──────────────────────────────────────────────┘
                                                │ (If no L1 rule triggers)
                                                ▼
 ┌─────────────────────────────────────────────────────────────────────────────────────────────┐
 │  LAYER 2: FAQ MATCHER (engine/faq_matcher.py)                                               │
 │   • 160 Knowledge Base FAQ Entries (data/faq.json)                                         │
 │   • Pure Symbolic Keyword Overlap Scorer: Tokens (+1.0), Synonyms (+0.8), Title (+2.0)     │
 │   • Matches if Score >= FAQ_THRESHOLD (1.5 in v2, 2.0 in v1)                                │
 │   • Confidence: HIGH                                                                       │
 └──────────────────────────────────────────────┬──────────────────────────────────────────────┘
                                                │ (If score < threshold)
                                                ▼
 ┌─────────────────────────────────────────────────────────────────────────────────────────────┐
 │  LAYER 3: ENTITY ANSWER CARDS (engine/entities.py)                                          │
 │   • Detects Course Names, Hostels, LPUNEST, Phagwara, UniMall, Hospital, Library            │
 │   • Yields formatted multi-point Informational Entity Summary Card                         │
 │   • Confidence: HIGH                                                                       │
 └──────────────────────────────────────────────┬──────────────────────────────────────────────┘
                                                │ (If no entity recognized)
                                                ▼
 ┌─────────────────────────────────────────────────────────────────────────────────────────────┐
 │  LAYER 4: CONTEXT WORKING MEMORY (engine/context.py)                                        │
 │   • Interprets short/elliptical queries: "and for girls?", "how much?", "92%"              │
 │   • Inherits last_intent from session memory and binds new slot                            │
 │   • Confidence: MEDIUM                                                                     │
 └──────────────────────────────────────────────┬──────────────────────────────────────────────┘
                                                │ (If not an elliptical follow-up)
                                                ▼
 ┌─────────────────────────────────────────────────────────────────────────────────────────────┐
 │  LAYER 6: SMALL TALK & AMENITIES (data/smalltalk.json)                                      │
 │   • Handles greetings, "how are you", jokes, creator identity, abuse, general chitchat     │
 │   • Responds pleasantly and steers user back to admissions topics                          │
 │   • Confidence: LOW                                                                        │
 └──────────────────────────────────────────────┬──────────────────────────────────────────────┘
                                                │ (If out-of-scope or unhandled)
                                                ▼
 ┌─────────────────────────────────────────────────────────────────────────────────────────────┐
 │  LAYER 5: SMART GUIDED REPLY (Replaces All Apologies)                                       │
 │   • Positively displays closest FAQ candidates                                             │
 │   • Delivers direct Admissions Toll-Free Number, Phone, Email & Portal Link                │
 │   • Renders 4+ clickable quick-action navigation chips                                      │
 │   • Confidence: LOW (Strict Accuracy Tracker Flags this for Active Learning)               │
 └─────────────────────────────────────────────────────────────────────────────────────────────┘
                                  │
                                  ▼
==================================================================================================
                                    STORAGE & AUDITING LAYER
==================================================================================================
     ┌─────────────────────────────────────────────────────────┐
     │ engine/chat_logs.db (Embedded SQLite Database)          │
     │  • Table: logs (session_id, user_msg, cleaned_msg,      │
     │           intent, layer_used, score, confidence_level,  │
     │           slots_json, answered, bot_version, response)  │
     │  • Table: feedback (log_id, rating, comment, timestamp) │
     └─────────────────────────────────────────────────────────┘
```

---

## 2. Complete Module Map & Responsibilities

| File Path | Component | Responsibility |
| :--- | :--- | :--- |
| **`app.py`** | Web Controller | Defines Flask routes (`/`, `/chat`, `/reset`, `/feedback`, `/admin`, `/admin/data`, `/admin/export`), performs port auto-selection (5005 vs 5000), coordinates pipeline execution. |
| **`config.py`** | Global Settings | Stores `BOT_VERSION` (`v1` or `v2`), scoring thresholds (`MIN_SCORE`, `FAQ_THRESHOLD`), and file paths. |
| **`engine/preprocess.py`** | Text Normalizer | Lowercases, strips punctuation (keeps decimals and hyphens), applies Hinglish translation, replaces synonyms, and executes `difflib.get_close_matches` typo repair. |
| **`engine/intents.py`** | Intent Scorer | Contains 21 compiled regex banks with weighted point values. Returns top scoring intent or `'unknown'`. |
| **`engine/slots.py`** | Slot Extractor | Scans text using regex to extract `programme`, `category`, `hostel_type`, and `percentage`. |
| **`engine/context.py`** | Dialogue State | Manages in-memory session dictionaries storing `last_intent`, `pending_intent`, `slots`, and recent turns. |
| **`engine/rules.py`** | L1 Rule Engine | Readable IF-THEN expert system rules matching intents against declarative data in `knowledge_base.json`. |
| **`engine/faq_matcher.py`**| L2 FAQ Matcher | Pure Python symbolic keyword-overlap matcher scoring queries against 160 FAQ entries. |
| **`engine/entities.py`** | L3 Entity Cards | Detects entities (courses, exams, amenities) and formats rich informational summary cards. |
| **`engine/pipeline.py`** | 6-Layer Coordinator | Orchestrates the strict cascade (L1 $\rightarrow$ L2 $\rightarrow$ L3 $\rightarrow$ L4 $\rightarrow$ L6 $\rightarrow$ L5) enforcing the zero-apology contract. |
| **`engine/logger.py`** | SQLite Auditor | Thread-safe logging of every turn with hidden confidence tag (`high`, `medium`, `low`), layer used, and feedback ratings. |
| **`data/knowledge_base.json`** | Fact Repository | Structured JSON data on programmes, fees, hostel rooms, mess plans, scholarships, deadlines, placements, transport, and refund policies. |
| **`data/faq.json`** | 160 FAQ Database | 160 pre-indexed university FAQs with question titles, keywords, synonyms, and answers. |
| **`data/smalltalk.json`** | Conversational Cues | Canned pleasantries for greetings, jokes, creator identity, and polite deflections. |
| **`analytics/simulate_users.py`** | Stress Tester | Runs 42 conversational scenarios (48 turns) measuring strict accuracy across v1 and v2. |
| **`analytics/analyze_logs.py`** | Log Diagnostics | Computes strict answer rates, layer distributions, and failure keyword clusters. |
| **`analytics/rule_improver.py`**| Rule Inductor | Discovers missing keywords in low-confidence queries and suggests new rules for v2. |
| **`analytics/compare_versions.py`**| Benchmarking | Generates quantitative accuracy delta and saves `analytics/version_comparison.png`. |
| **`static/three_scene.js`** | 3D WebGL Canvas | Three.js particle starfield, floating 3D mortarboard cap, point light oscillation, mouse parallax, and tab visibility pause. |
| **`static/chat.js`** | Chat Client | Markdown formatting, typing indicator (3 bouncing dots), 3D perspective tilt on buttons, feedback submissions. |
| **`static/admin.js`** | Admin Portal | Chart.js bar chart (L1-L6 layers), doughnut chart (confidence levels), live polling, CSV export. |
| **`tests/test_engine.py`** | Unit Test Suite | 36 automated unit tests validating all 21 intents, slot filling, all 6 layers, and asserting zero apology messages. |

---

## 3. Detailed Data Flow Diagram (Turn Lifecycle)

```
User types: "what is the fee for btech cse?"
                           │
                           ▼
[1. PREPROCESSING (engine/preprocess.py)]
  • Lowercase: "what is the fee for btech cse?"
  • Strip punctuation: "what is the fee for btech cse"
  • Synonym Expansion: "btech cse" -> "b.tech computer science"
                           │
                           ▼
[2. ENTITY & SLOT EXTRACTION (engine/slots.py)]
  • Regex matches "btech cse" -> extracted_slots = {"programme": "B.Tech CSE"}
                           │
                           ▼
[3. INTENT DETECTION (engine/intents.py)]
  • Matches r"\b(fees?|tuition|cost)\b" -> Weight: 2.5
  • detected_intent = "fees", score = 2.5
                           │
                           ▼
[4. 6-LAYER PIPELINE CASCADE (engine/pipeline.py)]
  • Tests Layer 1 (engine/rules.py):
    - Condition: detected_intent == "fees" AND "programme" in slots
    - Action: Look up "B.Tech CSE" in data/knowledge_base.json
    - Result: Rs 2,40,000/year, 4 Years duration, 1200 seats, scholarship note.
    - Status: LAYER 1 MATCHED! (Layer = "L1_INTENT_RULES", Confidence = "high")
                           │
                           ▼
[5. AUDITING & PERSISTENCE (engine/logger.py)]
  • Inserts into chat_logs.db:
    (session_id, user_msg, cleaned_msg, intent='fees', layer='L1_INTENT_RULES',
     score=2.5, confidence='high', slots_json='{"programme": "B.Tech CSE"}', answered=1)
                           │
                           ▼
[6. CLIENT RENDERING (static/chat.js)]
  • Formats bold text and bullet points into HTML
  • Attaches Quick-Reply Action Chips: ["Check Eligibility", "Hostel Fees", "Scholarship Slabs"]
  • Attaches Thumbs Up/Down feedback buttons linked to log_id
```

---

## 4. The 21 University Intents & Pattern Coverage

| # | Intent Name | Target Domain | Sample Trigger Queries |
| :-: | :--- | :--- | :--- |
| **1** | `greeting` | University welcome | "hi", "hello", "good morning", "namaste" |
| **2** | `programmes_offered` | Course catalog | "which courses are offered", "list of programmes", "what can I study" |
| **3** | `eligibility` | Academic cutoffs | "eligibility criteria for bca", "minimum percentage needed", "am I eligible" |
| **4** | `fees` | Tuition & charges | "what are the fees", "cost of btech cse", "kharcha kitna hai" |
| **5** | `hostel` | Residential facilities | "hostel rooms and mess", "boys hostel charges", "ac room cost" |
| **6** | `scholarships` | Financial assistance | "how to get scholarship", "fee waiver slabs", "sports scholarship" |
| **7** | `documents_required`| Verification papers | "documents required during admission", "list of papers to bring" |
| **8** | `admission_deadline`| Session schedules | "last date to apply", "admission deadline 2026", "kab tak last date" |
| **9** | `admission_process` | Step-by-step procedure| "how to apply", "admission procedure", "admission kaise le dakhila" |
| **10**| `entrance_exam` | LPUNEST Test | "lpunest entrance exam", "test syllabus", "slot booking" |
| **11**| `placements` | Salary & recruiters | "highest placement package", "average salary cse", "top recruiters" |
| **12**| `campus_facilities` | 600-acre infrastructure| "unimall shopping", "central library books", "sports indoor arena" |
| **13**| `transport` | Bus connectivity | "bus transport facility", "day scholar bus pass", "commuting routes" |
| **14**| `refund_policy` | UGC cancellation rules | "fee refund policy if I withdraw", "money back rules", "seat cancellation" |
| **15**| `international_students`| Foreign & NRI desk | "international student admissions", "visa support", "nri quota" |
| **16**| `lateral_entry` | Direct 2nd year entry | "lateral entry for diploma holders", "direct 3rd semester admission" |
| **17**| `attendance_rules` | Academic compliance | "75% attendance rules", "medical relaxation", "attendance shortage" |
| **18**| `contact` | Phone, email, address | "contact phone number", "where is lpu located", "campus address" |
| **19**| `thanks` | User gratitude | "thank you so much", "thanks a lot", "very helpful" |
| **20**| `goodbye` | Conversation closing | "bye take care", "see you later", "exit" |
| **21**| `reset` | Working memory clear | "start over", "reset chat", "new conversation" |

---

## 5. Quantitative Version Comparison (v1 vs v2 Benchmark)

The system includes automated benchmark tooling (`analytics/simulate_users.py`) evaluating 42 conversational scenarios (48 turns):

| Evaluation Dimension | Version 1 (Baseline Rules) | Version 2 (Enhanced with Active Learning) | Net Improvement |
| :--- | :---: | :---: | :---: |
| **Total Conversational Turns** | 48 | 48 | — |
| **High / Medium Confidence Matches** | 38 | 42 | **+4 turns** |
| **Low Confidence (Guided Invocations)**| 10 | 6 | **-4 turns** |
| **Strict Answer Rate** | **79.2%** | **87.5%** | **+8.3% accuracy gain** |
| **User-Facing Always-Answer Rate** | **100.0%** | **100.0%** | **Zero Apology Messages** |
| **Typo Repair (`difflib`)** | Disabled | Active | Full automatic repair |
| **Hinglish Token Translation** | Limited | Comprehensive | Full translation |
| **FAQ Matcher Coverage** | High threshold | Synonym-enhanced | Instant L2 resolution |
