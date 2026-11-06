import sqlite3
from config import Config
from models.database import get_db_connection, log_chat, log_unanswered
from nlp.classifier import classifier
from nlp.entity_extractor import extract_course, extract_entities
from nlp.context_manager import context_manager

FALLBACK_MESSAGES = {
    "en": (
        "I'm not quite sure I understand that query. For personalized assistance, please reach out to our Admission Office:\n"
        f"📞 Phone: {Config.OFFICE_CONTACT['phone']}\n"
        f"✉️ Email: {Config.OFFICE_CONTACT['email']}\n"
        f"🏢 Address: {Config.OFFICE_CONTACT['address']}\n"
        f"🕒 Hours: {Config.OFFICE_CONTACT['office_hours']}\n\n"
        "You can also select one of the topics below to explore:"
    ),
    "hi": (
        "क्षमा करें, मुझे इस प्रश्न का सटीक उत्तर नहीं मिला। आप हमारे कॉलेज प्रवेश कार्यालय से संपर्क कर सकते हैं:\n"
        f"📞 फ़ोन: {Config.OFFICE_CONTACT['phone']}\n"
        f"✉️ ईमेल: {Config.OFFICE_CONTACT['email']}\n"
        f"🕒 समय: {Config.OFFICE_CONTACT['office_hours']}\n\n"
        "आप नीचे दिए गए विकल्पों में से भी चुन सकते हैं:"
    ),
    "as": (
        "ক্ষমা কৰিব, মই এই প্ৰশ্নটো সঠিকভাৱে বুজি নাপালোঁ। অধিক তথ্যৰ বাবে আমাৰ নামভৰ্তি কাৰ্যালয়ৰ সৈতে যোগাযোগ কৰক:\n"
        f"📞 ফোন: {Config.OFFICE_CONTACT['phone']}\n"
        f"✉️ ইমেইল: {Config.OFFICE_CONTACT['email']}\n"
        f"🕒 সময়: {Config.OFFICE_CONTACT['office_hours']}\n\n"
        "তলৰ বিষয়সমূহৰ পৰাও আপুনি বাছনি কৰিব পাৰে:"
    )
}

DEFAULT_QUICK_REPLIES = [
    "Courses Offered", "🧮 Fee Calculator", "⚔️ Compare Courses", "BCA Fee", 
    "Eligibility Criteria", "Admission Dates", "Scholarships", "Hostel Facilities", "Placements"
]

def get_followup_suggestions(intent: str, course: str | None) -> list[str]:
    """Provide smart contextual chips for quick replies."""
    if course:
        return [
            f"{course} Fees",
            f"{course} Eligibility",
            "🧮 Fee Calculator",
            "⚔️ Compare Courses",
            "Scholarships",
            "Admission Process"
        ]
    if intent in ("fees", "scholarships"):
        return ["🧮 Fee Calculator", "Scholarship Options", "Admission Dates", "Hostel Fees", "List of Courses"]
    if intent in ("list_courses", "course_details"):
        return ["⚔️ Compare Courses", "BCA Details", "B.Tech CSE Fee", "MCA Eligibility", "🧮 Fee Calculator"]
    if intent in ("admission_process", "admission_dates"):
        return ["Documents Required", "🧮 Fee Calculator", "Eligibility Criteria", "Contact Helpdesk"]
    return DEFAULT_QUICK_REPLIES

def generate_response(user_message: str, session_id: str, language: str = "en") -> dict:
    """
    Main dialogue engine:
    1. Validates input
    2. Extracts entities (with fuzzy matching) and resolves context
    3. Runs intent classifier
    4. Handles fallback if below confidence threshold
    5. Retrieves answers (course-specific or general, multilingual)
    6. Logs interaction & updates session context
    """
    if not user_message or not user_message.strip():
        return {
            "reply": "Please type a question or select a topic to get started.",
            "intent": "empty_input",
            "confidence": 1.0,
            "course": None,
            "chat_log_id": None,
            "quick_replies": DEFAULT_QUICK_REPLIES
        }

    # FR-2: Enforce max 300 characters limit
    sanitized_input = user_message.strip()[:300]
    
    # Session context
    ctx = context_manager.get_context(session_id)
    pref_lang = language or ctx.get("preferred_language", "en")

    # Entity extraction
    extracted_course = extract_course(sanitized_input)
    course = extracted_course or ctx.get("last_course")

    # Intent classification
    intent, confidence = classifier.predict(sanitized_input)

    # If course was explicitly mentioned in message, update context immediately
    if extracted_course:
        context_manager.update_context(session_id, course=extracted_course, language=pref_lang)

    # FR-11: Fallback condition check
    if confidence < Config.CONFIDENCE_THRESHOLD or intent == "fallback":
        # Log unanswered query
        log_unanswered(sanitized_input)
        
        reply_text = FALLBACK_MESSAGES.get(pref_lang, FALLBACK_MESSAGES["en"])
        chat_log_id = log_chat(session_id, sanitized_input, "fallback", confidence, reply_text)
        
        return {
            "reply": reply_text,
            "intent": "fallback",
            "confidence": confidence,
            "course": course,
            "chat_log_id": chat_log_id,
            "quick_replies": DEFAULT_QUICK_REPLIES
        }

    # Update context with intent
    context_manager.update_context(session_id, course=course, intent=intent, language=pref_lang)

    # Retrieve response from Database
    conn = get_db_connection()
    cursor = conn.cursor()

    answer_text = None

    # Check for course-specific answer if course is known and intent is course-sensitive
    if course and intent in ("fees", "eligibility", "course_details"):
        cursor.execute("""
            SELECT a.answer_text 
            FROM answers a
            JOIN intents i ON a.intent_id = i.id
            WHERE i.name = ? AND a.course = ?
        """, (intent, course))
        row = cursor.fetchone()
        if row:
            answer_text = row["answer_text"]

    # Fallback to general answer in requested language
    if not answer_text:
        cursor.execute("""
            SELECT a.answer_text 
            FROM answers a
            JOIN intents i ON a.intent_id = i.id
            WHERE i.name = ? AND a.language = ? AND (a.course IS NULL OR a.course = '')
        """, (intent, pref_lang))
        row = cursor.fetchone()
        if row:
            answer_text = row["answer_text"]
        else:
            # Fallback to English answer
            cursor.execute("""
                SELECT a.answer_text 
                FROM answers a
                JOIN intents i ON a.intent_id = i.id
                WHERE i.name = ? AND a.language = 'en' AND (a.course IS NULL OR a.course = '')
            """, (intent,))
            row = cursor.fetchone()
            if row:
                answer_text = row["answer_text"]
            else:
                answer_text = "Here is the information you requested about " + intent.replace("_", " ")

    conn.close()

    # Log chat to DB
    chat_log_id = log_chat(session_id, sanitized_input, intent, confidence, answer_text)

    # Contextual quick replies
    quick_replies = get_followup_suggestions(intent, course)

    # Determine interactive widget for rich experience
    lower_input = sanitized_input.lower()
    widget = None
    if intent in ("fees", "scholarships") or "calculator" in lower_input or "discount" in lower_input:
        widget = "fee_calculator"
    elif "compare" in lower_input or " vs " in lower_input or "comparison" in lower_input:
        widget = "course_compare"

    return {
        "reply": answer_text,
        "intent": intent,
        "confidence": confidence,
        "course": course,
        "chat_log_id": chat_log_id,
        "quick_replies": quick_replies,
        "widget": widget
    }
