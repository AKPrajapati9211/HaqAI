
from typing import Final


SUPPORTED_SCHEMES: Final = (
    "PM-KISAN",
    "PM-UJJWALA",
    "PM-VISHWAKARMA",
)

POLICY_VERSION = "1.0.0-prototype"

MINIMUM_ADULT_AGE = 18

KISAN_PENSION_THRESHOLD = 10_000

KISAN_EMPLOYMENT_EXCEPTIONS = {
    "mts",
    "multi tasking staff",
    "class iv",
    "class 4",
    "group d",
}

VISHWAKARMA_CREDIT_LOOKBACK_YEARS = 5

VISHWAKARMA_REPAYMENT_EXCEPTIONS = {
    "MUDRA",
    "PM-SVANIDHI",
}

VISHWAKARMA_RESTRICTED_LOAN_EXAMPLES = {
    "MUDRA",
    "PM-SVANIDHI",
    "PMEGP",
}

SOURCE_REFERENCES = {
    "PM-KISAN": "https://pmkisan.gov.in/",
    "PM-UJJWALA": "https://pmuy.gov.in/ujjwala2.html",
    "PM-VISHWAKARMA":
        "https://www.dcmsme.gov.in/PMV-Ebook/PMV.pdf",
}

# Canonical trade names and multilingual aliases.
# Aliases are HaqAI vocabulary, not official definitions.

TRADE_ALIASES = {
    "carpenter": {
        "carpenter", "suthar", "badhai",
        "badhaiya", "बढ़ई", "सुथार",
    },
    "boat_maker": {
        "boat maker", "boat builder",
        "naav banane wala", "नाव निर्माता",
    },
    "armourer": {
        "armourer", "armorer",
        "शस्त्रकार",
    },
    "blacksmith": {
        "blacksmith", "lohar", "coppersmith",
        "bronzesmith", "लोहार",
    },
    "hammer_toolkit_maker": {
        "hammer and tool kit maker",
        "hammer maker", "tool kit maker",
        "औजार निर्माता",
    },
    "locksmith": {
        "locksmith", "tala banane wala",
        "ताला बनाने वाला",
    },
    "goldsmith": {
        "goldsmith", "silversmith",
        "sonar", "swarnakar",
        "सुनार", "स्वर्णकार",
    },
    "sculptor_stone_worker": {
        "sculptor", "stone carver",
        "stone breaker", "moortikar",
        "shilpi", "मूर्तिकार", "शिल्पी",
    },
    "potter": {
        "potter", "kumhar", "kumhaar",
        "कुम्हार",
    },
    "footwear_artisan": {
        "cobbler", "shoesmith",
        "footwear artisan", "mochi",
        "charmakar", "मोची", "चर्मकार",
    },
    "mason": {
        "mason", "rajmistri",
        "raj mistri", "राजमिस्त्री",
    },
    "basket_mat_broom_coir_worker": {
        "basket maker", "mat maker",
        "broom maker", "coir weaver",
        "टोकरी निर्माता", "चटाई निर्माता",
        "झाड़ू निर्माता",
    },
    "traditional_doll_toy_maker": {
        "traditional doll maker",
        "traditional toy maker",
        "traditional doll and toy maker",
        "पारंपरिक खिलौना निर्माता",
    },
    "barber": {
        "barber", "naai", "nai", "नाई",
    },
    "garland_maker": {
        "garland maker", "malakaar",
        "malakar", "मालाकार",
    },
    "washerman": {
        "washerman", "dhobi", "धोबी",
    },
    "tailor": {
        "tailor", "darzi", "darji", "दर्जी",
    },
    "fishing_net_maker": {
        "fishing net maker",
        "fishing net weaver",
        "मछली पकड़ने का जाल बनाने वाला",
    },
}

ALIAS_TO_TRADE = {
    alias.casefold().strip(): trade
    for trade, aliases in TRADE_ALIASES.items()
    for alias in aliases | {trade}
}