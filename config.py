import os

BASE_DIR = os.path.abspath(os.path.dirname(__file__))

class Config:
    SECRET_KEY = os.environ.get("SECRET_KEY", "campusiq-super-secret-key-2026")
    DATABASE_PATH = os.path.join(BASE_DIR, "campusiq.db")
    MODEL_PATH = os.path.join(BASE_DIR, "nlp", "model_artifacts.pkl")
    CONFIDENCE_THRESHOLD = 0.55
    DEFAULT_ADMIN_USER = "admin"
    DEFAULT_ADMIN_PASS = "admin123"
    
    COLLEGE_NAME = "National Institute of Science & Technology (CampusIQ Partner)"
    OFFICE_CONTACT = {
        "phone": "+91-98765-43210 / +91-0361-2345678",
        "email": "admissions@campusiq.edu.in",
        "helpdesk": "helpdesk@campusiq.edu.in",
        "office_hours": "Monday to Saturday, 9:00 AM – 5:00 PM IST",
        "address": "Admission Block, CampusIQ University Road, Guwahati, Assam - 781039"
    }
