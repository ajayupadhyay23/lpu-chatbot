"""
engine/logger.py
================
SQLite Auditing, Interaction Logging, and Feedback Persistence.

Viva Explanation:
This module logs every turn with:
- `session_id`, `timestamp`, `user_message`, `cleaned_message`
- `detected_intent`, `layer_used` (L1 to L6), `score`, `confidence_level` ('high', 'medium', 'low')
- `slots_json`, `bot_version`, `response`, `feedback`

Strict Answer Rate = (high + medium) / total * 100
"""

import sqlite3
import json
import csv
import io
from datetime import datetime
from config import DB_PATH, BOT_VERSION


def get_db_connection():
    """Create and return a thread-safe SQLite connection with dictionary cursor."""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    """Initializes tables if they do not exist, ensuring all new layer & confidence columns exist."""
    conn = get_db_connection()
    c = conn.cursor()
    c.execute('''
        CREATE TABLE IF NOT EXISTS logs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            session_id TEXT,
            timestamp TEXT,
            user_message TEXT,
            cleaned_message TEXT,
            detected_intent TEXT,
            layer_used TEXT,
            score REAL,
            confidence_level TEXT,
            slots_json TEXT,
            answered INTEGER,
            bot_version TEXT,
            response TEXT
        )
    ''')
    c.execute('''
        CREATE TABLE IF NOT EXISTS feedback (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            log_id INTEGER,
            rating TEXT,
            comment TEXT,
            timestamp TEXT,
            FOREIGN KEY(log_id) REFERENCES logs(id)
        )
    ''')
    c.execute('''
        CREATE TABLE IF NOT EXISTS online_applications (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            app_number TEXT UNIQUE,
            name TEXT,
            email TEXT,
            phone TEXT,
            programme TEXT,
            category TEXT,
            percentage REAL,
            hostel_preference TEXT,
            scholarship_awarded TEXT,
            timestamp TEXT
        )
    ''')
    conn.commit()
    conn.close()


def log_turn(session_id: str,
             user_message: str,
             cleaned_message: str,
             detected_intent: str,
             layer_used: str,
             score: float,
             confidence_level: str,
             slots: dict,
             answered: int,
             bot_version: str,
             response: str) -> int:
    """Inserts a turn into the logs table and returns the generated row id."""
    conn = get_db_connection()
    c = conn.cursor()
    c.execute('''
        INSERT INTO logs (
            session_id, timestamp, user_message, cleaned_message,
            detected_intent, layer_used, score, confidence_level,
            slots_json, answered, bot_version, response
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    ''', (
        session_id,
        datetime.utcnow().isoformat(),
        user_message,
        cleaned_message,
        detected_intent,
        layer_used,
        round(score, 2),
        confidence_level,
        json.dumps(slots or {}),
        answered,
        bot_version,
        response
    ))
    conn.commit()
    log_id = c.lastrowid
    conn.close()
    return log_id


def log_feedback(log_id: int, rating: str, comment: str = "") -> bool:
    """Store thumbs up / down feedback."""
    conn = get_db_connection()
    c = conn.cursor()
    c.execute('''
        INSERT INTO feedback (log_id, rating, comment, timestamp)
        VALUES (?, ?, ?, ?)
    ''', (log_id, rating, comment, datetime.utcnow().isoformat()))
    conn.commit()
    conn.close()
    return True


def save_online_application(app_number: str,
                            name: str,
                            email: str,
                            phone: str,
                            programme: str,
                            category: str,
                            percentage: float,
                            hostel_preference: str,
                            scholarship_awarded: str) -> bool:
    """Persists student online admission form into SQLite."""
    conn = get_db_connection()
    c = conn.cursor()
    c.execute('''
        INSERT INTO online_applications (
            app_number, name, email, phone, programme,
            category, percentage, hostel_preference,
            scholarship_awarded, timestamp
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    ''', (
        app_number, name, email, phone, programme,
        category, percentage, hostel_preference,
        scholarship_awarded, datetime.utcnow().isoformat()
    ))
    conn.commit()
    conn.close()
    return True


def get_online_applications():
    """Retrieves all submitted student online forms."""
    conn = get_db_connection()
    c = conn.cursor()
    c.execute('SELECT * FROM online_applications ORDER BY id DESC LIMIT 50')
    rows = [dict(r) for r in c.fetchall()]
    conn.close()
    return rows


def get_analytics_summary():
    """Computes comprehensive dashboard metrics for the Admin UI."""
    conn = get_db_connection()
    c = conn.cursor()

    # Total queries
    c.execute('SELECT COUNT(*) FROM logs')
    total_chats = c.fetchone()[0]

    # Strict Answer Count: high or medium confidence
    c.execute("SELECT COUNT(*) FROM logs WHERE confidence_level IN ('high', 'medium')")
    strict_answered = c.fetchone()[0]
    strict_answer_rate = round((strict_answered / total_chats * 100), 1) if total_chats > 0 else 0.0

    # Confidence breakdown
    c.execute('SELECT confidence_level, COUNT(*) as cnt FROM logs GROUP BY confidence_level')
    conf_stats = {r["confidence_level"]: r["cnt"] for r in c.fetchall()}

    # Layer breakdown
    c.execute('SELECT layer_used, COUNT(*) as cnt FROM logs GROUP BY layer_used')
    layer_stats = {r["layer_used"]: r["cnt"] for r in c.fetchall()}

    # Top intents
    c.execute('''
        SELECT detected_intent, COUNT(*) as cnt
        FROM logs
        WHERE detected_intent NOT IN ('guided_reply', 'unknown')
        GROUP BY detected_intent
        ORDER BY cnt DESC
        LIMIT 7
    ''')
    top_intents = [{"intent": r["detected_intent"], "count": r["cnt"]} for r in c.fetchall()]

    # Low-confidence queries (the list to improve)
    c.execute('''
        SELECT id, user_message, cleaned_message, layer_used, bot_version, timestamp
        FROM logs
        WHERE confidence_level = 'low'
        ORDER BY id DESC
        LIMIT 25
    ''')
    low_confidence_queries = [dict(r) for r in c.fetchall()]

    # Feedback breakdown
    c.execute('SELECT rating, COUNT(*) as cnt FROM feedback GROUP BY rating')
    feedback_stats = {r["rating"]: r["cnt"] for r in c.fetchall()}

    # Version comparison (v1 vs v2)
    c.execute('''
        SELECT bot_version,
               COUNT(*) as total,
               SUM(CASE WHEN confidence_level IN ('high', 'medium') THEN 1 ELSE 0 END) as strict_ans
        FROM logs
        GROUP BY bot_version
    ''')
    version_stats = []
    for r in c.fetchall():
        tot = r["total"]
        ans = r["strict_ans"] or 0
        rate = round((ans / tot * 100), 1) if tot > 0 else 0.0
        version_stats.append({
            "version": r["bot_version"],
            "total": tot,
            "answered": ans,
            "rate": rate
        })

    # Online applications
    c.execute('SELECT COUNT(*) FROM online_applications')
    total_applications = c.fetchone()[0]

    c.execute('SELECT * FROM online_applications ORDER BY id DESC LIMIT 15')
    recent_applications = [dict(r) for r in c.fetchall()]

    conn.close()
    return {
        "total_chats": total_chats,
        "strict_answered": strict_answered,
        "strict_answer_rate": strict_answer_rate,
        "active_version": BOT_VERSION,
        "confidence_stats": conf_stats,
        "layer_stats": layer_stats,
        "top_intents": top_intents,
        "low_confidence_queries": low_confidence_queries,
        "feedback": feedback_stats,
        "version_stats": version_stats,
        "total_applications": total_applications,
        "recent_applications": recent_applications
    }


def export_logs_csv() -> str:
    """Exports all logs as a CSV formatted string."""
    conn = get_db_connection()
    c = conn.cursor()
    c.execute('SELECT * FROM logs ORDER BY id DESC')
    rows = c.fetchall()
    conn.close()

    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow([
        "ID", "Session_ID", "Timestamp", "User_Message",
        "Cleaned_Message", "Detected_Intent", "Layer_Used",
        "Score", "Confidence_Level", "Slots_JSON", "Answered",
        "Bot_Version", "Response"
    ])
    for r in rows:
        writer.writerow(list(r))
    return output.getvalue()
