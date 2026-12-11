# 🎓 LPU Helpdesk 3D – Rule-Based College Enquiry & Admission Chatbot
## Symbolic Artificial Intelligence & Deterministic NLP Architecture

A complete, production-grade Artificial Intelligence capstone project demonstrating **Symbolic / Rule-Based NLP, Expert Systems, and Deterministic Knowledge Retrieval** for **Lovely Professional University (LPU), Phagwara, Punjab**.

> **CORE PRINCIPLE: "ALWAYS ANSWER"**  
> The student user **NEVER** sees apology messages like *"I'm sorry, I could not understand your query"* or *"please rephrase"*. Every input receives an informative, verified, and relevant response through a deterministic **6-Layer Fallback Cascade**.

---

## 🌟 The 6-Layer Architecture Pipeline (`engine/pipeline.py`)

When any message is sent to the chatbot, it traverses six layers sequentially until an answer is produced:

```
  [User Message]
        │
        ▼
┌─────────────────────────────────────────────────────────────┐
│ L1. INTENT PRODUCTION RULES (engine/rules.py)                │
│     • 21 Intents with weighted regex scoring & slot-filling │
│     • Yields verified facts directly from Knowledge Base    │
└──────────────────────────────┬──────────────────────────────┘
                               │ (If no L1 match)
                               ▼
┌─────────────────────────────────────────────────────────────┐
│ L2. FAQ MATCHER (engine/faq_matcher.py)                     │
│     • 160+ Knowledge Base FAQs in data/faq.json             │
│     • Symbolic weighted keyword-overlap scoring (No ML)     │
└──────────────────────────────┬──────────────────────────────┘
                               │ (If score < FAQ_THRESHOLD)
                               ▼
┌─────────────────────────────────────────────────────────────┐
│ L3. ENTITY ANSWER CARDS (engine/entities.py)                │
│     • Scans for courses, hostels, LPUNEST, campus landmarks │
│     • Renders structured fact cards for the entity          │
└──────────────────────────────┬──────────────────────────────┘
                               │ (If no entity detected)
                               ▼
┌─────────────────────────────────────────────────────────────┐
│ L4. CONTEXT WORKING MEMORY (engine/context.py)              │
│     • Interprets short/elliptical messages ("and girls?")   │
│     • Inherits last_intent & applies cumulative slots       │
└──────────────────────────────┬──────────────────────────────┘
                               │ (If not elliptical)
                               ▼
┌─────────────────────────────────────────────────────────────┐
│ L6. SMALL TALK & AMENITIES (data/smalltalk.json)            │
│     • Greetings, jokes, identity, abuse & pleasantries      │
│     • Friendly response that steers back to admissions      │
└──────────────────────────────┬──────────────────────────────┘
                               │ (If out-of-scope)
                               ▼
┌─────────────────────────────────────────────────────────────┐
│ L5. SMART GUIDED REPLY (Positive Guidance)                  │
│     • Synthesizes closest FAQ matches positively            │
│     • Presents 4+ interactive quick-action chips            │
│     • Delivers verified Admissions Helpline & Email         │
└─────────────────────────────────────────────────────────────┘
```

---

## 📊 Confidence Scoring & Evaluation Model

Each reply carries a hidden internal confidence tag logged to SQLite:
- **`high`**: Resolved via L1 (Rules), L2 (FAQ Matcher), or L3 (Entity Cards).
- **`medium`**: Resolved via L4 (Context Memory & Working State).
- **`low`**: Resolved via L5 (Smart Guided Reply) or L6 (Smalltalk).

$$\text{Strict Answer Rate} = \frac{\text{High} + \text{Medium}}{\text{Total Queries}} \times 100$$
$$\text{User-Facing Answer Rate} = 100.0\% \quad (\text{Zero Apology Messages})$$

---

## 📁 Repository Structure

```
lpu_chatbot/
├── app.py                 # Flask web controller & API routes (/, /chat, /admin, etc.)
├── config.py              # Versioning ('v1'/'v2'), thresholds, and server ports
├── MISSING_DATA.md        # Explicit disclosure of sample data fields
├── engine/
│   ├── preprocess.py      # Lowercase, punctuation, synonyms, difflib, Hinglish map
│   ├── intents.py         # 21 intents with 5+ weighted regex patterns each
│   ├── slots.py           # Entity slot extractors (programme, category, hostel, marks)
│   ├── context.py         # Per-session working memory & dialogue state tracking
│   ├── rules.py           # L1 readable IF-THEN production rules
│   ├── faq_matcher.py     # L2 symbolic keyword-overlap matcher
│   ├── entities.py        # L3 entity detection & summary cards
│   ├── pipeline.py        # 6-layer orchestration cascade
│   └── logger.py          # SQLite logging with layer & confidence tracking
├── data/
│   ├── knowledge_base.json # Declarative university facts (10+ courses, hostels, etc.)
│   ├── faq.json           # 160+ comprehensive FAQ entries with keywords & synonyms
│   ├── smalltalk.json     # Greetings, jokes, identity, and pleasantries
│   ├── synonyms.json      # Baseline v1 synonym mappings
│   └── synonyms_v2.json   # Enhanced v2 synonyms, typos, and Hinglish vocabulary
├── analytics/
│   ├── simulate_users.py  # 42-scenario automated simulation engine (48 turns)
│   ├── analyze_logs.py    # Log diagnostics, layer distribution & failure clustering
│   ├── rule_improver.py   # Active learning pattern suggester from low-confidence logs
│   └── compare_versions.py# v1 vs v2 accuracy comparison & Matplotlib chart exporter
├── static/
│   ├── style.css          # Glassmorphic dark neon UI stylesheet
│   ├── chat.js            # Client chat interactions & feedback submission
│   ├── three_scene.js     # Three.js 3D particle starfield & graduation cap scene
│   └── admin.js           # Admin portal Chart.js rendering & polling
├── templates/
│   ├── index.html         # Main 3D conversational interface
│   └── admin.html         # Administrative analytics dashboard
├── tests/
│   └── test_engine.py     # 36 automated unit tests (unittest suite)
├── requirements.txt       # Python dependencies (Flask, pandas, matplotlib)
├── README.md              # Documentation, viva Q&A, and run instructions
└── PROJECT_REPORT.md      # Academic report with architecture diagrams & results
```

---

## 🚀 How to Run the Application

### 1. Environment Setup
```bash
cd /Users/ajay/Documents/mishraji/lpu_chatbot
pip install -r requirements.txt
```

### 2. Start the Server
```bash
python app.py
```

The application automatically verifies port availability. On macOS, Apple reserves port 5000 for AirPlay Receiver; the app will launch on port **5005** (or port 5000 if AirPlay is toggled off):
- **3D Chat Interface:** [http://localhost:5005](http://localhost:5005)
- **Admin Analytics Dashboard:** [http://localhost:5005/admin](http://localhost:5005/admin)

---

## 🧪 Testing, Simulation & Version Benchmarking

### 1. Run Unit Tests (36 Cases)
```bash
python -m unittest tests/test_engine.py
# Ran 36 tests ... OK
```
*Includes tests asserting that NO response contains apology messages across 30 random/odd queries.*

### 2. Run the 42-Scenario Simulation Benchmark
```bash
python analytics/simulate_users.py v1   # Evaluates v1 baseline rules
python analytics/analyze_logs.py v1     # Clusters unhandled queries
python analytics/rule_improver.py       # Identifies missing tokens (feee, hosetl, dakhila)
python analytics/simulate_users.py v2   # Evaluates v2 enhanced rules
python analytics/compare_versions.py    # Generates version_comparison.png
```

| Metric | Version 1 (Baseline) | Version 2 (Enhanced) | Gain |
| :--- | :---: | :---: | :---: |
| **Total Conversational Turns** | 48 | 48 | — |
| **High/Medium Confidence** | 38 | 42 | **+4** |
| **Low Confidence (Guided)** | 10 | 6 | **-4** |
| **Strict Answer Rate** | **79.2%** | **87.5%** | **+8.3%** |
| **Always-Answer Rate** | **100.0%** | **100.0%** | **Zero Apology Messages** |

---

## 📸 System Visual Gallery

| 3D Conversational Interface | Administrative Analytics Portal |
| :---: | :---: |
| ![Chat UI](./static/images/chat_page_screenshot.png) | ![Admin Dashboard](./static/images/admin_page_screenshot.png) |

| Empirical Version Benchmark (v1 vs v2) |
| :---: |
| ![Accuracy Chart](./static/images/version_comparison.png) |

---

## 🎓 Viva Voce Q&A Reference (Top 10 Questions)

### Q1: What makes this chatbot "Symbolic / Rule-Based NLP" rather than Machine Learning?
**Answer:** It does not use neural weights, embeddings, or black-box LLM APIs. Every intent detection uses compiled Regular Expressions with weighted scoring; every fact retrieval uses declarative JSON lookups; and every conversational flow is governed by explicit, human-readable IF-THEN production rules in `engine/rules.py`.

### Q2: How does the system satisfy the "ALWAYS ANSWER" behavior?
**Answer:** Through the 6-layer pipeline in `engine/pipeline.py`. If a query misses L1 intent rules, it tests L2 (160+ FAQs via keyword overlap), then L3 (Entity Cards), then L4 (Context Memory), then L6 (Smalltalk). If completely unrecognizable, L5 delivers a Smart Guided Reply with the closest relevant facts and admissions helpline contacts—never an apology.

### Q3: How is the FAQ Matcher implemented without ML libraries?
**Answer:** In `engine/faq_matcher.py`, user tokens are matched against pre-indexed keywords (+1.0 point), synonyms (+0.8 point), and exact multi-word question titles (+2.0 points). If the accumulated score meets `FAQ_THRESHOLD`, the answer is returned directly with high confidence.

### Q4: How does Slot Filling work when a user asks an incomplete question?
**Answer:** In `engine/rules.py`, if a student asks *"what are the fees?"*, the intent is recognized as `fees`, but the `programme` slot is missing. The rule sets `pending_intent = 'fees'` and responds *"For which programme would you like to know the fee structure?"* with course buttons. When the user replies *"BCA"*, the pending intent resumes and outputs the fee for BCA.

### Q5: How does Dialogue State Tracking (DST) maintain conversation context?
**Answer:** `engine/context.py` maintains an in-memory session store retaining `last_intent`, cumulative `slots`, and recent turns. When a user asks *"fees for BCA"* followed by *"what about MBA?"* and *"and for girls?"*, L4 inherits the previous intent and applies the new slot.

### Q6: How does the system correct typographical errors?
**Answer:** `engine/preprocess.py` uses Python's `difflib.get_close_matches` with a 0.78 cutoff against the canonical academic lexicon (`fees`, `hostel`, `scholarship`, `eligibility`). Misspellings like `hosetl` or `feee` are repaired before intent classification.

### Q7: How are Hinglish phrases handled?
**Answer:** `engine/preprocess.py` maintains an explicit vocabulary map (`kitni` ➔ `how much`, `kharcha` ➔ `fees`, `dakhila` ➔ `admission`, `kahan` ➔ `where`, `kamra` ➔ `hostel`). In v2, this translates vernacular inputs to canonical terms before regex evaluation.

### Q8: What database is used and what is logged?
**Answer:** SQLite (`chat_logs.db`). Every turn records `session_id`, `timestamp`, `user_message`, `cleaned_message`, `detected_intent`, `layer_used` (L1–L6), `score`, `confidence_level` ('high', 'medium', 'low'), `slots_json`, `bot_version`, and `response`.

### Q9: How does the admin dashboard assist in continuous system improvement?
**Answer:** The dashboard at `/admin` displays the Strict Answer Rate (High/Medium confidence), visualizes layer distribution with Chart.js, and isolates Low-Confidence queries in an inspection table so developers can add new rules via `rule_improver.py`.

### Q10: How does Three.js integrate with the frontend?
**Answer:** `static/three_scene.js` initializes a WebGL canvas behind the translucent glassmorphism interface. It renders a floating 3D mortarboard cap, an animated particle starfield, and dynamic point lights that react to mouse parallax while pausing rendering when the tab is hidden (`document.hidden`).

## Vercel deployment notes

This Flask app can be imported directly by Vercel from `app.py`; no custom build command is required. Connect the GitHub repository to Vercel or deploy it with the Vercel CLI.

On Vercel, SQLite uses `/tmp/lpu_chatbot_chat_logs.db` so requests can write logs and applications in the function environment. Vercel function storage is temporary and may be isolated per instance, so chat history, feedback, and submitted application records are not durable. Use a hosted database before relying on this app for real admissions submissions. The bundled knowledge base also labels some figures as sample data; review `MISSING_DATA.md` before using responses publicly.

Set a strong `ADMIN_PASSWORD` environment variable in Vercel before deployment. The `/admin`, `/admin/data`, and `/admin/export` routes require HTTP Basic Authentication; without the variable they return `503` on Vercel. Use a hosted database before collecting real applicant data because SQLite records on Vercel are temporary.
