import os
import pickle
import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import Pipeline
from sklearn.metrics.pairwise import cosine_similarity
from rapidfuzz import process, fuzz

from config import Config
from nlp.preprocessor import preprocess_text, clean_text
from models.database import get_db_connection

class IntentClassifier:
    def __init__(self, model_path: str = None):
        self.model_path = model_path or Config.MODEL_PATH
        self.pipeline: Pipeline | None = None
        self.intents: list[str] = []
        self.training_phrases: dict[str, str] = {} # phrase -> intent_name
        self.train_matrix = None
        self.train_labels: list[str] = []
        self.load_model()

    def train_from_db(self) -> dict:
        """
        Fetch all patterns and intents from the database, train TF-IDF + LogisticRegression pipeline,
        and save model artifacts to disk.
        """
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute("""
            SELECT p.phrase, i.name as intent_name
            FROM patterns p
            JOIN intents i ON p.intent_id = i.id
        """)
        rows = cursor.fetchall()
        conn.close()

        if not rows:
            raise ValueError("No training patterns found in database.")

        texts = []
        labels = []
        training_phrases = {}

        for row in rows:
            phrase = row["phrase"].strip()
            intent = row["intent_name"].strip()
            preprocessed = preprocess_text(phrase)
            if preprocessed:
                texts.append(preprocessed)
                labels.append(intent)
                training_phrases[clean_text(phrase)] = intent

        # TF-IDF + Logistic Regression
        pipeline = Pipeline([
            ("tfidf", TfidfVectorizer(ngram_range=(1, 2), sublinear_tf=True, min_df=1)),
            ("clf", LogisticRegression(C=10.0, max_iter=1000, random_state=42))
        ])

        pipeline.fit(texts, labels)
        self.pipeline = pipeline
        self.intents = list(pipeline.named_steps["clf"].classes_)
        self.training_phrases = training_phrases
        self.train_labels = labels
        self.train_matrix = pipeline.named_steps["tfidf"].transform(texts)

        # Save artifacts
        os.makedirs(os.path.dirname(self.model_path), exist_ok=True)
        artifacts = {
            "pipeline": self.pipeline,
            "intents": self.intents,
            "training_phrases": self.training_phrases,
            "train_matrix": self.train_matrix,
            "train_labels": self.train_labels
        }
        with open(self.model_path, "wb") as f:
            pickle.dump(artifacts, f)

        # Calculate training accuracy
        preds = pipeline.predict(texts)
        acc = float(np.mean(preds == np.array(labels)))

        return {
            "status": "success",
            "samples": len(texts),
            "intents_count": len(self.intents),
            "training_accuracy": round(acc * 100, 2)
        }

    def load_model(self):
        """Load trained pipeline and patterns from pickle file if exists."""
        if os.path.exists(self.model_path):
            try:
                with open(self.model_path, "rb") as f:
                    artifacts = pickle.load(f)
                    self.pipeline = artifacts.get("pipeline")
                    self.intents = artifacts.get("intents", [])
                    self.training_phrases = artifacts.get("training_phrases", {})
                    self.train_matrix = artifacts.get("train_matrix")
                    self.train_labels = artifacts.get("train_labels", [])
            except Exception as e:
                print(f"Warning: Failed to load model from {self.model_path}: {e}")
                self.pipeline = None

    def predict(self, raw_text: str) -> tuple[str, float]:
        """
        Classifies user query into (intent, confidence).
        Employs fuzzy matching, TF-IDF probability, and semantic cosine similarity for OOD rejection.
        """
        if not raw_text or not raw_text.strip():
            return ("fallback", 0.0)

        cleaned = clean_text(raw_text)
        preprocessed = preprocess_text(raw_text)

        # 1. High-confidence Fuzzy Matching check with training phrases (Handles typos FR-15)
        if self.training_phrases:
            best_match, score, _ = process.extractOne(
                cleaned, 
                list(self.training_phrases.keys()), 
                scorer=fuzz.ratio
            )
            if score >= 90:
                matched_intent = self.training_phrases[best_match]
                return (matched_intent, round(score / 100.0, 3))

        if self.pipeline is None:
            self.train_from_db()

        if not preprocessed:
            return ("fallback", 0.0)

        # Transform vector
        tfidf = self.pipeline.named_steps["tfidf"]
        query_vec = tfidf.transform([preprocessed])
        nnz = query_vec.nnz
        words_count = len(raw_text.split())

        # If user query has zero college vocabulary terms, immediately send to fallback
        if nnz == 0:
            return ("fallback", 0.0)

        # If multi-word query (>= 4 words) only matched 1 generic word (e.g. "how do i fly rocket to mars")
        if nnz <= 1 and words_count >= 4:
            return ("fallback", 0.15)

        # Model predicted probabilities
        probs = self.pipeline.predict_proba([preprocessed])[0]
        max_idx = np.argmax(probs)
        best_intent = self.intents[max_idx]
        confidence = float(probs[max_idx])

        # Semantic cosine similarity check with training samples of that intent (OOD Detection)
        if self.train_matrix is not None and len(self.train_labels) > 0:
            # Indices belonging to the predicted intent
            intent_indices = [i for i, label in enumerate(self.train_labels) if label == best_intent]
            if intent_indices:
                intent_submatrix = self.train_matrix[intent_indices]
                cos_sims = cosine_similarity(query_vec, intent_submatrix)[0]
                max_cos = float(np.max(cos_sims))
                # If maximum cosine similarity with any phrase of this intent is very weak (< 0.22)
                # and query has more than 3 words, reject as out-of-domain fallback
                if max_cos < 0.22 and words_count >= 4:
                    return ("fallback", round(max_cos, 3))

        # Check partial fuzzy boost for short conversational inputs
        if confidence < Config.CONFIDENCE_THRESHOLD and self.training_phrases:
            best_match, token_score, _ = process.extractOne(
                cleaned, 
                list(self.training_phrases.keys()), 
                scorer=fuzz.partial_ratio
            )
            if token_score >= 88:
                matched_intent = self.training_phrases[best_match]
                confidence = max(confidence, round(token_score / 120.0, 3))
                if matched_intent == best_intent:
                    confidence = min(0.95, confidence + 0.15)
                else:
                    best_intent = matched_intent

        return (best_intent, round(confidence, 3))

# Global classifier instance
classifier = IntentClassifier()
