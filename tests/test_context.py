import pytest
from nlp.response_generator import generate_response
from nlp.context_manager import context_manager

def test_single_session_context_followup():
    session_id = "test-session-followup-1"
    context_manager.clear_context(session_id)

    # 1. Ask about BCA
    r1 = generate_response("Tell me about BCA course", session_id)
    assert r1["course"] == "BCA"
    assert "BCA" in r1["reply"]

    # 2. Follow-up without mentioning BCA
    r2 = generate_response("What is the fee?", session_id)
    assert r2["course"] == "BCA"
    assert "65,000" in r2["reply"] or "BCA" in r2["reply"]

    # 3. Another follow-up without course name
    r3 = generate_response("What is the eligibility criteria?", session_id)
    assert r3["course"] == "BCA"
    assert "10+2" in r3["reply"]

def test_course_context_switch():
    session_id = "test-session-switch"
    context_manager.clear_context(session_id)

    # 1. First discuss MCA
    r1 = generate_response("I want to know about MCA", session_id)
    assert r1["course"] == "MCA"

    # 2. Follow up for MCA
    r2 = generate_response("How much does it cost?", session_id)
    assert r2["course"] == "MCA"
    assert "85,000" in r2["reply"]

    # 3. Switch course to B.Tech CSE
    r3 = generate_response("What about B.Tech CSE?", session_id)
    assert r3["course"] == "B.Tech CSE"

    # 4. Follow up should now target B.Tech CSE
    r4 = generate_response("What is the fee?", session_id)
    assert r4["course"] == "B.Tech CSE"
    assert "1,20,000" in r4["reply"]

def test_session_isolation():
    session_a = "user-alice"
    session_b = "user-bob"
    context_manager.clear_context(session_a)
    context_manager.clear_context(session_b)

    # Alice asks about BCA
    generate_response("Tell me about BCA", session_a)

    # Bob asks about MBA
    generate_response("Tell me about MBA", session_b)

    # Alice follows up
    r_a = generate_response("What is the fee?", session_a)
    assert r_a["course"] == "BCA"

    # Bob follows up
    r_b = generate_response("What is the fee?", session_b)
    assert r_b["course"] == "MBA"

def test_restart_chat():
    session_id = "test-restart"
    context_manager.clear_context(session_id)

    generate_response("Tell me about BCA", session_id)
    assert context_manager.get_context(session_id)["last_course"] == "BCA"

    context_manager.clear_context(session_id)
    assert context_manager.get_context(session_id)["last_course"] is None
