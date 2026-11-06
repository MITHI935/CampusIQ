
"""
Seed data for CampusIQ Knowledge Base and Model Training
Includes 16 intents with 16+ training phrases each (English & Hinglish),
comprehensive college courses, fee breakdown, deadlines, and multilingual answers.
"""

COURSES_DATA = [
    {
        "name": "BCA",
        "full_name": "Bachelor of Computer Applications",
        "duration": "3 Years (6 Semesters)",
        "eligibility": "10+2 with Mathematics/Computer Science or equivalent with minimum 50% aggregate marks (45% for reserved categories).",
        "seats": 120,
        "department": "Department of Computer Applications & IT",
        "tuition_per_year": 65000,
        "hostel_per_year": 35000,
        "other_per_year": 10000,
        "syllabus_highlight": "Data Structures, Python, Web Development, Cloud Computing, Database Systems, Software Engineering."
    },
    {
        "name": "B.Tech CSE",
        "full_name": "Bachelor of Technology in Computer Science & Engineering",
        "duration": "4 Years (8 Semesters)",
        "eligibility": "10+2 with Physics, Chemistry, and Mathematics (PCM) with minimum 60% aggregate and valid JEE Main/State CET score.",
        "seats": 180,
        "department": "School of Engineering & Technology",
        "tuition_per_year": 120000,
        "hostel_per_year": 40000,
        "other_per_year": 15000,
        "syllabus_highlight": "Algorithms, Operating Systems, AI/ML, Full Stack, Compiler Design, Distributed Systems, IoT."
    },
    {
        "name": "B.Tech ECE",
        "full_name": "Bachelor of Technology in Electronics & Communication Engineering",
        "duration": "4 Years (8 Semesters)",
        "eligibility": "10+2 with PCM with minimum 55% aggregate marks and valid JEE Main/State CET score.",
        "seats": 120,
        "department": "School of Engineering & Technology",
        "tuition_per_year": 110000,
        "hostel_per_year": 40000,
        "other_per_year": 15000,
        "syllabus_highlight": "VLSI Design, Embedded Systems, Signal Processing, Digital Communication, Microcontrollers, Wireless Networks."
    },
    {
        "name": "MCA",
        "full_name": "Master of Computer Applications",
        "duration": "2 Years (4 Semesters)",
        "eligibility": "BCA / B.Sc (IT/CS) / B.Tech or graduation with Mathematics at 10+2 or degree level with at least 50% marks.",
        "seats": 60,
        "department": "Department of Computer Applications & IT",
        "tuition_per_year": 85000,
        "hostel_per_year": 35000,
        "other_per_year": 12000,
        "syllabus_highlight": "Advanced Algorithms, Cloud Computing, Machine Learning, Cyber Security, DevOps, Enterprise Java & Node."
    },
    {
        "name": "MBA",
        "full_name": "Master of Business Administration",
        "duration": "2 Years (4 Semesters)",
        "eligibility": "Graduation in any discipline with minimum 50% marks and valid CAT / MAT / CMAT / XAT score.",
        "seats": 90,
        "department": "School of Business & Management",
        "tuition_per_year": 95000,
        "hostel_per_year": 40000,
        "other_per_year": 15000,
        "syllabus_highlight": "Financial Analytics, Digital Marketing, Human Resource Strategy, Operations & Supply Chain, Business Analytics."
    },
    {
        "name": "BBA",
        "full_name": "Bachelor of Business Administration",
        "duration": "3 Years (6 Semesters)",
        "eligibility": "10+2 from any recognized board with minimum 50% aggregate marks.",
        "seats": 90,
        "department": "School of Business & Management",
        "tuition_per_year": 55000,
        "hostel_per_year": 35000,
        "other_per_year": 8000,
        "syllabus_highlight": "Principles of Management, Marketing, Business Law, Entrepreneurship, Financial Accounting, HRM."
    },
    {
        "name": "B.Com",
        "full_name": "Bachelor of Commerce (Honours)",
        "duration": "3 Years (6 Semesters)",
        "eligibility": "10+2 in Commerce or Science/Arts stream with Mathematics/Economics and minimum 50% marks.",
        "seats": 100,
        "department": "Department of Commerce",
        "tuition_per_year": 45000,
        "hostel_per_year": 35000,
        "other_per_year": 7000,
        "syllabus_highlight": "Corporate Accounting, Income Tax, Cost Management, Auditing, Banking & Insurance, Business Economics."
    }
]

DEADLINES_DATA = [
    {"event": "Online Application Opening Date", "date": "15th April 2026", "course": "All Courses"},
    {"event": "Last Date for Early Bird Application", "date": "31st May 2026", "course": "All Courses"},
    {"event": "Entrance Exam (CampusIQ-CET)", "date": "15th June 2026", "course": "BCA, MCA, B.Tech"},
    {"event": "First Merit List & Counselling Round 1", "date": "25th June 2026", "course": "All Courses"},
    {"event": "Second Counselling Round", "date": "10th July 2026", "course": "All Courses"},
    {"event": "Commencement of Academic Session", "date": "1st August 2026", "course": "All Courses"}
]

INTENTS_DATA = [
    {
        "name": "greeting",
        "description": "User greets the chatbot",
        "patterns": [
            "hi", "hello", "hey", "hey there", "good morning", "good afternoon",
            "good evening", "namaste", "halo", "kemon acho", "ram ram", "satsriakal",
            "hello bot", "hi campus assistant", "is anyone there", "start chat",
            "hey campus iq", "greeting"
        ],
        "answers": {
            "en": "Hello! Welcome to CampusIQ, your 24/7 college enquiry assistant. How can I help you today? You can ask me about courses, fees, admissions, scholarships, hostels, and placements.",
            "hi": "नमस्ते! कैम्पसआईक्यू (CampusIQ) में आपका स्वागत है। मैं आपकी क्या मदद कर सकता हूँ? आप मुझसे कोर्स, फीस, प्रवेश प्रक्रिया, छात्रवृत्ति और हॉस्टल के बारे में पूछ सकते हैं।",
            "as": "নমস্কাৰ! CampusIQ লৈ আপোনাক স্বাগতম। মই আপোনাক কিদৰে সহায় কৰিব পাৰোঁ? আপুনি পাঠ্যক্ৰম, মাচুল, নামভৰ্তি, বৃত্তি আৰু হোষ্টেল সম্পৰ্কে সুধিব পাৰে।"
        }
    },
    {
        "name": "about_college",
        "description": "General information about college, campus, location, and accreditation",
        "patterns": [
            "tell me about the college", "where is it located", "college address", "about campus",
            "college kaisa hai", "college details", "give me info about your college",
            "tell me about campus", "where is college situated", "kaha hai college",
            "college location", "accreditation and ranking", "is college recognized",
            "naac grade", "affiliations", "overview of college", "history of college"
        ],
        "answers": {
            "en": "Our college is NAAC 'A+' accredited and affiliated with the State Central University, recognized by AICTE & UGC. Established in 2002, the campus spans 35 green acres with modern smart classrooms, advanced computer labs, central library, sports complex, and Wi-Fi across campus. Location: Campus Road, Guwahati, Assam.",
            "hi": "हमारा कॉलेज NAAC 'A+' मान्यता प्राप्त और राज्य विश्वविद्यालय से संबद्ध है, जिसे AICTE और UGC द्वारा मान्यता मिली है। यह 35 एकड़ के हरे-भरे परिसर में स्थित है, जिसमें स्मार्ट क्लासरूम, आधुनिक लैब, केंद्रीय पुस्तकालय और खेल परिसर हैं। पता: गुवाहाटी, असम।",
            "as": "আমাৰ মহাবিদ্যালয়খন NAAC 'A+' প্ৰাপ্ত আৰু ৰাজ্যিক বিশ্ববিদ্যালয়ৰ সৈতে সংযুক্ত, AICTE আৰু UGC দ্বাৰা অনুমোদিত। ৩৫ একৰৰ সেউজ চৌহদত আধুনিক শ্ৰেণীকোঠা, কম্পিউটাৰ লেব আৰু পুথিভঁৰাল আছে। ঠিকনা: গুৱাহাটী, অসম।"
        }
    },
    {
        "name": "list_courses",
        "description": "Inquiring about available programs, degrees, and branches",
        "patterns": [
            "what courses do you offer", "available programs", "list of branches", "courses available",
            "kaunse course hai", "programs offered", "degree options", "undergraduate and postgraduate courses",
            "which courses can i study", "course list", "what can i study here", "all courses",
            "subjects offered", "bachelor programs", "master programs", "degrees available"
        ],
        "answers": {
            "en": "We offer top UG and PG programs:\n• B.Tech (CSE, ECE) - 4 Years\n• BCA (Bachelor of Computer Applications) - 3 Years\n• MCA (Master of Computer Applications) - 2 Years\n• MBA (Finance, Marketing, HR, Analytics) - 2 Years\n• BBA (Bachelor of Business Administration) - 3 Years\n• B.Com (Honours) - 3 Years\n\nWhich course would you like to know more about?",
            "hi": "हम निम्नलिखित प्रमुख यूजी और पीजी पाठ्यक्रम प्रदान करते हैं:\n• बी.टेक (CSE, ECE) - 4 वर्ष\n• बीसीए (BCA) - 3 वर्ष\n• एमसीए (MCA) - 2 वर्ष\n• एमबीए (MBA) - 2 वर्ष\n• बीबीए (BBA) - 3 वर्ष\n• बी.कॉम (B.Com Hons) - 3 वर्ष\n\nआप किस कोर्स के बारे में जानना चाहते हैं?",
            "as": "আমি নিম্নলিখিত স্নাতক আৰু স্নাতকোত্তৰ পাঠ্যক্ৰম আগবঢ়াওঁ:\n• B.Tech (CSE, ECE) - ৪ বছৰ\n• BCA - ৩ বছৰ\n• MCA - ২ বছৰ\n• MBA - ২ বছৰ\n• BBA - ৩ বছৰ\n• B.Com (Honours) - ৩ বছৰ\n\nআপুনি কোনটো পাঠ্যক্ৰমৰ বিষয়ে অধিক জানিব বিচাৰে?"
        }
    },
    {
        "name": "course_details",
        "description": "Details about a specific course, duration, department, and curriculum",
        "patterns": [
            "tell me about bca", "bca syllabus", "btech cse details", "mca course details",
            "mba curriculum", "tell me about this course", "what is taught in bca",
            "bca kaisa course hai", "course duration and subjects", "curriculum highlights",
            "bcom details", "bba syllabus", "course structure", "department details",
            "btech syllabus", "tell me more about the program", "i want to know about mca",
            "i want to know about bca", "i want to know about mba", "know about course",
            "tell me about course", "course info", "information about mca", "details of bca"
        ],
        "answers": {
            "en": "All our degree programs follow updated industry-aligned NEP curriculums with hands-on practical lab sessions, mandatory industry internships, and capstone projects. For specific course syllabus and details, mention the course name (e.g. 'Tell me about BCA' or 'B.Tech CSE details').",
            "hi": "हमारे सभी डिग्री प्रोग्राम उद्योग-अनुकूल और NEP आधारित पाठ्यक्रम का पालन करते हैं। इसमें प्रैक्टिकल लैब, इंटर्नशिप और लाइव प्रोजेक्ट शामिल हैं। किसी विशेष कोर्स की जानकारी के लिए कोर्स का नाम लिखें (जैसे 'BCA syllabus' या 'MBA details')।",
            "as": "আমাৰ সকলো পাঠ্যক্ৰম উদ্যোগ-উপযোগী আৰু আধুনিক শিক্ষানীতি অনুসৰি প্ৰস্তুত কৰা হৈছে। নিৰ্দিষ্ট পাঠ্যক্ৰমৰ তথ্যৰ বাবে পাঠ্যক্ৰমটোৰ নাম উল্লেখ কৰক।"
        }
    },
    {
        "name": "eligibility",
        "description": "Eligibility criteria, qualifications, percentage, and entrance requirements",
        "patterns": [
            "who can apply for bca", "eligibility for bcom", "eligibility criteria", "12th marks required",
            "kitna percentage chahiye", "admission eligibility", "am i eligible", "marks needed for btech",
            "eligibility for admission", "qualification required", "minimum marks for bca",
            "entrance exam eligibility", "can commerce student apply for bca", "eligibility condition",
            "criteria for mba", "who is eligible to apply"
        ],
        "answers": {
            "en": "General Eligibility Criteria:\n• BCA / BBA / B.Com: 10+2 with minimum 50% marks (45% for SC/ST).\n• B.Tech (CSE/ECE): 10+2 with PCM minimum 60% and JEE Main/State CET.\n• MCA: Graduation (BCA/B.Sc/B.Tech) with minimum 50% marks.\n• MBA: Any graduation with 50% marks + CAT/MAT/CMAT score.\nAsk for any specific course to see its exact criteria!",
            "hi": "पात्रता मानदंड:\n• BCA / BBA / B.Com: 10+2 में कम से कम 50% अंक (SC/ST के लिए 45%)।\n• B.Tech: 10+2 PCM में न्यूनतम 60% अंक और JEE/CET स्कोर।\n• MCA: संबंधित विषय में स्नातक 50% अंकों के साथ।\n• MBA: किसी भी विषय में 50% के साथ ग्रेजुएशन और CAT/MAT स्कोर।",
            "as": "সাধাৰণ যোগ্যতা:\n• BCA / BBA / B.Com: 10+2 ত ৫০% নম্বৰ।\n• B.Tech: PCM ত ৬০% আৰু JEE/CET নম্বৰ।\n• MCA/MBA: স্নাতক পৰ্যায়ত ৫০% নম্বৰ। বিশেষ পাঠ্যক্ৰমৰ বাবে নাম উল্লেখ কৰক।"
        }
    },
    {
        "name": "fees",
        "description": "Fee structure, tuition fee, hostel fee, payment modes, and costs",
        "patterns": [
            "bca fee", "how much is the course cost", "fees kitna hai", "cost of bca course",
            "fee structure", "btech fees", "mca fees", "hostel and tuition fee",
            "fees kitni lagegi", "semester fee", "annual fees", "total cost of degree",
            "fees for mba", "bcom fees details", "kitna kharcha aayega", "fee schedule"
        ],
        "answers": {
            "en": "Annual Tuition Fees:\n• BCA: ₹65,000 / year\n• B.Tech CSE: ₹1,20,000 / year\n• B.Tech ECE: ₹1,10,000 / year\n• MCA: ₹85,000 / year\n• MBA: ₹95,000 / year\n• BBA: ₹55,000 / year\n• B.Com: ₹45,000 / year\nFees can be paid per semester in installments. Hostel fee is ₹35,000 - ₹40,000/year extra.",
            "hi": "वार्षिक ट्यूशन फीस:\n• BCA: ₹65,000 / वर्ष\n• B.Tech CSE: ₹1,20,000 / वर्ष\n• MCA: ₹85,000 / वर्ष\n• MBA: ₹95,000 / वर्ष\n• BBA: ₹55,000 / वर्ष\n• B.Com: ₹45,000 / वर्ष\nफीस सेमेस्टर अनुसार किश्तों में दी जा सकती है। हॉस्टल फीस ₹35,000 - ₹40,000 प्रति वर्ष अलग से है।",
            "as": "বাৰ্ষিক শিক্ষাদান মাচুল:\n• BCA: ₹৬৫,০০০ / বছৰ\n• B.Tech CSE: ₹১,২০,০০০ / বছৰ\n• MCA: ₹৮৫,০০০ / বছৰ\n• MBA: ₹৯৫,০০০ / বছৰ\n• BBA: ₹৫৫,০০০ / বছৰ\n• B.Com: ₹৪৫,০০০ / বছৰ\nমাচুল কিস্তিত দিব পৰা যায়। হোষ্টেল মাচুল বাৰ্ষিক ₹৩৫,০০০ ৰ পৰা ₹৪০,০০০।"
        }
    },
    {
        "name": "admission_process",
        "description": "Application procedure, online registration, counseling, and enrollment steps",
        "patterns": [
            "how to apply", "admission procedure", "apply online", "admission kaise le",
            "steps for admission", "registration process", "admission form link", "how do i get admission",
            "application procedure for college", "admission process kya hai", "selection process",
            "direct admission", "how to enroll", "form filling process", "counselling process",
            "admission guide"
        ],
        "answers": {
            "en": "Admission Procedure (4 Simple Steps):\n1. Register online on the portal and fill in candidate details.\n2. Upload required academic certificates and photograph.\n3. Pay ₹1,000 application fee online.\n4. Merit list / Entrance counselling verification and seat confirmation.\nYou can also visit the admission desk on campus for on-the-spot verification.",
            "hi": "प्रवेश प्रक्रिया (४ आसान चरण):\n१. ऑनलाइन पोर्टल पर पंजीकरण करें और विवरण भरें।\n२. आवश्यक प्रमाण पत्र और फोटो अपलोड करें।\n३. ₹1,000 आवेदन शुल्क जमा करें।\n४. मेरिट सूची/काउंसलिंग और सीट कन्फर्मेशन।\nआप सीधे कॉलेज आकर भी एडमिशन डेस्क से फॉर्म भर सकते हैं।",
            "as": "নামভৰ্তিৰ প্ৰক্ৰিয়া:\n১. অনলাইন প'ৰ্টেলত পঞ্জীয়ন কৰক।\n২. নথি-পত্ৰ আপলোড কৰক।\n৩. ₹১,০০০ আবেদন মাচুল পৰিশোধ কৰক।\n৪. মেধা তালিকা আৰু নামভৰ্তি অনুমোদন।"
        }
    },
    {
        "name": "admission_dates",
        "description": "Important dates, application deadlines, counseling schedule, and session start",
        "patterns": [
            "last date to apply", "when does admission start", "admission deadlines", "last date kab hai",
            "entrance exam date", "important dates for admission", "form submission deadline",
            "when will classes start", "last date of form fill up", "counseling dates",
            "dates for 2026 admissions", "deadline to register", "cut off date", "admission schedule",
            "dates for entrance test", "closing date of application"
        ],
        "answers": {
            "en": "Important Admission Deadlines for 2026-27:\n• Online Applications Open: 15th April 2026\n• Last Date for Applications: 31st May 2026\n• Entrance Exam (CampusIQ-CET): 15th June 2026\n• 1st Merit List Announcement: 25th June 2026\n• Academic Session Begins: 1st August 2026",
            "hi": "महत्वपूर्ण तिथियाँ (2026-27 सत्र):\n• आवेदन शुरू होने की तिथि: 15 अप्रैल 2026\n• आवेदन की अंतिम तिथि: 31 मई 2026\n• प्रवेश परीक्षा: 15 जून 2026\n• पहली मेरिट सूची: 25 जून 2026\n• कक्षाएं शुरू: 1 अगस्त 2026",
            "as": "গুৰুত্বপূৰ্ণ তাৰিখসমূহ (২০২৬-২৭):\n• আবেদন আৰম্ভ: ১৫ এপ্ৰিল ২০২৬\n• আবেদনৰ শেষ তাৰিখ: ৩১ মে' ২০২৬\n• প্ৰৱেশ পৰীক্ষা: ১৫ জুন ২০২৬\n• প্ৰথম মেধা তালিকা: ২৫ জুন ২০২৬\n• নতুন পাঠদান আৰম্ভ: ১ আগষ্ট ২০২৬"
        }
    },
    {
        "name": "documents_required",
        "description": "List of certificates, marksheets, ID proof, and documents needed for verification",
        "patterns": [
            "documents needed for admission", "certificates required", "kon kon se document chahiye",
            "papers to submit", "documents list", "what documents should i bring",
            "verification certificates", "document checklist", "admit card and marksheet",
            "caste certificate required", "transfer certificate tc", "documents for verification",
            "photo and id proof needed", "documents mandatory for admission", "list of certificates"
        ],
        "answers": {
            "en": "Mandatory Documents Checklist for Admission:\n1. 10th & 12th Board Marksheet and Passing Certificates (Original + 3 copies)\n2. Graduation Marksheets & Degree (for PG applicants)\n3. Transfer Certificate (TC) & Migration Certificate\n4. Character Certificate from last attended institution\n5. Category / Caste Certificate (if applicable)\n6. Entrance Exam Scorecard (JEE/CET/CAT)\n7. 5 Passport size photographs & Aadhaar Card copy",
            "hi": "प्रवेश हेतु आवश्यक दस्तावेज़:\n१. 10वीं और 12वीं की मार्कशीट और पासिंग सर्टिफिकेट\n२. ग्रेजुएशन मार्कशीट (PG छात्रों के लिए)\n३. टीसी (TC) और माइग्रेशन सर्टिफिकेट\n४. चरित्र प्रमाण पत्र (Character Certificate)\n५. जाति प्रमाण पत्र (यदि लागू हो)\n६. प्रवेश परीक्षा स्कोरकार्ड (JEE/CAT आदि)\n७. 5 पासपोर्ट साइज फोटो और आधार कार्ड की प्रति",
            "as": "প্ৰয়োজনীয় নথি-পত্ৰ:\n১. দশম আৰু দ্বাদশ শ্ৰেণীৰ মাৰ্কশ্বীট আৰু উত্তীৰ্ণ প্ৰমাণপত্ৰ\n২. প্ৰব্ৰজন আৰু স্থানান্তৰ প্ৰমাণপত্ৰ (TC)\n৩. চৰিত্ৰ প্ৰমাণপত্ৰ\n৪. জাতি প্ৰমাণপত্ৰ (প্ৰযোজ্য হ'লে)\n৫. প্ৰৱেশ পৰীক্ষাৰ ফলাফল আৰু আধাৰ কাৰ্ড"
        }
    },
    {
        "name": "scholarships",
        "description": "Scholarships, fee concessions, government schemes, and financial assistance",
        "patterns": [
            "any scholarship", "fee concession", "financial aid", "merit scholarship",
            "scholarship milega kya", "scholarships available", "sports quota scholarship",
            "single girl child concession", "government scholarship for sc st obc",
            "economically weaker section ews scholarship", "scholarship criteria",
            "how to get fee discount", "financial assistance for students", "scholarship portal",
            "merit based waiver"
        ],
        "answers": {
            "en": "Scholarship Schemes Available:\n• Merit Scholarship: 100% tuition waiver for >95% in 12th; 50% waiver for >85%.\n• State/National Government Scholarships: Full support for SC/ST/OBC/EWS candidates via National Scholarship Portal.\n• Sports & Cultural Quota: Up to 50% tuition waiver for state/national medalists.\n• Single Girl Child & Defense Wards: Special 20% concession.\nApply directly through the scholarship cell during admission.",
            "hi": "छात्रवृत्ति योजनाएं:\n• मेरिट स्कॉलरशिप: 12वीं में 95% से अधिक पर 100% ट्यूशन फीस माफ़, 85% से अधिक पर 50% छूट।\n• सरकारी स्कॉलरशिप: SC/ST/OBC/EWS छात्रों के लिए राष्ट्रीय छात्रवृत्ति पोर्टल द्वारा पूरी सहायता।\n• खेल और रक्षा कोटा: पदक विजेताओं और रक्षा कर्मियों के बच्चों को विशेष 20-50% तक छूट।",
            "as": "বৃত্তি আঁচনিসমূহ:\n• মেধা বৃত্তি: ১২ শ্ৰেণীত ৯৫% ৰ ওপৰত পালে ১০০% মাচুল ৰেহাই; ৮৫% ৰ ওপৰত ৫০% ৰেহাই।\n• চৰকাৰী বৃত্তি: SC/ST/OBC/EWS বাবে সম্পূৰ্ণ সহায়।\n• খেলুৱৈ আৰু বিশেষ শাখাৰ ছাত্ৰ-ছাত্ৰীৰ বাবে বিশেষ সুবিধা।"
        }
    },
    {
        "name": "hostel",
        "description": "Hostel facilities, rooms, mess food, safety, rules, and accommodation charges",
        "patterns": [
            "hostel facility", "hostel fee", "room rent", "mess charges", "hostel hai kya",
            "accommodation details", "boys hostel", "girls hostel", "hostel rules and curfew",
            "mess food quality", "single or sharing rooms", "ac non ac rooms",
            "is hostel compulsory", "hostel admission process", "campus accommodation",
            "how to book hostel"
        ],
        "answers": {
            "en": "Hostel & Accommodation Details:\n• Separate secure hostels for Boys and Girls on campus with 24/7 CCTV and security.\n• Amenities: Wi-Fi, 24/7 power backup, RO drinking water, indoor games, gym, study halls.\n• Mess: Hygienic vegetarian and non-vegetarian balanced meal plans.\n• Charges: ₹35,000 to ₹40,000 per year (including lodging & food).\nRoom allotment is done on a first-come, first-served basis.",
            "hi": "हॉस्टल और रहने की सुविधा:\n• कैंपस के भीतर छात्र और छात्राओं के लिए अलग-अलग सुरक्षित हॉस्टल।\n• सुविधाएं: वाई-फाई, 24x7 बिजली बैकअप, आरओ पानी, जिम, स्टडी रूम।\n• मेस: स्वच्छ शाकाहारी और मांसाहारी भोजन की व्यवस्था।\n• शुल्क: ₹35,000 से ₹40,000 प्रति वर्ष (भोजन सहित)।",
            "as": "হোষ্টেলৰ সুবিধা:\n• ছাত্ৰ আৰু ছাত্ৰীৰ বাবে পৃথক আৰু সুৰক্ষিত হোষ্টেল (২৪/৭ সুৰক্ষা ব্যৱস্থা)।\n• ৱাই-ফাই, খোৱাপানী, জিম আৰু অধ্যয়ন কক্ষ।\n• নিৰামিষ আৰু আমিষ খাদ্যৰ সু-ব্যৱস্থা।\n• খৰচ: বছৰি ₹৩৫,০০০ ৰ পৰা ₹৪০,০০০।"
        }
    },
    {
        "name": "placements",
        "description": "Placement statistics, packages, top recruiters, internships, and career cell",
        "patterns": [
            "placement record", "top recruiters", "average package", "placement kaisa hai",
            "highest package", "companies visiting", "placement percentage", "campus placements",
            "internship opportunities", "placement cell", "salary packages", "highest salary offered",
            "tcs infosys google visit", "job placement record", "placement statistics 2025"
        ],
        "answers": {
            "en": "Placement Highlights (2025-26 Batch):\n• Overall Placement Rate: 92% across all technical and management programs.\n• Highest Package: ₹28.5 LPA (Offered by Microsoft & Amazon).\n• Average Package: ₹6.8 LPA.\n• Top Recruiters: TCS, Infosys, Wipro, Cognizant, HCL, Deloitte, ICICI Bank, Tech Mahindra.\n• Dedicated Corporate Resource Centre (CRC) providing pre-placement training and paid internships.",
            "hi": "प्लेसमेंट रिकॉर्ड:\n• कुल प्लेसमेंट दर: 92%\n• उच्चतम पैकेज (Highest Package): ₹28.5 लाख प्रति वर्ष\n• औसत पैकेज (Average Package): ₹6.8 लाख प्रति वर्ष\n• प्रमुख कंपनियाँ: TCS, Infosys, Wipro, Cognizant, Deloitte, ICICI Bank.\n• ट्रेनिंग और प्लेसमेंट सेल द्वारा छात्रों को इंटरव्यू और कोडिंग की विशेष तैयारी कराई जाती है।",
            "as": "নিয়োগ (Placement) তথ্য:\n• সামগ্ৰিক নিয়োগৰ হাৰ: ৯২%\n• সৰ্বোচ্চ পেকেজ: বছৰি ₹২৮.৫ লাখ টকা\n• গড় পেকেজ: বছৰি ₹৬.৮ লাখ টকা\n• প্ৰধান নিয়োগকাৰী: TCS, Infosys, Wipro, Cognizant, Deloitte আদি।"
        }
    },
    {
        "name": "facilities",
        "description": "Campus infrastructure, library, computer labs, sports, cafeteria, and medical",
        "patterns": [
            "library", "labs", "sports", "canteen", "wifi campus", "infrastructure",
            "campus facilities", "medical emergency facility", "auditorium", "gymnasium",
            "computer labs", "what facilities are available", "college campus infrastructure",
            "canteen food", "playground and sports facilities", "transport and bus facility"
        ],
        "answers": {
            "en": "Campus Facilities & Amenities:\n• Central Digital Library with 50,000+ volumes and IEEE / Springer e-journals.\n• 10 High-tech Computer Labs equipped with high-speed 1 Gbps internet.\n• Modern sports complex (Cricket ground, Football, Basketball, Badminton courts).\n• Multi-cuisine hygienic cafeteria & cafe.\n• 24/7 on-campus health clinic with doctor on call.\n• Fleet of 25 buses covering all major city routes.",
            "hi": "कैंपस की सुविधाएं:\n• 50,000+ पुस्तकों और ई-जर्नल्स वाला डिजिटल सेंट्रल पुस्तकालय।\n• 10 हाई-स्पीड इंटरनेट युक्त आधुनिक कंप्यूटर लैब्स।\n• खेल परिसर (क्रिकेट, फुटबॉल, बास्केटबॉल, बैडमिंटन कोर्ट)।\n• स्वच्छ कैफेटेरिया, 24 घंटे मेडिकल क्लिनिक और बस परिवहन सेवा।",
            "as": "চৌহদৰ সুবিধাসমূহ:\n• ৫০,০০০ ৰো অধিক কিতাপৰ ডিজিটেল পুথিভঁৰাল।\n• অত্যাধুনিক কম্পিউটাৰ লেব আৰু হাই-স্পীড ইণ্টাৰনেট।\n• খেলপথাৰ, জিম, পৰিষ্কাৰ কেণ্টিন আৰু চিকিৎসাৰ সুবিধা।\n• সমগ্ৰ চহৰৰ বাবে বাছ পৰিবহণৰ ব্যৱস্থা।"
        }
    },
    {
        "name": "contact",
        "description": "Official contact details, phone numbers, email, helpdesk, and address",
        "patterns": [
            "phone number", "email", "address of admission office", "contact details",
            "helpline", "location contact", "admission enquiry number", "how to contact college",
            "contact person", "phone number kya hai", "email id for admission",
            "reception phone number", "where to call", "college helpline number",
            "admission office timing and phone", "principal contact"
        ],
        "answers": {
            "en": "College Admission Office Contact Details:\n• Helpline Phone: +91-98765-43210 / +91-0361-2345678\n• Email: admissions@campusiq.edu.in\n• Technical Support: helpdesk@campusiq.edu.in\n• Office Hours: Monday to Saturday, 9:00 AM – 5:00 PM IST\n• Address: Admission Block, CampusIQ University Road, Guwahati, Assam - 781039.",
            "hi": "कॉलेज प्रवेश कार्यालय संपर्क विवरण:\n• हेल्पलाइन फोन: +91-98765-43210 / +91-0361-2345678\n• ईमेल: admissions@campusiq.edu.in\n• कार्यालय समय: सोमवार से शनिवार, सुबह 9:00 बजे से शाम 5:00 बजे तक\n• पता: एडमिशन ब्लॉक, कैम्पसआईक्यू रोड, गुवाहाटी, असम - 781039।",
            "as": "যোগাযোগৰ ঠিকনা:\n• ফোন নম্বৰ: +91-98765-43210 / +91-0361-2345678\n• ইমেইল: admissions@campusiq.edu.in\n• সময়: সোমবাৰৰ পৰা শনিবাৰলৈ (পুৱা ৯:০০ বজাৰ পৰা বিয়লি ৫:০০ বজালৈ)\n• ঠিকনা: গুৱাহাটী, অসম - ৭৮১০৩৯।"
        }
    },
    {
        "name": "thanks",
        "description": "Gratitude expression from user",
        "patterns": [
            "thank you", "thanks a lot", "shukriya", "dhanyavad", "that was helpful",
            "thanks for help", "thank you very much", "bohot shukriya", "thank you bot",
            "great thanks", "thanks buddy", "awesome thank you", "much appreciated",
            "thanks for the information", "okay thanks"
        ],
        "answers": {
            "en": "You're most welcome! Glad I could help. Feel free to ask anything else about CampusIQ.",
            "hi": "आपका बहुत-बहुत स्वागत है! यदि आपके पास कॉलेज से संबंधित कोई अन्य प्रश्न है, तो बेझिझक पूछें।",
            "as": "আপোনাক বহুত ধন্যবাদ! কলেজ সম্পৰ্কে আন কিবা জানিবলগীয়া থাকিলে অনুগ্ৰহ কৰি সোধক।"
        }
    },
    {
        "name": "goodbye",
        "description": "User says farewell or ends chat",
        "patterns": [
            "bye", "see you", "alvida", "tata", "have a good day", "good night",
            "catch you later", "bye bye", "exit chat", "see you soon", "chal bye",
            "milte hai", "take care", "goodbye bot", "talk to you later"
        ],
        "answers": {
            "en": "Goodbye! Have a great day and best of luck with your academic journey. Feel free to return anytime!",
            "hi": "अलविदा! आपका दिन शुभ हो और आपके भविष्य के लिए बहुत-बहुत शुभकामनाएं। फिर मिलेंगे!",
            "as": "বিদায়! আপোনাৰ ভৱিষ্যত উজ্জ্বল হওক। প্ৰয়োজন হ'লে পুনৰ বাৰ্তালাপ কৰিব।"
        }
    }
]

COURSE_SPECIFIC_ANSWERS = {
    ("fees", "BCA"): "The tuition fee for BCA is ₹65,000 per academic year (payable in 2 installments of ₹32,500 per semester). Examination and library charges are ₹10,000/year. Hostel is ₹35,000/year optional.",
    ("fees", "B.Tech CSE"): "The tuition fee for B.Tech CSE is ₹1,20,000 per year (₹60,000 per semester). Lab and development charges are ₹15,000/year. Hostel is ₹40,000/year.",
    ("fees", "B.Tech ECE"): "The tuition fee for B.Tech ECE is ₹1,10,000 per year (₹55,000 per semester). Lab and development charges are ₹15,000/year. Hostel is ₹40,000/year.",
    ("fees", "MCA"): "The tuition fee for MCA is ₹85,000 per year (₹42,500 per semester). Lab and library charges are ₹12,000/year. Hostel is ₹35,000/year.",
    ("fees", "MBA"): "The tuition fee for MBA is ₹95,000 per year (₹47,500 per semester). Corporate development charges are ₹15,000/year. Hostel is ₹40,000/year.",
    ("fees", "BBA"): "The tuition fee for BBA is ₹55,000 per year (₹27,500 per semester). Activity and library fee is ₹8,000/year. Hostel is ₹35,000/year.",
    ("fees", "B.Com"): "The tuition fee for B.Com (Honours) is ₹45,000 per year (₹22,500 per semester). College development charges are ₹7,000/year. Hostel is ₹35,000/year.",

    ("eligibility", "BCA"): "Eligibility for BCA: Passed 10+2 (Higher Secondary) with Mathematics or Computer Science / IT / Informatics Practices with at least 50% aggregate marks (45% for SC/ST/PWD).",
    ("eligibility", "B.Tech CSE"): "Eligibility for B.Tech CSE: Passed 10+2 with Physics, Chemistry, and Mathematics (PCM) with minimum 60% aggregate marks, plus valid JEE Main or State CET rank.",
    ("eligibility", "B.Tech ECE"): "Eligibility for B.Tech ECE: Passed 10+2 with Physics, Chemistry, and Mathematics (PCM) with minimum 55% aggregate marks, plus valid JEE Main or State CET rank.",
    ("eligibility", "MCA"): "Eligibility for MCA: Passed BCA, B.Sc (IT/CS), or Bachelor's Degree with Mathematics at 10+2 or Graduation level with at least 50% aggregate marks.",
    ("eligibility", "MBA"): "Eligibility for MBA: Recognized Bachelor's degree in any discipline with minimum 50% marks (45% for reserved category) + valid CAT, MAT, XAT, or CMAT score.",
    ("eligibility", "BBA"): "Eligibility for BBA: Passed 10+2 in any stream (Science, Commerce, or Arts) with minimum 50% aggregate marks from a recognized board.",
    ("eligibility", "B.Com"): "Eligibility for B.Com: Passed 10+2 Commerce or Science/Arts with Mathematics/Economics with minimum 50% aggregate marks.",

    ("course_details", "BCA"): "BCA is a 3-Year (6 Semesters) program focused on practical software development, Web Technologies, Database Systems, Python, Java, Cloud Computing, and Mobile App Development. Total seats: 120.",
    ("course_details", "B.Tech CSE"): "B.Tech in Computer Science & Engineering is a 4-Year (8 Semesters) flagship engineering program covering Algorithms, Operating Systems, AI/ML, Full Stack Web, Cyber Security, and Cloud Architecture. Total seats: 180.",
    ("course_details", "B.Tech ECE"): "B.Tech in Electronics & Communication is a 4-Year program covering VLSI Design, Embedded Systems, IoT, Robotics, Signal Processing, and Wireless Communication. Total seats: 120.",
    ("course_details", "MCA"): "MCA is a 2-Year (4 Semesters) post-graduate program specializing in Advanced Software Architecture, DevOps, Machine Learning, Cloud Systems, and Enterprise Application Development. Total seats: 60.",
    ("course_details", "MBA"): "MBA is a 2-Year (4 Semesters) program offering specializations in Marketing, Finance, HR, and Business Analytics with corporate mentorship and industry live projects. Total seats: 90.",
    ("course_details", "BBA"): "BBA is a 3-Year program designed to build strong foundations in management, marketing, financial planning, and entrepreneurship. Total seats: 90.",
    ("course_details", "B.Com"): "B.Com (Honours) is a 3-Year degree focused on Financial Accounting, Taxation, Corporate Law, Auditing, and Investment Management. Total seats: 100."
}
