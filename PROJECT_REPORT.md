# 📄 PROJECT REPORT: LPU Helpdesk 3D
## Rule-Based College Enquiry & Admission Chatbot
**Domain:** Symbolic Artificial Intelligence & Deterministic Natural Language Processing  
**Target Institution:** Lovely Professional University (LPU), Phagwara, Punjab  
**Author / Developer:** Full-Stack & AI Engineering Team  

---

## 1. Problem Statement & Motivation

Prospective students and guardians visiting university web portals frequently struggle to find direct answers regarding:
- Exact annual and semester fee structures.
- Programme-specific eligibility criteria and minimum percentage cutoffs.
- LPUNEST entrance examination dates, syllabus, and slot booking.
- Residential hostel room categories (AC / Non-AC) and mess charges.
- Available scholarship slabs based on 10+2 marks, JEE, or sports achievements.
- Step-by-step application instructions and mandatory verification documents.

While Generative AI and Large Language Models (LLMs) have gained popularity, they present critical drawbacks in institutional administration:
1. **Hallucination Risk:** Generative models often fabricate dates, percentages, or fee amounts.
2. **High Latency & Cloud Costs:** Cloud-hosted LLMs introduce API subscription fees, privacy concerns, and network latency.
3. **Lack of Explainability:** Deep neural networks operate as black boxes, making auditing and regulatory compliance difficult.

### Objective
To build a **100% deterministic, offline-friendly, rule-based conversational agent** combining:
- A Symbolic / Rule-Based NLP engine with weighted pattern recognition.
- Multi-turn dialogue state tracking and slot filling.
- Declarative Knowledge Base extraction from verified JSON data.
- An interactive WebGL 3D glassmorphic user interface.
- Complete audit logging and an administrative analytics portal.

---

## 2. ASCII Architecture Diagram

```
+-----------------------------------------------------------------------------------+
|                                  USER LAYER                                       |
|  +----------------------------------+       +----------------------------------+  |
|  |     3D Glassmorphic Chat UI      |       |    Admin Analytics Dashboard     |  |
|  | (Three.js WebGL / Poppins Fonts) |       | (Chart.js / Real-Time Audit KPI) |  |
|  +-----------------+----------------+       +-----------------+----------------+  |
+--------------------|------------------------------------------|-------------------+
                     | HTTP POST /chat                          | HTTP GET /admin
                     v                                          v
+-----------------------------------------------------------------------------------+
|                             FLASK WEB CONTROLLER (app.py)                         |
|   • Session State Management       • Fallback & Error Routing     • CSV Exporter  |
+--------------------+--------------------------------------------------------------+
                     |
                     v
+-----------------------------------------------------------------------------------+
|                               NLP PIPELINE (engine/)                              |
|                                                                                   |
|  1. PREPROCESSING (preprocess.py)                                                 |
|     [Raw Text] --> Lowercase --> Strip Punctuation --> Hinglish Normalize        |
|                --> Canonical Synonyms --> difflib Typo Correction                 |
|                                                                                   |
|  2. ENTITY & SLOT EXTRACTION (slots.py)                                           |
|     Extracts: { programme, category, hostel_type, percentage }                     |
|                                                                                   |
|  3. INTENT DETECTION (intents.py)                                                 |
|     Evaluates 16 Intent Patterns (Regex + Weights)                                |
|     Score = Sum(Weights); Select Max; IF Score < MIN_SCORE --> Fallback           |
|                                                                                   |
|  4. DIALOGUE STATE TRACKING (context.py)                                          |
|     Maintains: { slots, last_intent, pending_intent, conversation_history }       |
|                                                                                   |
|  5. IF-THEN PRODUCTION RULE ENGINE (rules.py)                                     |
|     Evaluates declarative rules against Knowledge Base (knowledge_base.json)       |
|     Fulfills slots, resolves follow-ups, generates answers + quick-reply chips    |
+--------------------+--------------------------------------------------------------+
                     |
                     v
+-----------------------------------------------------------------------------------+
|                              PERSISTENCE & AUDITING                               |
|   • SQLite Database (chat_logs.db)  <--- Logs every turn, score, intent & slots   |
|   • Student Feedback (Thumbs Up / Down Rating linked to Log ID)                   |
|   • Knowledge Base (data/knowledge_base.json) & Synonym Maps (v1 / v2)           |
+--------------------+--------------------------------------------------------------+
                     |
                     v
+-----------------------------------------------------------------------------------+
|                            ANALYTICS & CONTINUOUS LEARNING                        |
|   • simulate_users.py  (28 Scripted Conversations / 32 Turns)                     |
|   • analyze_logs.py    (Answer Rate, Intent Distribution & Failure Clusters)      |
|   • rule_improver.py   (Human-in-the-Loop Pattern Discovery from Fallback Logs)    |
|   • compare_versions.py(v1 vs v2 Benchmark & Matplotlib Chart Generation)         |
+-----------------------------------------------------------------------------------+
```

---

## 3. Methodology & System Components

### 3.1 Text Normalization Pipeline (`engine/preprocess.py`)
Incoming student inputs are cleaned using a four-stage deterministic pipeline:
1. **Case Normalization:** Converts string to lower case to eliminate typographic variance.
2. **Symbol Stripping:** Preserves decimal points and hyphens (vital for `B.Tech`, `10+2`, and percentages) while eliminating question marks, commas, and emojis.
3. **Hinglish Normalization:** Colloquial Indian words are mapped to canonical English equivalents (e.g., `kitni` ➔ `how much`, `kharcha` ➔ `fees`, `kahan` ➔ `where`, `dakhila` ➔ `admission`).
4. **Typo Correction with difflib:** Uses `difflib.get_close_matches` with a cutoff ratio of `0.78` against the canonical academic lexicon (`fees`, `hostel`, `scholarship`, `eligibility`).

### 3.2 Weighted Intent Classification (`engine/intents.py`)
Each of the 16 target intents possesses a bank of regular expression patterns assigned empirical weights (ranging from `1.5` to `3.5`).
- The intent detection function accumulates match weights for each intent.
- If the top accumulated score is below `MIN_SCORE = 1.0`, the turn is classified as `fallback` with confidence `0.0`.

### 3.3 Slot-Filling and Context Memory (`engine/slots.py` & `engine/context.py`)
- Regex extractors identify academic programmes (e.g. `B.Tech CSE`, `BCA`, `MBA`), categories (`General`, `OBC`, `SC`, `ST`), accommodation types (`boys`, `girls`), and percentage values.
- Dialogue state is maintained per `session_id`. If an intent requires an entity that was not supplied (e.g. asking for fees without specifying a course), the rule engine returns a clarification prompt and sets `pending_intent = 'fees'`.
- Elliptical follow-up questions (e.g. asking *"what about MBA?"* after viewing BCA fees) inherit the previous intent (`fees`) and apply it to the new slot.

### 3.4 Expert System Production Rules (`engine/rules.py`)
Production rules represent human reasoning in declarative format:
```
RULE fees_with_slot:
  IF detected_intent == "fees" AND "programme" in slots
  THEN retrieve programme fee from Knowledge Base AND return with scholarship note

RULE fees_missing_slot:
  IF detected_intent == "fees" AND "programme" NOT in slots
  THEN prompt user for programme AND provide quick-reply chips AND set pending_intent = "fees"
```

---

## 4. Empirical Evaluation & Version Benchmark (v1 vs v2)

The system was evaluated against a standard benchmark suite of 28 realistic student interaction scenarios consisting of 32 conversational turns:

| Metric | Version 1 (Baseline) | Version 2 (Enhanced with Feedback Loop) | Net Gain |
| :--- | :---: | :---: | :---: |
| **Total Test Queries** | 32 | 32 | - |
| **Correctly Answered** | 26 | 32 | +6 |
| **Unanswered (Fallback)** | 6 | 0 | -6 |
| **Answer Rate (%)** | **81.2%** | **100.0%** | **+18.8%** |
| **Hinglish Phrase Handling** | Limited | Comprehensive | Yes |
| **Typo Repair (`difflib`)** | Disabled | Active | Yes |
| **Multi-Turn Slot Retention** | Yes | Yes | Yes |

### Visual Benchmark Comparison
![Version Comparison Chart](./static/images/version_comparison.png)

### User Interface & Dashboard Previews
| 3D Glassmorphic Chatbot UI | Administrative Analytics Dashboard |
| :---: | :---: |
| ![Chat UI](./static/images/chat_page_screenshot.png) | ![Admin Dashboard](./static/images/admin_page_screenshot.png) |

---

## 5. System Limitations

1. **Out-of-Vocabulary Complex Semantics:** Highly convoluted or poetic multi-clause sentences that do not contain university keywords will trigger fallback.
2. **Fixed Slot Taxonomy:** Slots are currently limited to four predefined categories (`programme`, `category`, `hostel_type`, `percentage`).
3. **Session Volatility:** In-memory context storage resides in RAM and is reset when the Flask process restarts (production deployments would use Redis).

---

## 6. Future Scope

1. **Multilingual Speech Interface:** Adding Web Speech API integration for spoken English, Hindi, and Punjabi voice enquiries.
2. **Automated WhatsApp / Telegram Gateway:** Packaging the Flask `/chat` endpoint into an official Twilio / Meta WhatsApp webhook.
3. **Personalized Admissions Portal Integration:** Connecting the SQLite logger to LPU's ERP (University Management System) to allow enrolled students to retrieve personalized fee receipts and exam hall tickets.
