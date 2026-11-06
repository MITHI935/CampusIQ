import re
from rapidfuzz import process, fuzz

KNOWN_COURSES = {
    "BCA": ["bca", "b.c.a", "bachelor of computer applications", "bachelor in computer application"],
    "B.Tech CSE": ["b.tech cse", "btech cse", "b tech cse", "btech cs", "computer science engineering", "b.tech in computer science", "cse"],
    "B.Tech ECE": ["b.tech ece", "btech ece", "b tech ece", "electronics and communication", "ece"],
    "MCA": ["mca", "m.c.a", "master of computer applications", "master in computer applications"],
    "MBA": ["mba", "m.b.a", "master of business administration", "management"],
    "BBA": ["bba", "b.b.a", "bachelor of business administration"],
    "B.Com": ["b.com", "bcom", "b com", "bachelor of commerce", "b.com hons"]
}

FEE_KEYWORDS = ["fee", "fees", "cost", "tuition", "expense", "kitna kharcha", "charges", "price", "amount"]
DEADLINE_KEYWORDS = ["deadline", "last date", "end date", "kab tak", "closing date", "schedule"]
ELIGIBILITY_KEYWORDS = ["eligibility", "criteria", "percentage", "marks", "qualify", "requirement", "kon apply"]

def extract_course(text: str) -> str | None:
    """
    Extract course entity from user message using exact regex and typo-tolerant fuzzy matching (FR-9, FR-15).
    """
    if not text:
        return None
        
    lower_text = text.lower().strip()

    # 1. Exact canonical check
    for canonical, aliases in KNOWN_COURSES.items():
        for alias in aliases:
            pattern = r"\b" + re.escape(alias) + r"\b"
            if re.search(pattern, lower_text):
                return canonical

    # 2. Fuzzy token / abbreviation / typo matching (e.g. "bcaaa", "bteach", "mbba", "bcomm")
    # Clean tokens
    tokens = re.findall(r"\b[a-zA-Z0-9\.]+\b", lower_text)
    for token in tokens:
        clean_tok = token.replace(".", "")
        for canonical, aliases in KNOWN_COURSES.items():
            for alias in aliases:
                clean_alias = alias.replace(".", "").replace(" ", "")
                # Direct prefix check for acronyms (e.g. "bcaaa" -> "bca")
                if len(clean_alias) <= 4 and clean_tok.startswith(clean_alias) and len(clean_tok) <= len(clean_alias) + 2:
                    return canonical
                
                # Levenshtein ratio check
                ratio = fuzz.ratio(clean_tok, clean_alias)
                if (len(clean_alias) <= 4 and ratio >= 70) or (len(clean_alias) > 4 and ratio >= 80):
                    return canonical

    return None

def extract_entities(text: str) -> dict:
    course = extract_course(text)
    entities = {
        "course": course,
        "is_fee_query": any(k in text.lower() for k in FEE_KEYWORDS),
        "is_deadline_query": any(k in text.lower() for k in DEADLINE_KEYWORDS),
        "is_eligibility_query": any(k in text.lower() for k in ELIGIBILITY_KEYWORDS)
    }
    return entities
