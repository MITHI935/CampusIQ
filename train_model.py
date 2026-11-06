"""
Train and initialize the CampusIQ Database and NLP Model.
Run this script to reset/initialize the database and build the model artifacts.
"""
from models.database import init_db
from nlp.classifier import classifier

def main():
    print("=" * 60)
    print("Initializing CampusIQ Database and Seeding Data...")
    init_db(force_reseed=True)
    print("Database initialized successfully.")

    print("Training NLP Intent Classifier...")
    stats = classifier.train_from_db()
    print(f"Training Complete! Stats:")
    print(f" - Total Samples Trained: {stats['samples']}")
    print(f" - Unique Intents: {stats['intents_count']}")
    print(f" - Training Accuracy: {stats['training_accuracy']}%")
    print("=" * 60)

if __name__ == "__main__":
    main()
