import re
import string
import nltk

try:
    from nltk.corpus import stopwords
    from nltk.stem import WordNetLemmatizer
    from nltk.tokenize import word_tokenize
    # Attempt to load resources
    _STOPWORDS = set(stopwords.words("english"))
    _LEMMATIZER = WordNetLemmatizer()
except Exception:
    _STOPWORDS = {
        "a", "about", "above", "after", "again", "against", "all", "am", "an", "and", "any", "are", 
        "as", "at", "be", "because", "been", "before", "being", "below", "between", "both", "but", 
        "by", "could", "did", "do", "does", "doing", "down", "during", "each", "few", "for", "from", 
        "further", "had", "has", "have", "having", "he", "her", "here", "hers", "herself", "him", 
        "himself", "his", "how", "i", "if", "in", "into", "is", "it", "its", "itself", "just", 
        "me", "more", "most", "my", "myself", "no", "nor", "not", "now", "of", "off", "on", "once", 
        "only", "or", "other", "our", "ours", "ourselves", "out", "over", "own", "s", "same", "she", 
        "should", "so", "some", "such", "than", "that", "the", "their", "theirs", "them", "themselves", 
        "then", "there", "these", "they", "this", "those", "through", "to", "too", "under", "until", 
        "up", "very", "was", "we", "were", "what", "when", "where", "which", "while", "who", "whom", 
        "why", "with", "would", "you", "your", "yours", "yourself", "yourselves"
    }
    _LEMMATIZER = None

# Essential question / query words we want to keep even if stopwords
PRESERVED_WORDS = {
    "what", "where", "when", "who", "which", "how", "fee", "fees", "cost", "course", 
    "courses", "bca", "mca", "btech", "mba", "bcom", "bba", "hostel", "scholarship",
    "kitna", "kaisa", "kaha", "kya", "kaise", "hai", "admission", "apply", "date"
}

# Hinglish slang / phonetics normalization dictionary
HINGLISH_MAP = {
    "kya": "kya",
    "kitna": "kitna",
    "kitni": "kitna",
    "kitne": "kitna",
    "kaha": "kahan",
    "kahan": "kahan",
    "kaisa": "kaisa",
    "kaisi": "kaisa",
    "kaise": "kaise",
    "chahiye": "chahiye",
    "chahye": "chahiye",
    "milega": "milega",
    "milenga": "milega",
    "btao": "batao",
    "batao": "batao",
    "plz": "please",
    "pls": "please",
    "fee": "fee",
    "fees": "fee",
    "b tech": "btech",
    "b.tech": "btech",
    "b com": "bcom",
    "b.com": "bcom",
    "addmission": "admission",
    "addmision": "admission",
    "admision": "admission",
    "hostal": "hostel",
    "scholorship": "scholarship",
    "scholarshio": "scholarship",
    "placement": "placement",
    "placements": "placement"
}

def clean_text(text: str) -> str:
    """Lowercase and clean special symbols while preserving standard alphanumeric chars."""
    if not text:
        return ""
    text = text.lower().strip()
    
    # Normalize common abbreviations
    text = re.sub(r"\bb\.?tech\b", "btech", text)
    text = re.sub(r"\bb\.?com\b", "bcom", text)
    text = re.sub(r"\bb\.?c\.?a\b", "bca", text)
    text = re.sub(r"\bm\.?c\.?a\b", "mca", text)
    text = re.sub(r"\bm\.?b\.?a\b", "mba", text)
    text = re.sub(r"\bb\.?b\.?a\b", "bba", text)

    # Remove punctuations except word chars
    text = re.sub(r"[^\w\s]", " ", text)
    # Remove multiple spaces
    text = re.sub(r"\s+", " ", text).strip()
    return text

def tokenize(text: str) -> list[str]:
    """Tokenize cleaned string."""
    cleaned = clean_text(text)
    if not cleaned:
        return []
    try:
        tokens = word_tokenize(cleaned)
    except Exception:
        tokens = cleaned.split()
    return tokens

def preprocess_text(text: str, remove_stopwords: bool = True, lemmatize: bool = True) -> str:
    """
    FR-7: Complete preprocessing pipeline:
    Lowercase -> Remove punctuation -> Tokenize -> Remove stop words (preserving key tokens) -> Lemmatize
    """
    tokens = tokenize(text)
    if not tokens:
        return ""

    normalized_tokens = []
    for token in tokens:
        mapped = HINGLISH_MAP.get(token, token)
        
        # Stopword filtering
        if remove_stopwords:
            if mapped in _STOPWORDS and mapped not in PRESERVED_WORDS:
                continue
                
        # Lemmatization
        if lemmatize and _LEMMATIZER:
            try:
                lemma = _LEMMATIZER.lemmatize(mapped)
            except Exception:
                lemma = mapped
        else:
            lemma = mapped

        normalized_tokens.append(lemma)

    return " ".join(normalized_tokens)
