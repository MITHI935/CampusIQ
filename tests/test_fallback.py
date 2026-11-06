import pytest
from nlp.response_generator import generate_response
from models.database import get_db_connection

def test_unrelated_questions_trigger_fallback():
    unrelated_queries = [
        "Who won the cricket match?",
        "What is the weather in Paris today?",
        "Can you give me a recipe for chocolate cake?",
        "How do I fly a rocket to Mars?",
        "Tell me a joke about cats and dogs"
    ]

    for q in unrelated_queries:
        res = generate_response(q, f"fallback-test-{hash(q)}")
        assert res["intent"] == "fallback", f"Query '{q}' was expected to trigger fallback, but got intent: {res['intent']}"
        # Contact info should be provided
        assert "admissions@campusiq.edu.in" in res["reply"] or "Admission Office" in res["reply"]

def test_empty_and_whitespace_input():
    res_empty = generate_response("", "session-empty")
    assert "Please type a question" in res_empty["reply"]

    res_space = generate_response("     ", "session-space")
    assert "Please type a question" in res_space["reply"]

def test_long_input_handled_gracefully():
    # Long message > 300 chars (FR-2: accepts up to 300 characters, doesn't crash)
    long_msg = "tell me about BCA fees " * 25
    assert len(long_msg) > 300
    res = generate_response(long_msg, "session-long")
    assert res is not None
    assert "reply" in res

def test_fallback_logged_to_database():
    unique_query = "What is the secret formula of dark matter?"
    generate_response(unique_query, "session-log-check")

    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM unanswered WHERE message = ?", (unique_query,))
    row = cursor.fetchone()
    conn.close()

    assert row is not None
    assert row["status"] == "pending"
