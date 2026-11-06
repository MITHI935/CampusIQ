import pytest
from nlp.preprocessor import clean_text, tokenize, preprocess_text
from nlp.entity_extractor import extract_course, extract_entities
from nlp.classifier import classifier

def test_clean_text():
    text = "Hello! Tell me about B.Tech CSE & BCA fees???"
    cleaned = clean_text(text)
    assert "btech" in cleaned
    assert "bca" in cleaned
    assert "!" not in cleaned
    assert "?" not in cleaned

def test_hinglish_preprocessing():
    phrase = "BCA ki fees kitni hai please batao"
    processed = preprocess_text(phrase)
    assert "bca" in processed
    assert "fee" in processed or "kitna" in processed

def test_entity_extraction_exact():
    assert extract_course("What is the fee for BCA?") == "BCA"
    assert extract_course("Tell me about B.Tech CSE program") == "B.Tech CSE"
    assert extract_course("Is MCA admission open?") == "MCA"
    assert extract_course("MBA syllabus and fee") == "MBA"
    assert extract_course("Eligibility for B.Com") == "B.Com"

def test_entity_extraction_fuzzy_typo():
    # Fuzzy typo handling (FR-15)
    assert extract_course("what is the fee for bcaaa") == "BCA"
    assert extract_course("tell me about mbba course") == "MBA"

def test_held_out_accuracy():
    """
    Test accuracy on 20 unseen evaluation phrases across various intents.
    SRS Target: >= 85% accuracy.
    """
    test_suite = [
        ("hi there, good morning", "greeting"),
        ("where is the college campus located?", "about_college"),
        ("what degrees and courses are offered here?", "list_courses"),
        ("what is taught in the BCA program?", "course_details"),
        ("what is the minimum percentage required for admission?", "eligibility"),
        ("how much is the tuition fee for the year?", "fees"),
        ("how do I apply for admission online?", "admission_process"),
        ("what is the last date to submit the application form?", "admission_dates"),
        ("what documents are required at verification?", "documents_required"),
        ("is there any merit scholarship available?", "scholarships"),
        ("are there separate hostels for boys and girls?", "hostel"),
        ("which companies visit for campus placement?", "placements"),
        ("is there a library and sports ground on campus?", "facilities"),
        ("give me the admission helpline phone number", "contact"),
        ("thank you very much for your help", "thanks"),
        ("goodbye, have a nice day", "goodbye"),
        # Hinglish held-out samples
        ("fees kitna lagega", "fees"),
        ("admission lene ka process kya hai", "admission_process"),
        ("last date kab tak hai apply karne ki", "admission_dates"),
        ("hostel me room milega kya", "hostel")
    ]

    correct = 0
    for query, expected_intent in test_suite:
        pred_intent, conf = classifier.predict(query)
        if pred_intent == expected_intent:
            correct += 1

    accuracy = correct / len(test_suite)
    print(f"\nHeld-out Test Accuracy: {accuracy * 100:.1f}% ({correct}/{len(test_suite)})")
    assert accuracy >= 0.85, f"Accuracy {accuracy * 100}% below 85% requirement"
