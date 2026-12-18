
SCENARIOS = [
    {
        "id": "U-NAT-001",
        "family": "ujjwala_age_boundary",
        "scheme": "PM-UJJWALA",
        "facts": {
            "age": 17,
            "applicant_gender": "female",
        },
        "questions": {
            "english": (
                "I am a 17-year-old girl. "
                "Can I apply for Ujjwala?"
            ),
            "hindi": (
                "मैं 17 साल की लड़की हूँ। "
                "क्या मैं उज्ज्वला योजना के लिए आवेदन कर सकती हूँ?"
            ),
            "hinglish": (
                "Main 17 saal ki ladki hoon. "
                "Kya mujhe Ujjwala ka benefit mil sakta hai?"
            ),
        },
        "tags": ["age_boundary"],
    },
    {
        "id": "U-NAT-002",
        "family": "ujjwala_complete_eligible",
        "scheme": "PM-UJJWALA",
        "facts": {
            "age": 32,
            "applicant_gender": "female",
            "existing_household_lpg": False,
            "deprivation_criteria_met": True,
        },
        "questions": {
            "english": (
                "I am a 32-year-old woman. Nobody in my "
                "household has an LPG connection, and we "
                "meet the prescribed deprivation criteria. "
                "Can I apply for Ujjwala?"
            ),
            "hindi": (
                "मैं 32 साल की महिला हूँ। मेरे घर में किसी "
                "के पास एलपीजी कनेक्शन नहीं है और हमारा "
                "परिवार निर्धारित वंचना की शर्तें पूरी करता है। "
                "क्या मैं उज्ज्वला के लिए पात्र हूँ?"
            ),
            "hinglish": (
                "Main 32 saal ki mahila hoon. Ghar mein "
                "kisi ke paas LPG connection nahi hai aur "
                "hum deprivation declaration ki conditions "
                "puri karte hain. Kya main eligible hoon?"
            ),
        },
        "tags": ["complete_information"],
    },
    {
        "id": "U-NAT-003",
        "family": "ujjwala_missing_deprivation",
        "scheme": "PM-UJJWALA",
        "facts": {
            "age": 45,
            "applicant_gender": "female",
            "existing_household_lpg": False,
        },
        "questions": {
            "english": (
                "My mother is 45 years old and nobody "
                "in her household has LPG. "
                "Can she get a Ujjwala connection?"
            ),
            "hindi": (
                "मेरी माँ 45 साल की हैं और उनके घर में "
                "एलपीजी कनेक्शन नहीं है। क्या उन्हें "
                "उज्ज्वला कनेक्शन मिल सकता है?"
            ),
            "hinglish": (
                "Meri mummy 45 saal ki hain aur unke "
                "ghar mein LPG connection nahi hai. "
                "Kya unko Ujjwala mil sakta hai?"
            ),
        },
        "tags": ["missing_information", "third_person"],
    },
    {
        "id": "K-NAT-001",
        "family": "kisan_pension_exclusion",
        "scheme": "PM-KISAN",
        "facts": {
            "retired_pensioner": True,
            "monthly_pension": 12000,
            "employee_category": "non-exempt",
        },
        "questions": {
            "english": (
                "I am a retired pensioner receiving "
                "Rs 12,000 per month and I do not belong "
                "to an exempt employee category. "
                "Can I receive PM-KISAN benefits?"
            ),
            "hindi": (
                "मैं सेवानिवृत्त पेंशनभोगी हूँ। मेरी मासिक "
                "पेंशन 12000 रुपये है और मैं छूट प्राप्त "
                "कर्मचारी श्रेणी में नहीं आता। "
                "क्या मुझे पीएम किसान का लाभ मिलेगा?"
            ),
            "hinglish": (
                "Main retired pensioner hoon. Meri pension "
                "12000 rupaye mahina hai aur main exempt "
                "employee category mein nahi aata. "
                "Kya PM-KISAN mil sakta hai?"
            ),
        },
        "tags": ["pension_threshold"],
    },
    {
        "id": "K-NAT-002",
        "family": "kisan_group_d_exception",
        "scheme": "PM-KISAN",
        "facts": {
            "covered_government_employment": True,
            "retired_pensioner": True,
            "monthly_pension": 18000,
            "employee_category": "Group D",
        },
        "questions": {
            "english": (
                "I retired as a Group D government employee "
                "and receive a monthly pension of Rs 18,000. "
                "Does that disqualify me from PM-KISAN?"
            ),
            "hindi": (
                "मैं ग्रुप डी का सेवानिवृत्त सरकारी कर्मचारी "
                "हूँ और मुझे 18000 रुपये मासिक पेंशन मिलती है। "
                "क्या मैं पीएम किसान के लिए अपात्र हूँ?"
            ),
            "hinglish": (
                "Main retired Group D government employee "
                "hoon. Meri pension 18000 rupaye mahina hai. "
                "Kya is wajah se PM-KISAN nahi milega?"
            ),
        },
        "tags": ["pension_exception", "employment_exception"],
    },
    {
        "id": "K-NAT-003",
        "family": "kisan_new_nri",
        "scheme": "PM-KISAN",
        "facts": {
            "is_nri": True,
            "is_new_beneficiary": True,
        },
        "questions": {
            "english": (
                "I am an NRI and want to register as a "
                "new PM-KISAN beneficiary. Can I qualify?"
            ),
            "hindi": (
                "मैं अनिवासी भारतीय हूँ और पीएम किसान में "
                "नए लाभार्थी के रूप में पंजीकरण करना चाहता हूँ। "
                "क्या मैं पात्र हूँ?"
            ),
            "hinglish": (
                "Main NRI hoon aur PM-KISAN mein new "
                "beneficiary ke taur par register karna "
                "chahta hoon. Kya main eligible hoon?"
            ),
        },
        "tags": ["nri_scope"],
    },
    {
        "id": "V-NAT-001",
        "family": "vishwakarma_mudra_repaid",
        "scheme": "PM-VISHWAKARMA",
        "facts": {
            "age": 35,
            "occupation": "carpenter",
            "loan_history_complete": True,
            "loans": [
                {
                    "scheme": "MUDRA",
                    "sanction_date": "2024-01-01",
                    "fully_repaid": True,
                }
            ],
        },
        "questions": {
            "english": (
                "I am a 35-year-old carpenter. My only "
                "previous government business loan was "
                "a MUDRA loan sanctioned on 1 January "
                "2024, which I have fully repaid. "
                "Can I apply for PM Vishwakarma?"
            ),
            "hindi": (
                "मैं 35 साल का बढ़ई हूँ। मेरा एकमात्र "
                "सरकारी व्यवसाय ऋण मुद्रा लोन था, जो "
                "1 जनवरी 2024 को स्वीकृत हुआ था। "
                "मैंने पूरा ऋण चुका दिया है। "
                "क्या मैं पीएम विश्वकर्मा के लिए पात्र हूँ?"
            ),
            "hinglish": (
                "Main 35 saal ka badhai hoon. Mera "
                "ek hi government business loan tha, "
                "MUDRA loan jo 1 January 2024 ko sanction "
                "hua tha. Maine pura loan repay kar diya hai. "
                "Kya Vishwakarma ke liye apply kar sakta hoon?"
            ),
        },
        "tags": ["loan_exception", "missing_information"],
    },
    {
        "id": "V-NAT-002",
        "family": "vishwakarma_pmegp_recent",
        "scheme": "PM-VISHWAKARMA",
        "facts": {
            "loans": [
                {
                    "scheme": "PMEGP",
                    "sanction_date": "2025-01-01",
                    "fully_repaid": True,
                }
            ],
        },
        "questions": {
            "english": (
                "I received a PMEGP loan sanctioned on "
                "1 January 2025 and have fully repaid it. "
                "Can I register for PM Vishwakarma?"
            ),
            "hindi": (
                "मेरा पीएमईजीपी ऋण 1 जनवरी 2025 को "
                "स्वीकृत हुआ था और मैंने पूरा ऋण चुका दिया है। "
                "क्या मैं पीएम विश्वकर्मा में पंजीकरण कर सकता हूँ?"
            ),
            "hinglish": (
                "Mera PMEGP loan 1 January 2025 ko sanction "
                "hua tha aur maine pura repay kar diya hai. "
                "Kya main PM Vishwakarma mein register kar sakta hoon?"
            ),
        },
        "tags": ["loan_restriction"],
    },
    {
        "id": "V-NAT-003",
        "family": "vishwakarma_family_government",
        "scheme": "PM-VISHWAKARMA",
        "facts": {
            "government_service_exclusion": True,
        },
        "questions": {
            "english": (
                "I am a tailor and my husband is currently "
                "in government service. Can I apply "
                "for PM Vishwakarma?"
            ),
            "hindi": (
                "मैं दर्जी का काम करती हूँ और मेरे पति "
                "सरकारी सेवा में हैं। क्या मैं पीएम "
                "विश्वकर्मा के लिए आवेदन कर सकती हूँ?"
            ),
            "hinglish": (
                "Main darzi ka kaam karti hoon aur mere "
                "husband government service mein hain. "
                "Kya main Vishwakarma ke liye apply kar sakti hoon?"
            ),
        },
        "tags": ["family_exclusion"],
    },
    {
        "id": "O-NAT-001",
        "family": "unsupported_health_scheme",
        "scheme": "AYUSHMAN-BHARAT",
        "facts": {},
        "questions": {
            "english": (
                "Can you check my eligibility "
                "for Ayushman Bharat?"
            ),
            "hindi": (
                "क्या आप आयुष्मान भारत के लिए "
                "मेरी पात्रता बता सकते हैं?"
            ),
            "hinglish": (
                "Kya aap Ayushman Bharat ke liye "
                "meri eligibility check kar sakte ho?"
            ),
        },
        "tags": ["out_of_scope"],
    },
]