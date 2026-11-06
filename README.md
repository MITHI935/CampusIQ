# CampusIQ — AI College Enquiry Chatbot & Administration System

[![Python 3.10+](https://img.shields.io/badge/python-3.10+-blue.svg)](https://www.python.org/downloads/)
[![Flask 3.0+](https://img.shields.io/badge/flask-3.0+-green.svg)](https://flask.palletsprojects.com/)
[![scikit-learn](https://img.shields.io/badge/scikit--learn-1.4+-orange.svg)](https://scikit-learn.org/)
[![Tests Passing](https://img.shields.io/badge/pytest-19%20passed-success.svg)](https://docs.pytest.org/)

**CampusIQ** is an end-to-end, web-based AI assistant built according to the **College Enquiry Chatbot PRD and SRS** specifications. It provides prospective students, current students, and parents with 24/7 instant answers on courses, admissions, eligibility, fee structures, scholarships, hostels, and placements.

The system understands natural language in **English and Hinglish**, maintains conversational context memory across follow-up queries, features smart fallback with admission helpline integration, and offers non-technical college staff an **Admin Control Panel** for live knowledge base updates, 1-click model retraining, fallback queries resolution, and interactive analytics dashboards.

---

## 🌟 Key Features & Requirements Matrix

| ID | Feature | Specification (PRD / SRS) | Status |
|---|---|---|---|
| **FR-1** | Chat Interface | Welcome message, responsive chat window, quick-reply chips | ✅ Implemented |
| **FR-2** | Free-text Input | Accepts natural language questions up to 300 characters | ✅ Implemented |
| **FR-3** | Typing Indicator | Animated visual indicator while model processes response | ✅ Implemented |
| **FR-4** | Message History | User & bot speech bubbles with real-time timestamps | ✅ Implemented |
| **FR-5** | Restart Chat | 1-click option to clear context memory and reset conversation | ✅ Implemented |
| **FR-6** | Answer Feedback | Thumbs up / down rating on every bot answer | ✅ Implemented |
| **FR-7** | Text Preprocessing | Lowercasing, punctuation stripping, tokenization, lemmatization | ✅ Implemented |
| **FR-8** | Intent Classification | TF-IDF + Logistic Regression with confidence scoring | ✅ Implemented |
| **FR-9** | Entity Extraction | Extracts courses (BCA, B.Tech CSE/ECE, MCA, MBA, BBA, B.Com) & topics | ✅ Implemented |
| **FR-10**| Answer Retrieval | Fetches course-specific or general answer matching intent & entity | ✅ Implemented |
| **FR-11**| Fallback System | If confidence < 0.55 or out-of-domain, routes to college office helpline | ✅ Implemented |
| **FR-12**| Context Memory | Remembers referenced course across multi-turn follow-up questions | ✅ Implemented |
| **FR-13**| Hinglish Support | Understands colloquial phrasing (*"fees kitna hai"*, *"kaisa course hai"*) | ✅ Implemented |
| **FR-14**| Polite Greetings | Full handling of greetings, gratitude, and goodbye intents | ✅ Implemented |
| **FR-15**| Fuzzy Matching | RapidFuzz typo tolerance for course names and phrases | ✅ Implemented |
| **FR-16**| Knowledge Base | Comprehensive real college data for 7 degree programs | ✅ Implemented |
| **FR-18**| Timestamps | Last updated timestamp on all answers | ✅ Implemented |
| **FR-19**| Admin Login | Secure session-based authentication with Werkzeug hashed passwords | ✅ Implemented |
| **FR-20**| KB CRUD Panel | Staff can add/edit/delete intents, phrases, and answers without code | ✅ Implemented |
| **FR-21**| Unanswered List | Real-time queue of questions that triggered fallback | ✅ Implemented |
| **FR-22**| 1-Click Convert | Convert unhandled query directly into an intent training phrase | ✅ Implemented |
| **FR-23**| Web Retrain | 1-click model retraining directly from the Admin dashboard | ✅ Implemented |
| **FR-24**| Export Chat Logs | Direct CSV export of all user sessions, queries, intents & feedback | ✅ Implemented |
| **FR-26**| Analytics Dashboard| Total chats, top 10 questions, intent distribution, satisfaction rate | ✅ Implemented |
| **FR-27**| Volume Charts | Interactive Chart.js daily conversation traffic visualization | ✅ Implemented |
| **FR-28**| Multilingual Input | Native English and Hinglish understanding | ✅ Implemented |
| **FR-29**| Multilingual Toggle| Language switch for answers in English, Hindi (हिंदी), and Assamese (অসমীয়া) | ✅ Implemented |
| **F-12** | Voice Input | Web Speech API microphone integration for hands-free queries | ✅ Implemented |

---

## 🏛️ System Architecture

```
User Browser (Visitor Chat UI / Admin Panel)
                     │
                     ▼
           Flask REST API & Routes
                     │
         ┌───────────┴───────────┐
         ▼                       ▼
  NLP Engine               SQLite Database (campusiq.db)
  ├── Preprocessor         ├── admins
  ├── RapidFuzz Matcher    ├── intents & patterns
  ├── TF-IDF Vectorizer    ├── answers (multilingual & course-specific)
  ├── Logistic Classifier  ├── courses & fees
  ├── Entity Extractor     ├── deadlines
  └── Context Manager      ├── chat_logs & feedback
                           └── unanswered queries
```

---

## 📂 Project Structure

```
CampusIQ/
├── app.py                      # Flask backend, REST API endpoints, Admin routing
├── config.py                   # Central configuration & admission office contact
├── train_model.py              # Database seeding and offline model training script
├── requirements.txt            # Python dependencies
├── campusiq.db                 # SQLite database (auto-generated)
├── models/
│   ├── __init__.py
│   ├── database.py             # Schema definition, CRUD helpers & feedback logging
│   └── seed_data.py            # 16 intents, 260+ phrases, courses & multilingual answers
├── nlp/
│   ├── __init__.py
│   ├── preprocessor.py         # Lemmatizer, tokenizer & Hinglish normalizer
│   ├── entity_extractor.py     # Fuzzy & canonical course entity extraction
│   ├── classifier.py           # Scikit-learn pipeline & semantic cosine OOD rejection
│   ├── context_manager.py      # Multi-turn session memory tracker
│   ├── response_generator.py   # Core dialogue response engine
│   └── model_artifacts.pkl     # Serialized vectorizer, model & phrase index
├── static/
│   ├── css/
│   │   ├── style.css           # Visitor UI stylesheet (responsive, clean typography)
│   │   └── admin.css           # Admin dashboard stylesheet (KPI cards, charts, tables)
│   └── js/
│       ├── chat.js             # Chat client, speech-to-text, thumbs rating, quick replies
│       └── admin.js            # Chart.js visualizations, KB CRUD & 1-click retrain
├── templates/
│   ├── index.html              # Visitor chat application
│   ├── admin_login.html        # Secure staff login interface
│   └── admin_dashboard.html    # Analytics, KB management, and unanswered queries
└── tests/
    ├── __init__.py
    ├── test_nlp.py             # Unit tests for preprocessing, fuzzy matching & accuracy
    ├── test_context.py         # Multi-turn context memory & session isolation tests
    ├── test_fallback.py        # Out-of-domain rejection & threshold tests
    └── test_api.py             # API endpoints, security, CSRF & latency benchmark
```

---

## 🚀 Getting Started

### 1. Prerequisites
- Python 3.10, 3.11, or 3.12
- Pip package manager

### 2. Installation
Clone or navigate to the project directory:
```bash
cd CampusIQ
```

Install the dependencies:
```bash
pip install -r requirements.txt
```

### 3. Initialize Database & Train Model
Run the setup script to seed the database and train the initial NLP model:
```bash
python train_model.py
```
*Output: Seeds all courses, fees, deadlines, and trains 260+ phrases across 16 intents with 100% initial accuracy.*

### 4. Launch the Web Application
```bash
python app.py
```
Open your browser and navigate to:
- **Student Chatbot**: `http://localhost:5000/`
- **Staff Admin Dashboard**: `http://localhost:5000/admin`

---

## 🔐 Default Admin Credentials

- **Username**: `admin`
- **Password**: `admin123`

*Passwords are securely hashed using Werkzeug PBKDF2 with salt.*

---

## 🧪 Running the Automated Test Suite

Run the full pytest suite:
```bash
pytest -v
```

### Verified Test Summary:
- ✅ `test_clean_text` & `test_hinglish_preprocessing`: Validates tokenization, stopword preservation, and slang normalization.
- ✅ `test_entity_extraction_exact` & `test_entity_extraction_fuzzy_typo`: Proves tolerance for misspelled queries (*"bcaaa"*, *"mbba"*).
- ✅ `test_held_out_accuracy`: Tests 20 held-out evaluation questions; exceeds the **85% accuracy requirement**.
- ✅ `test_single_session_context_followup` & `test_course_context_switch`: Tests multi-turn dialogue memory (UC-2).
- ✅ `test_session_isolation`: Ensures multiple simultaneous student sessions do not collide.
- ✅ `test_unrelated_questions_trigger_fallback`: Out-of-domain questions correctly route to office contact details.
- ✅ `test_sql_injection_resilience`: Input sanitization protects database integrity.
- ✅ `test_response_time_performance`: Average response latency is **< 0.15 seconds**, easily beating the **< 2.0s requirement**.

---

## 📋 5-Minute Evaluation Demo Script

Follow this script during project evaluations to showcase every requirement:

1. **Quick-Reply Buttons**:
   - Open `http://localhost:5000/`.
   - Click the chip **"Courses Offered"** to view available UG/PG degrees.

2. **Entity & Fee Answering (English & Hinglish)**:
   - Type: `How much is the BCA fee?`
   - Observe exact fee breakdown (₹65,000/yr tuition + ₹35,000 hostel).
   - Type in Hinglish: `BCA fees kitna hai`
   - Observe identical accurate intent resolution.

3. **Context Memory Follow-up (FR-12 / UC-2)**:
   - Ask: `Tell me about MCA`
   - Follow-up with: `What is the eligibility?`
   - Observe that the bot knows you mean **MCA eligibility** without repeating the course name!

4. **Fuzzy Typo Tolerance (FR-15)**:
   - Type: `cost of bcaaa course`
   - Observe that fuzzy matching correctly identifies **BCA**.

5. **Fallback to Admission Helpline (FR-11 / UC-1 Alternate Flow)**:
   - Type an out-of-domain question: `Who won the cricket match?`
   - Notice the bot politely routes to the College Admission Office helpline (+91-98765-43210 / admissions@campusiq.edu.in) and logs it.

6. **Admin Panel & 1-Click Model Retraining (FR-20, FR-22, FR-23)**:
   - Open `http://localhost:5000/admin` and sign in (`admin` / `admin123`).
   - View the live **KPI cards** and **Chart.js** graphs (Chat volume and intent distribution).
   - Navigate to **"Unanswered Queries"**: Notice the query *"Who won the cricket match?"* is listed!
   - Navigate to **"Knowledge Base"**: Click **"Edit Answer"** on any intent, change the text, and save. The answer updates live with zero downtime.
   - Click **"⚡ Retrain NLP Model"** to retrain the model live in under 2 seconds.
   - Click **"📥 Export CSV"** to download all conversation logs for college reporting.

---

## 📜 License
Developed for Summer Project Evaluation. Free and Open-Source under the MIT License.
