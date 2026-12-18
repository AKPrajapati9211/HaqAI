
LANGUAGES = ("english", "hindi", "hinglish")

RULE_TEXT = {
    "K01": (
        "Recorded cultivable land ownership",
        "दर्ज खेती योग्य भूमि का स्वामित्व",
        "Registered kheti ki zameen ka ownership",
    ),
    "K02": (
        "Institutional landholder status",
        "संस्थागत भूमिधारक की स्थिति",
        "Institutional landholder status",
    ),
    "K03": (
        "Applicable political office exclusion",
        "लागू राजनीतिक पद संबंधी अपात्रता",
        "Political office exclusion",
    ),
    "K04": (
        "Government employment category and exceptions",
        "सरकारी कर्मचारी श्रेणी और अपवाद",
        "Government job category aur exceptions",
    ),
    "K05": (
        "Pension amount and applicable exceptions",
        "पेंशन राशि और लागू अपवाद",
        "Pension amount aur exceptions",
    ),
    "K06": (
        "Income tax in the last assessment year",
        "पिछले आकलन वर्ष में आयकर भुगतान",
        "Last assessment year mein income tax",
    ),
    "K07": (
        "Registered professional practice",
        "पंजीकृत पेशेवर का सक्रिय व्यवसाय",
        "Registered professional practice",
    ),
    "K08": (
        "NRI status and new beneficiary registration",
        "अनिवासी भारतीय स्थिति और नया पंजीकरण",
        "NRI status aur new registration",
    ),
    "K09": (
        "Applicable official verification",
        "लागू आधिकारिक सत्यापन",
        "Applicable official verification",
    ),
    "U01": (
        "Whether the applicant is a woman",
        "आवेदक महिला है या नहीं",
        "Applicant mahila hai ya nahi",
    ),
    "U02": (
        "Minimum age of 18 years",
        "न्यूनतम आयु 18 वर्ष",
        "Minimum age 18 saal",
    ),
    "U03": (
        "Existing LPG connection in the same household",
        "उसी परिवार में मौजूदा एलपीजी कनेक्शन",
        "Same household mein LPG connection",
    ),
    "U04": (
        "Prescribed deprivation criteria",
        "निर्धारित वंचना की शर्तें",
        "Prescribed deprivation criteria",
    ),
    "V01": (
        "Minimum age of 18 at registration",
        "पंजीकरण के समय न्यूनतम आयु 18 वर्ष",
        "Registration ke time minimum age 18",
    ),
    "V02": (
        "Current covered traditional trade",
        "वर्तमान पात्र पारंपरिक व्यवसाय",
        "Current eligible traditional trade",
    ),
    "V03": (
        "Informal self-employment",
        "अनौपचारिक स्वरोजगार",
        "Informal self-employment",
    ),
    "V04": (
        "Existing family registration",
        "परिवार का मौजूदा पंजीकरण",
        "Family mein existing registration",
    ),
    "V05": (
        "Government service within the defined family",
        "निर्धारित परिवार में सरकारी सेवा",
        "Defined family mein government service",
    ),
    "V06": (
        "Previous government loan history",
        "पूर्व सरकारी ऋण का विवरण",
        "Previous government loan history",
    ),
}

EXPLANATIONS = {
    "ELIGIBLE": (
        "All modeled requirements are satisfied.",
        "सभी मॉडल में दर्ज शर्तें पूरी हैं।",
        "Sab modeled conditions puri hain.",
    ),
    "NOT_ELIGIBLE": (
        "At least one modeled requirement is not satisfied.",
        "कम से कम एक दर्ज शर्त पूरी नहीं है।",
        "Kam se kam ek modeled condition puri nahi hai.",
    ),
    "INSUFFICIENT_INFORMATION": (
        "More information or verification is required.",
        "अधिक जानकारी या सत्यापन आवश्यक है।",
        "Aur information ya verification chahiye.",
    ),
    "OUT_OF_SCOPE": (
        "This scheme is not currently supported.",
        "यह योजना अभी समर्थित नहीं है।",
        "Ye scheme abhi supported nahi hai.",
    ),
}


FAILED_REASON = {
    "K01": (
        "The family does not satisfy recorded cultivable land ownership.",
        "परिवार दर्ज खेती योग्य भूमि की शर्त पूरी नहीं करता।",
        "Family registered kheti ki zameen ki condition puri nahi karti.",
    ),
    "K02": (
        "The institutional landholder exclusion applies.",
        "संस्थागत भूमिधारक की अपात्रता लागू है।",
        "Institutional landholder exclusion lagu hai.",
    ),
    "K03": (
        "A specified political office exclusion applies.",
        "निर्धारित राजनीतिक पद संबंधी अपात्रता लागू है।",
        "Political office exclusion lagu hai.",
    ),
    "K04": (
        "A covered government employment exclusion applies.",
        "लागू सरकारी सेवा संबंधी अपात्रता है।",
        "Applicable government employment exclusion lagu hai.",
    ),
    "K05": (
        "The pension exclusion applies after considering exceptions.",
        "लागू अपवादों को ध्यान में रखते हुए पेंशन संबंधी अपात्रता है।",
        "Exceptions consider karne ke baad pension exclusion lagu hai.",
    ),
    "K06": (
        "A family member paid income tax in the last assessment year.",
        "परिवार के सदस्य ने पिछले आकलन वर्ष में आयकर दिया था।",
        "Family member ne last assessment year mein income tax diya tha.",
    ),
    "K07": (
        "The applicable professional practice exclusion applies.",
        "पेशेवर व्यवसाय संबंधी अपात्रता लागू है।",
        "Professional practice exclusion lagu hai.",
    ),
    "K08": (
        "The documented NRI exclusion for new beneficiaries applies.",
        "नए लाभार्थियों के लिए अनिवासी भारतीय संबंधी अपात्रता लागू है।",
        "New beneficiary wala NRI exclusion lagu hai.",
    ),
    "U01": (
        "The intended applicant does not meet the woman applicant requirement.",
        "आवेदक महिला होने की शर्त पूरी नहीं करता।",
        "Applicant mahila hone ki condition puri nahi karta.",
    ),
    "U02": (
        "The applicant is younger than 18.",
        "आवेदक की आयु 18 वर्ष से कम है।",
        "Applicant ki age 18 saal se kam hai.",
    ),
    "U03": (
        "An LPG connection already exists in the same household.",
        "उसी परिवार में पहले से एलपीजी कनेक्शन है।",
        "Same household mein pehle se LPG connection hai.",
    ),
    "U04": (
        "The prescribed deprivation criteria are not satisfied.",
        "निर्धारित वंचना की शर्तें पूरी नहीं हैं।",
        "Prescribed deprivation criteria puri nahi hoti.",
    ),
    "V01": (
        "The applicant is younger than 18 at registration.",
        "पंजीकरण के समय आवेदक की आयु 18 वर्ष से कम है।",
        "Registration ke time applicant ki age 18 se kam hai.",
    ),
    "V02": (
        "The current covered traditional trade requirement is not satisfied.",
        "पात्र पारंपरिक व्यवसाय की शर्त पूरी नहीं है।",
        "Current eligible traditional trade ki condition puri nahi hai.",
    ),
    "V03": (
        "The informal self-employment requirement is not satisfied.",
        "अनौपचारिक स्वरोजगार की शर्त पूरी नहीं है।",
        "Informal self-employment ki condition puri nahi hai.",
    ),
    "V04": (
        "Another member of the defined family is already registered.",
        "निर्धारित परिवार का अन्य सदस्य पहले से पंजीकृत है।",
        "Defined family ka doosra member already registered hai.",
    ),
    "V05": (
        "The government service exclusion applies.",
        "सरकारी सेवा संबंधी अपात्रता लागू है।",
        "Government service exclusion lagu hai.",
    ),
    "V06": (
        "The previous government credit restriction is not satisfied.",
        "पूर्व सरकारी ऋण संबंधी शर्त पूरी नहीं है।",
        "Previous government loan ki condition puri nahi hai.",
    ),
}

DISCLAIMERS = (
    "This is not official government approval.",
    "यह आधिकारिक सरकारी स्वीकृति नहीं है।",
    "Ye official government approval nahi hai.",
)


def rule_text(rule_id, language):
    index = LANGUAGES.index(language)
    return RULE_TEXT[rule_id][index]


def build_response(scheme, result, language):
    from src.policy_constants import SOURCE_REFERENCES
    from src.schema import EligibilityResponse

    i = LANGUAGES.index(language)
    status = result["status"]

    failed_prefix = (
        "Requirement not satisfied: ",
        "शर्त पूरी नहीं है: ",
        "Condition puri nahi hai: ",
    )[i]

    passed_prefix = (
        "Requirement satisfied: ",
        "शर्त पूरी है: ",
        "Condition puri hai: ",
    )[i]

    follow_prefix = (
        "Please clarify: ",
        "कृपया स्पष्ट करें: ",
        "Please clarify karo: ",
    )[i]

    reasons = [
        FAILED_REASON[r][i]
        for r in result["failed_rules"]
    ]

    missing = [
        rule_text(r, language)
        for r in result["missing_rules"]
    ]

    followups = [
        follow_prefix + item
        for item in missing
    ] if status == "INSUFFICIENT_INFORMATION" else []

    answer = EligibilityResponse(
        scheme=scheme if scheme in SOURCE_REFERENCES else None,
        status=status,
        language=language,
        reasons=reasons,
        missing_information=missing,
        follow_up_questions=followups,
        required_documents=[],
        source_references=(
            [SOURCE_REFERENCES[scheme]]
            if scheme in SOURCE_REFERENCES else []
        ),
        explanation=(
            EXPLANATIONS[status][i]
            + " "
            + DISCLAIMERS[i]
        ),
    )

    return answer.model_dump(mode="json")