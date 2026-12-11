"""
app.py
======
Flask Web Application for LPU Helpdesk 3D - Rule-Based College Enquiry & Admission Bot.

Viva Explanation:
This controller implements the "ALWAYS ANSWER" architecture:
1. Calls engine.pipeline.run_pipeline to process inputs through the 6-layer symbolic hierarchy.
2. Every message receives a helpful, relevant reply (zero apology messages).
3. Evaluates hidden confidence_level ('high', 'medium', 'low') and persists to SQLite.
4. Serves the 3D Glassmorphic Chat interface (/) and the Administrative Analytics Dashboard (/admin).
"""

import os
import sys
import uuid
import socket
import hmac
from flask import Flask, render_template, request, jsonify, session, Response

# Add local directory to path for clean imports
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from config import BOT_VERSION, PREFERRED_PORT, FALLBACK_PORT
from engine.preprocess import preprocess
from engine.intents import detect_intent
from engine.slots import extract_slots
from engine.pipeline import run_pipeline
from engine.context import reset_context
from engine.logger import (
    init_db, log_turn, log_feedback, save_online_application,
    get_analytics_summary, export_logs_csv
)

app = Flask(__name__)
app.secret_key = os.urandom(24)

# Initialize database tables on server launch
init_db()


@app.before_request
def protect_admin_routes():
    """Require an environment-configured password for deployed admin pages."""
    if request.path not in {"/admin", "/admin/data", "/admin/export"}:
        return None

    admin_password = os.environ.get("ADMIN_PASSWORD")
    if os.environ.get("VERCEL") and not admin_password:
        return "Admin access is not configured.", 503
    if not admin_password:
        return None

    auth = request.authorization
    if auth and hmac.compare_digest(auth.password or "", admin_password):
        return None
    return Response(
        "Authentication required.",
        401,
        {"WWW-Authenticate": 'Basic realm="LPU Helpdesk Admin"'},
    )


@app.route("/")
def index():
    """Serves the main 3D glassmorphic chat interface."""
    return render_template("index.html", bot_version=BOT_VERSION)


@app.route("/chat", methods=["POST"])
def chat():
    """
    Primary Conversational Endpoint with 6-Layer Fallback Cascade.
    1. Extracts or creates session_id.
    2. Runs symbolic text preprocessing (cleaning, synonyms, typo fix).
    3. Extracts entity slots (programme, category, hostel_type, score).
    4. Evaluates weighted regex rules to detect intent.
    5. Orchestrates the 6-layer pipeline: L1 Intent Rules -> L2 FAQ Matcher ->
       L3 Entity Cards -> L4 Context Memory -> L5 Smart Guided Reply -> L6 Smalltalk.
    6. Logs turn with hidden confidence level ('high', 'medium', 'low') and layer_used.
    7. Returns response with quick-reply action chips.
    """
    data = request.get_json(force=True, silent=True) or {}
    user_message = data.get("message", "").strip()

    # Retrieve or generate persistent session identifier
    session_id = data.get("session_id") or session.get("session_id")
    if not session_id:
        session_id = str(uuid.uuid4())
        session["session_id"] = session_id

    # Step 1: Preprocessing (Deterministic text normalization)
    cleaned_message = preprocess(user_message, version=BOT_VERSION)

    # Step 2: Slot Extraction (Entity recognition)
    extracted_slots = extract_slots(user_message + " " + cleaned_message)

    # Step 3: Intent Detection (Weighted pattern matching)
    detected_intent, score = detect_intent(cleaned_message, version=BOT_VERSION)

    # Step 4: 6-Layer Pipeline Orchestration
    pipe_result = run_pipeline(
        session_id=session_id,
        raw_text=user_message,
        cleaned_text=cleaned_message,
        detected_intent=detected_intent,
        score=score,
        extracted_slots=extracted_slots,
        version=BOT_VERSION
    )

    # Step 5: Logging (SQLite audit trail with confidence level and layer used)
    log_id = log_turn(
        session_id=session_id,
        user_message=user_message,
        cleaned_message=cleaned_message,
        detected_intent=pipe_result.get("intent", detected_intent),
        layer_used=pipe_result.get("layer_used", "L1_INTENT_RULES"),
        score=pipe_result.get("score", score),
        confidence_level=pipe_result.get("confidence_level", "high"),
        slots=pipe_result.get("slots", extracted_slots),
        answered=pipe_result.get("answered", 1),
        bot_version=BOT_VERSION,
        response=pipe_result.get("response", "")
    )

    return jsonify({
        "response": pipe_result.get("response"),
        "chips": pipe_result.get("chips", []),
        "intent": pipe_result.get("intent"),
        "answered": pipe_result.get("answered", 1),
        "log_id": log_id,
        "session_id": session_id,
        "version": BOT_VERSION
    })


@app.route("/reset", methods=["POST", "GET"])
def reset():
    """Resets dialogue memory for the current session."""
    session_id = request.args.get("session_id") or session.get("session_id")
    if session_id:
        reset_context(session_id)
    return jsonify({
        "status": "success",
        "message": "Dialogue session has been reset."
    })


@app.route("/feedback", methods=["POST"])
def feedback():
    """Records thumbs-up (+1) or thumbs-down (-1) rating on bot answers."""
    data = request.get_json(force=True, silent=True) or {}
    log_id = data.get("log_id")
    rating = data.get("rating", "up")  # 'up' or 'down'
    comment = data.get("comment", "")

    if log_id:
        log_feedback(log_id=int(log_id), rating=rating, comment=comment)
        return jsonify({"status": "success"})
    return jsonify({"status": "error", "message": "Missing log_id"}), 400


@app.route("/api/submit_form", methods=["POST"])
def submit_form():
    """
    Online Admission Application & Registration Form Endpoint.
    Receives candidate details, calculates qualified scholarship slab & net fee,
    generates a provisional Application ID, and persists into SQLite.
    """
    data = request.get_json(force=True, silent=True) or {}
    name = data.get("name", "").strip() or "Applicant"
    email = data.get("email", "").strip() or "admissions@lpu.in"
    phone = data.get("phone", "").strip() or "Not provided"
    programme = data.get("programme", "B.Tech Computer Science and Engineering")
    category = data.get("category", "General")
    hostel_pref = data.get("hostel_preference", "Day Scholar")
    
    try:
        percentage = float(data.get("percentage", 0.0))
    except (ValueError, TypeError):
        percentage = 0.0

    # Symbolic Scholarship Calculation
    if percentage >= 95.0:
        scholarship_awarded = "Phase 1 - 50% Tuition Fee Waiver"
        waiver_multiplier = 0.50
    elif percentage >= 90.0:
        scholarship_awarded = "Phase 2 - 40% Tuition Fee Waiver"
        waiver_multiplier = 0.60
    elif percentage >= 80.0:
        scholarship_awarded = "Phase 3 - 30% Tuition Fee Waiver"
        waiver_multiplier = 0.70
    elif percentage >= 70.0:
        scholarship_awarded = "Phase 4 - 20% Tuition Fee Waiver"
        waiver_multiplier = 0.80
    else:
        scholarship_awarded = "Standard Fee Bracket (LPUNEST exam recommended for up to 50% scholarship)"
        waiver_multiplier = 1.0

    app_number = f"LPU-2026-{uuid.uuid4().hex[:6].upper()}"

    save_online_application(
        app_number=app_number,
        name=name,
        email=email,
        phone=phone,
        programme=programme,
        category=category,
        percentage=percentage,
        hostel_preference=hostel_pref,
        scholarship_awarded=scholarship_awarded
    )

    return jsonify({
        "status": "success",
        "app_number": app_number,
        "name": name,
        "programme": programme,
        "percentage": percentage,
        "scholarship_awarded": scholarship_awarded,
        "hostel_preference": hostel_pref,
        "message": f"Online application for {name} submitted successfully! Your Application ID is {app_number}."
    })


@app.route("/admin")
def admin():
    """Renders the administrative analytics portal."""
    return render_template("admin.html", bot_version=BOT_VERSION)


@app.route("/admin/data")
def admin_data():
    """Delivers dynamic statistics and KPI metrics in JSON format."""
    stats = get_analytics_summary()
    return jsonify(stats)


@app.route("/admin/export")
def admin_export():
    """Streams a CSV file of all stored dialogue interactions."""
    csv_data = export_logs_csv()
    return Response(
        csv_data,
        mimetype="text/csv",
        headers={"Content-Disposition": "attachment;filename=lpu_chatbot_logs.csv"}
    )


def is_port_available(p: int) -> bool:
    """Checks if a TCP port is free to bind."""
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        try:
            s.bind(("0.0.0.0", p))
            return True
        except OSError:
            return False


if __name__ == "__main__":
    port = PREFERRED_PORT
    if len(sys.argv) > 1 and sys.argv[1].isdigit():
        port = int(sys.argv[1])
    elif not is_port_available(port):
        print(f"\n⚠️ Port {port} is occupied (on macOS, port 5000 is used by AirPlay Receiver).")
        print(f"💡 Automatically switching to fallback port {FALLBACK_PORT}...\n")
        port = FALLBACK_PORT

    print("=================================================================")
    print(f"🚀 LPU Helpdesk 3D Server running on port {port} (Engine: {BOT_VERSION.upper()})")
    print(f"📍 Main Chat Interface: http://localhost:{port}")
    print(f"📊 Admin Analytics:     http://localhost:{port}/admin")
    print("=================================================================\n")

    app.run(host="0.0.0.0", port=port, debug=False)
