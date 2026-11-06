import sqlite3
import datetime
from werkzeug.security import generate_password_hash
from config import Config
from models.seed_data import INTENTS_DATA, COURSES_DATA, DEADLINES_DATA, COURSE_SPECIFIC_ANSWERS

def get_db_connection():
    conn = sqlite3.connect(Config.DATABASE_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def init_db(force_reseed=False):
    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.executescript("""
    CREATE TABLE IF NOT EXISTS admins (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT UNIQUE NOT NULL,
        password_hash TEXT NOT NULL,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    );

    CREATE TABLE IF NOT EXISTS intents (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT UNIQUE NOT NULL,
        description TEXT
    );

    CREATE TABLE IF NOT EXISTS patterns (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        intent_id INTEGER NOT NULL,
        phrase TEXT NOT NULL,
        language TEXT DEFAULT 'en',
        FOREIGN KEY (intent_id) REFERENCES intents(id) ON DELETE CASCADE
    );

    CREATE TABLE IF NOT EXISTS answers (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        intent_id INTEGER NOT NULL,
        course TEXT,
        answer_text TEXT NOT NULL,
        language TEXT DEFAULT 'en',
        last_updated TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (intent_id) REFERENCES intents(id) ON DELETE CASCADE
    );

    CREATE TABLE IF NOT EXISTS courses (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT UNIQUE NOT NULL,
        full_name TEXT NOT NULL,
        duration TEXT,
        eligibility TEXT,
        seats INTEGER,
        department TEXT,
        tuition_per_year REAL,
        hostel_per_year REAL,
        other_per_year REAL,
        syllabus_highlight TEXT
    );

    CREATE TABLE IF NOT EXISTS fees (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        course_id INTEGER NOT NULL,
        tuition REAL,
        hostel REAL,
        other REAL,
        year INTEGER,
        FOREIGN KEY (course_id) REFERENCES courses(id) ON DELETE CASCADE
    );

    CREATE TABLE IF NOT EXISTS deadlines (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        event TEXT NOT NULL,
        date TEXT NOT NULL,
        course TEXT
    );

    CREATE TABLE IF NOT EXISTS chat_logs (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        session_id TEXT NOT NULL,
        user_message TEXT NOT NULL,
        intent TEXT,
        confidence REAL,
        bot_reply TEXT,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    );

    CREATE TABLE IF NOT EXISTS feedback (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        chat_log_id INTEGER NOT NULL,
        rating INTEGER NOT NULL, -- 1 for thumbs up, -1 for thumbs down
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (chat_log_id) REFERENCES chat_logs(id)
    );

    CREATE TABLE IF NOT EXISTS unanswered (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        message TEXT UNIQUE NOT NULL,
        count INTEGER DEFAULT 1,
        status TEXT DEFAULT 'pending', -- pending, added_to_intent, ignored
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    );
    """)

    conn.commit()

    # Check if admin exists, if not create default
    cursor.execute("SELECT id FROM admins WHERE username = ?", (Config.DEFAULT_ADMIN_USER,))
    if not cursor.fetchone():
        hashed = generate_password_hash(Config.DEFAULT_ADMIN_PASS)
        cursor.execute("INSERT INTO admins (username, password_hash) VALUES (?, ?)", (Config.DEFAULT_ADMIN_USER, hashed))
        conn.commit()

    # Seed data if intents table is empty or force_reseed
    cursor.execute("SELECT COUNT(*) as cnt FROM intents")
    count = cursor.fetchone()["cnt"]
    if count == 0 or force_reseed:
        seed_database(conn)

    conn.close()

def seed_database(conn):
    cursor = conn.cursor()
    cursor.execute("DELETE FROM patterns")
    cursor.execute("DELETE FROM answers")
    cursor.execute("DELETE FROM intents")
    cursor.execute("DELETE FROM courses")
    cursor.execute("DELETE FROM fees")
    cursor.execute("DELETE FROM deadlines")

    now = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    # 1. Insert Courses and Fees
    for c in COURSES_DATA:
        cursor.execute("""
            INSERT INTO courses (name, full_name, duration, eligibility, seats, department, tuition_per_year, hostel_per_year, other_per_year, syllabus_highlight)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (c["name"], c["full_name"], c["duration"], c["eligibility"], c["seats"], c["department"],
              c["tuition_per_year"], c["hostel_per_year"], c["other_per_year"], c["syllabus_highlight"]))
        c_id = cursor.lastrowid
        cursor.execute("""
            INSERT INTO fees (course_id, tuition, hostel, other, year)
            VALUES (?, ?, ?, ?, ?)
        """, (c_id, c["tuition_per_year"], c["hostel_per_year"], c["other_per_year"], 2026))

    # 2. Insert Deadlines
    for d in DEADLINES_DATA:
        cursor.execute("""
            INSERT INTO deadlines (event, date, course)
            VALUES (?, ?, ?)
        """, (d["event"], d["date"], d["course"]))

    # 3. Insert Intents, Patterns, and Answers
    for item in INTENTS_DATA:
        cursor.execute("INSERT INTO intents (name, description) VALUES (?, ?)", (item["name"], item["description"]))
        intent_id = cursor.lastrowid

        for phrase in item["patterns"]:
            # Basic lang tag
            lang = "hi" if any(k in phrase for k in ["kitna", "kaisa", "hai", "kaha", "kya", "chahiye", "kaise", "kon"]) else "en"
            cursor.execute("INSERT INTO patterns (intent_id, phrase, language) VALUES (?, ?, ?)", (intent_id, phrase, lang))

        # Multilingual default answers
        for lang, ans_text in item["answers"].items():
            cursor.execute("""
                INSERT INTO answers (intent_id, course, answer_text, language, last_updated)
                VALUES (?, ?, ?, ?, ?)
            """, (intent_id, None, ans_text, lang, now))

    # 4. Insert Course Specific Answers
    for (intent_name, course_name), ans_text in COURSE_SPECIFIC_ANSWERS.items():
        cursor.execute("SELECT id FROM intents WHERE name = ?", (intent_name,))
        res = cursor.fetchone()
        if res:
            intent_id = res["id"]
            cursor.execute("""
                INSERT INTO answers (intent_id, course, answer_text, language, last_updated)
                VALUES (?, ?, ?, ?, ?)
            """, (intent_id, course_name, ans_text, "en", now))

    conn.commit()

def log_chat(session_id, user_message, intent, confidence, bot_reply):
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("""
        INSERT INTO chat_logs (session_id, user_message, intent, confidence, bot_reply)
        VALUES (?, ?, ?, ?, ?)
    """, (session_id, user_message, intent, confidence, bot_reply))
    chat_log_id = cursor.lastrowid
    conn.commit()
    conn.close()
    return chat_log_id

def log_unanswered(message):
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT id, count FROM unanswered WHERE message = ?", (message.strip(),))
    row = cursor.fetchone()
    if row:
        cursor.execute("UPDATE unanswered SET count = count + 1 WHERE id = ?", (row["id"],))
    else:
        cursor.execute("INSERT INTO unanswered (message, count, status) VALUES (?, 1, 'pending')", (message.strip(),))
    conn.commit()
    conn.close()

def save_feedback(chat_log_id, rating):
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("""
        INSERT INTO feedback (chat_log_id, rating)
        VALUES (?, ?)
    """, (chat_log_id, rating))
    conn.commit()
    conn.close()
