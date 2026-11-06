import os
import csv
import io
import sqlite3
import uuid
import datetime
from functools import wraps
from flask import Flask, request, jsonify, render_template, redirect, url_for, session, Response
from werkzeug.security import check_password_hash, generate_password_hash

from config import Config
from models.database import get_db_connection, init_db, save_feedback, log_unanswered
from nlp.response_generator import generate_response
from nlp.classifier import classifier
from nlp.context_manager import context_manager

app = Flask(__name__)
app.config["SECRET_KEY"] = Config.SECRET_KEY

# Ensure DB exists on start
init_db()

def admin_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if not session.get("admin_logged_in"):
            if request.is_json or request.path.startswith("/admin/api") or request.method in ("POST", "PUT", "DELETE"):
                return jsonify({"error": "Unauthorized"}), 401
            return redirect(url_for("admin_login_page"))
        return f(*args, **kwargs)
    return decorated_function

# ==========================================
# PUBLIC VISITOR ROUTES & APIs
# ==========================================

@app.route("/")
def index():
    """Visitor Chat Page"""
    if "session_id" not in session:
        session["session_id"] = str(uuid.uuid4())
    return render_template("index.html", college_name=Config.COLLEGE_NAME)

@app.route("/api/chat", methods=["POST"])
def api_chat():
    """
    POST /api/chat
    Payload: { "message": "...", "language": "en"|"hi"|"as", "session_id": "..." }
    SRS 5.4: Send message, receive reply, intent, and confidence
    """
    data = request.get_json(silent=True) or {}
    user_message = data.get("message", "").strip()
    language = data.get("language", "en")
    
    # Use session ID from payload or cookie session
    session_id = data.get("session_id") or session.get("session_id")
    if not session_id:
        session_id = str(uuid.uuid4())
        session["session_id"] = session_id

    result = generate_response(user_message, session_id, language=language)
    return jsonify(result)

@app.route("/api/feedback", methods=["POST"])
def api_feedback():
    """
    POST /api/feedback
    Payload: { "chat_log_id": 12, "rating": 1 | -1 }
    SRS 5.4: Save thumbs rating (1 = Thumbs Up, -1 = Thumbs Down)
    """
    data = request.get_json(silent=True) or {}
    chat_log_id = data.get("chat_log_id")
    rating = data.get("rating")

    if not chat_log_id or rating not in (1, -1):
        return jsonify({"error": "Invalid feedback parameters"}), 400

    try:
        save_feedback(chat_log_id, rating)
        return jsonify({"status": "success", "message": "Feedback recorded. Thank you!"})
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route("/api/restart", methods=["POST"])
def api_restart():
    """FR-5: Restart chat option - clears dialogue session memory."""
    data = request.get_json(silent=True) or {}
    session_id = data.get("session_id") or session.get("session_id")
    if session_id:
        context_manager.clear_context(session_id)
    session["session_id"] = str(uuid.uuid4())
    return jsonify({"status": "success", "new_session_id": session["session_id"]})

# ==========================================
# ADMIN AUTHENTICATION
# ==========================================

@app.route("/admin/login", methods=["GET", "POST"])
def admin_login_page():
    if request.method == "GET":
        if session.get("admin_logged_in"):
            return redirect(url_for("admin_dashboard_page"))
        return render_template("admin_login.html")

    # POST logic (supports form or JSON)
    if request.is_json:
        data = request.get_json()
        username = data.get("username", "").strip()
        password = data.get("password", "")
    else:
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")

    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM admins WHERE username = ?", (username,))
    admin = cursor.fetchone()
    conn.close()

    if admin and check_password_hash(admin["password_hash"], password):
        session["admin_logged_in"] = True
        session["admin_user"] = username
        if request.is_json:
            return jsonify({"status": "success", "redirect": url_for("admin_dashboard_page")})
        return redirect(url_for("admin_dashboard_page"))

    error_msg = "Invalid username or password"
    if request.is_json:
        return jsonify({"error": error_msg}), 401
    return render_template("admin_login.html", error=error_msg)

@app.route("/admin/logout")
def admin_logout():
    session.pop("admin_logged_in", None)
    session.pop("admin_user", None)
    return redirect(url_for("admin_login_page"))

# ==========================================
# ADMIN DASHBOARD & KNOWLEDGE BASE
# ==========================================

@app.route("/admin")
@app.route("/admin/dashboard")
@admin_required
def admin_dashboard_page():
    return render_template("admin_dashboard.html", admin_user=session.get("admin_user", "Admin"))

@app.route("/admin/analytics", methods=["GET"])
@admin_required
def admin_analytics():
    """
    GET /admin/analytics
    SRS FR-26 & FR-27: Total chats, top 10 questions, intent distribution,
    fallback rate, satisfaction rate, daily chat volume.
    """
    conn = get_db_connection()
    cursor = conn.cursor()

    # Total chats
    cursor.execute("SELECT COUNT(*) as total_chats FROM chat_logs")
    total_chats = cursor.fetchone()["total_chats"]

    # Fallbacks count
    cursor.execute("SELECT COUNT(*) as fallbacks FROM chat_logs WHERE intent = 'fallback'")
    fallbacks = cursor.fetchone()["fallbacks"]
    fallback_rate = round((fallbacks / total_chats * 100), 1) if total_chats > 0 else 0.0

    # User satisfaction rate
    cursor.execute("""
        SELECT 
            SUM(CASE WHEN rating = 1 THEN 1 ELSE 0 END) as thumbs_up,
            SUM(CASE WHEN rating = -1 THEN 1 ELSE 0 END) as thumbs_down,
            COUNT(*) as total_feedback
        FROM feedback
    """)
    fb_row = cursor.fetchone()
    total_fb = fb_row["total_feedback"] or 0
    thumbs_up = fb_row["thumbs_up"] or 0
    satisfaction_rate = round((thumbs_up / total_fb * 100), 1) if total_fb > 0 else 100.0

    # Top 10 questions
    cursor.execute("""
        SELECT user_message, COUNT(*) as frequency
        FROM chat_logs
        WHERE user_message != ''
        GROUP BY LOWER(TRIM(user_message))
        ORDER BY frequency DESC
        LIMIT 10
    """)
    top_questions = [dict(row) for row in cursor.fetchall()]

    # Intent distribution
    cursor.execute("""
        SELECT intent, COUNT(*) as count
        FROM chat_logs
        GROUP BY intent
        ORDER BY count DESC
    """)
    intent_dist = [dict(row) for row in cursor.fetchall()]

    # Daily chat volume (Last 7 days)
    cursor.execute("""
        SELECT SUBSTR(created_at, 1, 10) as day, COUNT(*) as count
        FROM chat_logs
        GROUP BY day
        ORDER BY day DESC
        LIMIT 14
    """)
    daily_volume = [dict(row) for row in cursor.fetchall()]
    daily_volume.reverse() # chronological

    conn.close()

    return jsonify({
        "total_chats": total_chats,
        "fallback_rate": fallback_rate,
        "satisfaction_rate": satisfaction_rate,
        "thumbs_up": thumbs_up,
        "thumbs_down": (fb_row["thumbs_down"] or 0),
        "total_feedback": total_fb,
        "top_questions": top_questions,
        "intent_dist": intent_dist,
        "daily_volume": daily_volume
    })

@app.route("/admin/intents", methods=["GET", "POST", "PUT", "DELETE"])
@admin_required
def admin_intents():
    """
    CRUD for knowledge base:
    GET: List all intents with training phrase counts and answers
    POST: Add new intent / phrase / answer
    PUT: Update intent, answer, or phrase
    DELETE: Delete intent or phrase
    """
    conn = get_db_connection()
    cursor = conn.cursor()

    if request.method == "GET":
        cursor.execute("""
            SELECT i.id, i.name, i.description,
                   COUNT(DISTINCT p.id) as phrase_count,
                   (SELECT COUNT(*) FROM answers a WHERE a.intent_id = i.id) as answer_count
            FROM intents i
            LEFT JOIN patterns p ON i.id = p.intent_id
            GROUP BY i.id
            ORDER BY i.name ASC
        """)
        intents = [dict(row) for row in cursor.fetchall()]

        # For each intent, attach its patterns and answers
        for intent in intents:
            cursor.execute("SELECT id, phrase, language FROM patterns WHERE intent_id = ?", (intent["id"],))
            intent["patterns"] = [dict(r) for r in cursor.fetchall()]

            cursor.execute("SELECT id, course, answer_text, language, last_updated FROM answers WHERE intent_id = ?", (intent["id"],))
            intent["answers"] = [dict(r) for r in cursor.fetchall()]

        conn.close()
        return jsonify(intents)

    data = request.get_json(silent=True) or {}

    if request.method == "POST":
        action = data.get("action", "create_intent")
        
        if action == "create_intent":
            name = data.get("name", "").strip().lower().replace(" ", "_")
            description = data.get("description", "").strip()
            if not name:
                conn.close()
                return jsonify({"error": "Intent name is required"}), 400
            
            try:
                cursor.execute("INSERT INTO intents (name, description) VALUES (?, ?)", (name, description))
                intent_id = cursor.lastrowid
                
                # Add optional starter phrase & answer
                if data.get("starter_phrase"):
                    cursor.execute("INSERT INTO patterns (intent_id, phrase, language) VALUES (?, ?, ?)",
                                   (intent_id, data["starter_phrase"].strip(), data.get("language", "en")))
                if data.get("starter_answer"):
                    now = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                    cursor.execute("INSERT INTO answers (intent_id, answer_text, language, last_updated) VALUES (?, ?, ?, ?)",
                                   (intent_id, data["starter_answer"].strip(), data.get("language", "en"), now))
                
                conn.commit()
                conn.close()
                return jsonify({"status": "success", "intent_id": intent_id, "name": name})
            except sqlite3.IntegrityError:
                conn.close()
                return jsonify({"error": f"Intent '{name}' already exists"}), 400

        elif action == "add_phrase":
            intent_id = data.get("intent_id")
            phrase = data.get("phrase", "").strip()
            lang = data.get("language", "en")
            if not intent_id or not phrase:
                conn.close()
                return jsonify({"error": "Intent ID and phrase are required"}), 400
            
            cursor.execute("INSERT INTO patterns (intent_id, phrase, language) VALUES (?, ?, ?)", (intent_id, phrase, lang))
            conn.commit()
            phrase_id = cursor.lastrowid
            conn.close()
            return jsonify({"status": "success", "phrase_id": phrase_id})

        elif action == "add_answer":
            intent_id = data.get("intent_id")
            answer_text = data.get("answer_text", "").strip()
            course = data.get("course") or None
            lang = data.get("language", "en")
            if not intent_id or not answer_text:
                conn.close()
                return jsonify({"error": "Intent ID and answer text are required"}), 400
            
            now = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            cursor.execute("""
                INSERT INTO answers (intent_id, course, answer_text, language, last_updated)
                VALUES (?, ?, ?, ?, ?)
            """, (intent_id, course, answer_text, lang, now))
            conn.commit()
            answer_id = cursor.lastrowid
            conn.close()
            return jsonify({"status": "success", "answer_id": answer_id})

    elif request.method == "PUT":
        target = data.get("target") # "intent", "phrase", or "answer"
        target_id = data.get("id")

        if target == "answer":
            answer_text = data.get("answer_text", "").strip()
            course = data.get("course") or None
            now = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            cursor.execute("""
                UPDATE answers 
                SET answer_text = ?, course = ?, last_updated = ?
                WHERE id = ?
            """, (answer_text, course, now, target_id))
            conn.commit()
            conn.close()
            return jsonify({"status": "success", "message": "Answer updated"})

        elif target == "phrase":
            phrase = data.get("phrase", "").strip()
            cursor.execute("UPDATE patterns SET phrase = ? WHERE id = ?", (phrase, target_id))
            conn.commit()
            conn.close()
            return jsonify({"status": "success", "message": "Phrase updated"})

        elif target == "intent":
            name = data.get("name", "").strip().lower().replace(" ", "_")
            description = data.get("description", "").strip()
            cursor.execute("UPDATE intents SET name = ?, description = ? WHERE id = ?", (name, description, target_id))
            conn.commit()
            conn.close()
            return jsonify({"status": "success", "message": "Intent updated"})

    elif request.method == "DELETE":
        target = data.get("target") # "intent", "phrase", or "answer"
        target_id = data.get("id")
        
        if target == "intent":
            cursor.execute("DELETE FROM intents WHERE id = ?", (target_id,))
            cursor.execute("DELETE FROM patterns WHERE intent_id = ?", (target_id,))
            cursor.execute("DELETE FROM answers WHERE intent_id = ?", (target_id,))
        elif target == "phrase":
            cursor.execute("DELETE FROM patterns WHERE id = ?", (target_id,))
        elif target == "answer":
            cursor.execute("DELETE FROM answers WHERE id = ?", (target_id,))

        conn.commit()
        conn.close()
        return jsonify({"status": "success", "message": f"{target} deleted"})

    conn.close()
    return jsonify({"error": "Unsupported method or target"}), 400

@app.route("/admin/unanswered", methods=["GET", "POST"])
@admin_required
def admin_unanswered():
    """
    SRS FR-21 & FR-22:
    GET: List unanswered (fallback) queries
    POST: Convert unanswered query into a new training phrase with one click
    """
    conn = get_db_connection()
    cursor = conn.cursor()

    if request.method == "GET":
        cursor.execute("""
            SELECT id, message, count, status, created_at
            FROM unanswered
            ORDER BY count DESC, created_at DESC
        """)
        unanswered = [dict(row) for row in cursor.fetchall()]
        conn.close()
        return jsonify(unanswered)

    # POST: 1-Click Convert to phrase
    data = request.get_json(silent=True) or {}
    unanswered_id = data.get("id")
    intent_id = data.get("intent_id")
    action = data.get("action", "convert")

    if action == "convert" and unanswered_id and intent_id:
        cursor.execute("SELECT message FROM unanswered WHERE id = ?", (unanswered_id,))
        row = cursor.fetchone()
        if row:
            phrase = row["message"]
            cursor.execute("INSERT INTO patterns (intent_id, phrase, language) VALUES (?, ?, 'en')", (intent_id, phrase))
            cursor.execute("UPDATE unanswered SET status = 'added_to_intent' WHERE id = ?", (unanswered_id,))
            conn.commit()
            conn.close()
            return jsonify({"status": "success", "message": f"Added '{phrase}' to intent."})

    elif action == "ignore" and unanswered_id:
        cursor.execute("UPDATE unanswered SET status = 'ignored' WHERE id = ?", (unanswered_id,))
        conn.commit()
        conn.close()
        return jsonify({"status": "success", "message": "Marked query as ignored."})

    conn.close()
    return jsonify({"error": "Invalid request"}), 400

@app.route("/admin/retrain", methods=["POST"])
@admin_required
def admin_retrain():
    """
    POST /admin/retrain
    SRS FR-23: Retrain the model from the panel
    """
    try:
        stats = classifier.train_from_db()
        return jsonify({
            "status": "success",
            "message": "Model retrained successfully!",
            "stats": stats
        })
    except Exception as e:
        return jsonify({"status": "error", "message": str(e)}), 500

@app.route("/admin/export_csv", methods=["GET"])
@admin_required
def admin_export_csv():
    """
    SRS FR-24 & F13: Export chat logs to CSV
    """
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("""
        SELECT c.id, c.session_id, c.user_message, c.intent, c.confidence, c.bot_reply, 
               f.rating, c.created_at
        FROM chat_logs c
        LEFT JOIN feedback f ON c.id = f.chat_log_id
        ORDER BY c.created_at DESC
    """)
    rows = cursor.fetchall()
    conn.close()

    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow(["Log ID", "Session ID", "User Message", "Intent", "Confidence", "Bot Reply", "Feedback Rating", "Timestamp"])

    for r in rows:
        rating_str = "Thumbs Up" if r["rating"] == 1 else ("Thumbs Down" if r["rating"] == -1 else "None")
        writer.writerow([r["id"], r["session_id"], r["user_message"], r["intent"], r["confidence"], r["bot_reply"], rating_str, r["created_at"]])

    output.seek(0)
    filename = f"CampusIQ_Chat_Logs_{datetime.date.today().strftime('%Y%m%d')}.csv"
    return Response(
        output.getvalue(),
        mimetype="text/csv",
        headers={"Content-Disposition": f"attachment;filename={filename}"}
    )

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)
