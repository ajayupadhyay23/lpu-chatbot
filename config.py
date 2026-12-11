"""
Configuration file for LPU Helpdesk 3D Chatbot.
Controls the active bot version, score thresholds, layer configs, and server ports.
"""
import os

# Active version: 'v1' (baseline rule-set) or 'v2' (enhanced with log-driven rules & synonyms)
BOT_VERSION = os.environ.get("BOT_VERSION", "v1")

# Intent detection confidence threshold.
# Pattern matches sum weighted points; if max score < MIN_SCORE, L1 yields to L2/L3.
MIN_SCORE = 1.0

# FAQ Matcher threshold (hand-written weighted keyword overlap score)
# In v1, a slightly stricter threshold is used; in v2, synonym-expanded matching lowers it.
FAQ_THRESHOLD_V1 = 2.0
FAQ_THRESHOLD_V2 = 1.5

# Server configuration
# Default port: Attempts 5000 first. If occupied (e.g. by macOS AirPlay Receiver), auto-selects 5005.
PREFERRED_PORT = int(os.environ.get("PORT", 5000))
FALLBACK_PORT = 5005

# File paths
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.environ.get(
    "CHATBOT_DB_PATH",
    "/tmp/lpu_chatbot_chat_logs.db" if os.environ.get("VERCEL") else os.path.join(BASE_DIR, "engine", "chat_logs.db")
)
DATA_DIR = os.path.join(BASE_DIR, "data")
KB_PATH = os.path.join(DATA_DIR, "knowledge_base.json")
FAQ_PATH = os.path.join(DATA_DIR, "faq.json")
SMALLTALK_PATH = os.path.join(DATA_DIR, "smalltalk.json")
SYNONYMS_V1_PATH = os.path.join(DATA_DIR, "synonyms.json")
SYNONYMS_V2_PATH = os.path.join(DATA_DIR, "synonyms_v2.json")
