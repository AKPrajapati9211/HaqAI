
from pathlib import Path
import sys
import json

import streamlit as st

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from src.rule_engine import RULES, evaluate
from src.response_templates import build_response
from src.fact_derivation import (
    derive_adult,
    derive_pension_exclusion,
    derive_employment_exclusion,
    derive_residency_requirement,
)
from src.app_questions import QUESTIONS
from src.policy_constants import SOURCE_REFERENCES
from src.inference_client import (
    backend_configured,
    predict,
)


st.set_page_config(
    page_title="HaqAI",
    page_icon="🌱",
    layout="wide",
)

st.markdown("""
<style>
.block-container {
    max-width: 1100px;
    padding-top: 2rem;
}
</style>
""", unsafe_allow_html=True)


LANGUAGES = {
    "English": ("english", 0),
    "हिन्दी": ("hindi", 1),
    "Hinglish": ("hinglish", 2),
}

selected = st.sidebar.radio(
    "Language / भाषा",
    list(LANGUAGES),
)

language, index = LANGUAGES[selected]


def tr(en, hi, hg):
    return (en, hi, hg)[index]


def ask_bool(label, key):

    options = {
        tr("Unknown", "पता नहीं", "Pata nahi"): None,
        tr("Yes", "हाँ", "Haan"): True,
        tr("No", "नहीं", "Nahi"): False,
    }

    choice = st.radio(
        label,
        list(options),
        horizontal=True,
        key=key,
    )

    return options[choice]


st.title("HaqAI")

st.subheader(
    tr(
        "Know your rights. Access your benefits.",
        "अपने अधिकार जानें। योजनाओं का लाभ पाएं।",
        "Apne haq jaano. Yojanaon ka fayda pao.",
    )
)

st.caption(
    tr(
        "Government scheme eligibility assistant",
        "सरकारी योजना पात्रता सहायक",
        "Government scheme eligibility assistant",
    )
)

st.sidebar.info(
    tr(
        "Local rule-based mode. No language model is loaded.",
        "स्थानीय नियम आधारित मोड। भाषा मॉडल लोड नहीं है।",
        "Local rule-based mode. AI model load nahi hai.",
    )
)

st.warning(
    tr(
        "Do not enter Aadhaar numbers, bank details or OTPs.",
        "आधार नंबर, बैंक विवरण या ओटीपी दर्ज न करें।",
        "Aadhaar number, bank details ya OTP mat daalein.",
    )
)

SCHEMES = {
    "PM-KISAN": "PM-KISAN",
    "PM Ujjwala": "PM-UJJWALA",
    "PM Vishwakarma": "PM-VISHWAKARMA",
}

scheme_label = st.selectbox(
    tr(
        "Select a government scheme",
        "सरकारी योजना चुनें",
        "Government scheme select karo",
    ),
    list(SCHEMES),
)

scheme = SCHEMES[scheme_label]

st.markdown(
    f"[{tr('Official scheme website', 'आधिकारिक वेबसाइट', 'Official website')}]"
    f"({SOURCE_REFERENCES[scheme]})"
)

if scheme == "PM-KISAN":
    st.caption(
        "Family: husband, wife and minor children."
    )

elif scheme == "PM-VISHWAKARMA":
    st.caption(
        "Family: husband, wife and unmarried children."
    )

else:
    st.caption(
        "LPG restrictions apply to the same household."
    )


with st.form(f"assessment_{scheme}_{language}"):

    st.header(
        tr(
            "Applicant circumstances",
            "आवेदक की जानकारी",
            "Applicant ki information",
        )
    )

    facts = {}

    for rule in RULES[scheme]:

        field = rule.field

        if field == "age_18_or_above":

            age = st.number_input(
                tr(
                    "Age (leave blank if unknown)",
                    "आयु (पता नहीं तो खाली छोड़ें)",
                    "Age (unknown ho to blank chhodein)",
                ),
                min_value=0,
                max_value=120,
                value=None,
                step=1,
            )

            facts[field] = derive_adult(age)

        elif field == "government_employee_exclusion":

            covered = ask_bool(
                tr(
                    "Covered government employment?",
                    "क्या लागू सरकारी सेवा है?",
                    "Kya covered government job hai?",
                ),
                "covered_employment",
            )

            category = st.selectbox(
                tr(
                    "Employee category",
                    "कर्मचारी श्रेणी",
                    "Employee category",
                ),
                [
                    "Unknown",
                    "Group D",
                    "MTS",
                    "Class IV",
                    "non-exempt",
                ],
            )

            facts[field] = derive_employment_exclusion(
                covered,
                category,
            )

        elif field == "pension_exclusion":

            retired = ask_bool(
                tr(
                    "Applicable retired pensioner?",
                    "क्या लागू सेवानिवृत्त पेंशनभोगी है?",
                    "Kya applicable retired pensioner hai?",
                ),
                "retired_pensioner",
            )

            pension = st.number_input(
                tr(
                    "Monthly pension in INR",
                    "मासिक पेंशन रुपये में",
                    "Monthly pension rupaye mein",
                ),
                min_value=0,
                value=None,
                step=1,
            )

            pension_category = st.selectbox(
                tr(
                    "Pensioner's employee category",
                    "पेंशनभोगी की कर्मचारी श्रेणी",
                    "Pensioner ki employee category",
                ),
                [
                    "Unknown",
                    "Group D",
                    "MTS",
                    "Class IV",
                    "non-exempt",
                ],
            )

            facts[field] = derive_pension_exclusion(
                pension,
                pension_category,
                retired,
            )

        elif field == "residency_requirement_met":

            nri = ask_bool(
                "Is the applicant an NRI?",
                "nri",
            )

            new = ask_bool(
                "Applying as a new beneficiary?",
                "new_beneficiary",
            )

            facts[field] = derive_residency_requirement(
                nri,
                new,
            )

        else:

            facts[field] = ask_bool(
                QUESTIONS[field][index],
                field,
            )

    if scheme == "PM-KISAN":

        facts["verification_resolved"] = ask_bool(
            QUESTIONS["verification_resolved"][index],
            "verification",
        )

    submitted = st.form_submit_button(
        tr(
            "Check eligibility",
            "पात्रता जांचें",
            "Eligibility check karo",
        ),
        use_container_width=True,
        type="primary",
    )


if submitted:

    result = evaluate(scheme, facts)

    answer = build_response(
        scheme,
        result,
        language,
    )

    status = answer["status"]

    st.divider()

    st.header(
        tr(
            "Assessment result",
            "पात्रता परिणाम",
            "Assessment result",
        )
    )

    if status == "ELIGIBLE":

        st.success(
            tr(
                "Potentially eligible under modeled rules",
                "दर्ज नियमों के अनुसार संभावित पात्र",
                "Modeled rules ke hisaab se eligible",
            )
        )

    elif status == "NOT_ELIGIBLE":

        st.error(
            tr(
                "A modeled eligibility condition is not met",
                "एक दर्ज पात्रता शर्त पूरी नहीं है",
                "Ek modeled eligibility condition puri nahi hai",
            )
        )

    else:

        st.warning(
            tr(
                "Additional information required",
                "अधिक जानकारी आवश्यक है",
                "Aur information chahiye",
            )
        )

    st.write(answer["explanation"])

    if answer["reasons"]:

        st.subheader(
            tr("Reasons", "कारण", "Reasons")
        )

        for reason in answer["reasons"]:
            st.write("•", reason)

    if answer["follow_up_questions"]:

        st.subheader(
            tr(
                "Follow-up questions",
                "अतिरिक्त प्रश्न",
                "Follow-up questions",
            )
        )

        for question in answer["follow_up_questions"]:
            st.write("•", question)

    with st.expander("Rule evaluation details"):

        c1, c2, c3 = st.columns(3)

        c1.metric(
            "Passed",
            len(result["passed_rules"]),
        )

        c2.metric(
            "Failed",
            len(result["failed_rules"]),
        )

        c3.metric(
            "Missing",
            len(result["missing_rules"]),
        )

        st.json(result)

    st.download_button(
        tr(
            "Download assessment",
            "परिणाम डाउनलोड करें",
            "Assessment download karo",
        ),
        data=json.dumps(
            answer,
            ensure_ascii=False,
            indent=2,
        ),
        file_name="haqai_assessment.json",
        mime="application/json",
    )


st.divider()

with st.expander("About HaqAI and model training"):

    st.write(
        "HaqAI is an experimental multilingual "
        "government welfare eligibility assistant."
    )

    st.write(
        "The current application uses deterministic "
        "policy rules and confirmed applicant facts."
    )

    st.write(
        "A Qwen3.5-2B LoRA adapter was trained "
        "using Adaption AutoScientist."
    )

    c1, c2, c3 = st.columns(3)

    c1.metric("Supported schemes", 3)
    c2.metric("Original training rows", 432)
    c3.metric("Platform win rate", "27.17%")

    st.caption(
        "Platform win rate is not eligibility accuracy. "
        "The trained model is evaluated separately."
    )

st.caption(
    "Prototype only. Policy coverage is incomplete. "
    "Assessments do not constitute official government approval."
)

st.divider()

st.header("Ask HaqAI — Experimental AI Assistant")

st.caption(
    "English, Hindi and Hinglish supported."
)

if not backend_configured():

    st.info(
        "The trained model is not connected to a live "
        "inference backend. The rule-based assessment "
        "above remains available."
    )

else:

    st.warning(
        "AI responses are preliminary and may contain "
        "errors. Confirm applicant facts using the "
        "rule-based assessment."
    )

    consent = st.checkbox(
        "I understand that my question will be sent "
        "to the configured inference server."
    )

    question = st.text_area(
        "Describe your circumstances",
        max_chars=2000,
        placeholder=(
            "Main 35 saal ka badhai hoon. "
            "Kya main PM Vishwakarma ke liye eligible hoon?"
        ),
    )

    if st.button(
        "Ask HaqAI",
        disabled=not consent or not question.strip(),
    ):

        try:

            with st.spinner("HaqAI is processing..."):

                result = predict(question)

            answer = result["answer"]

            st.subheader("Preliminary AI response")

            st.write(answer["explanation"])

            for reason in answer["reasons"]:
                st.write("•", reason)

            for followup in answer["follow_up_questions"]:
                st.write("•", followup)

            st.info(
                "Confirm your circumstances in the "
                "rule-based assessment before relying "
                "on this response."
            )

            with st.expander("Structured model response"):
                st.json(answer)

        except Exception:

            st.error(
                "AI inference is currently unavailable. "
                "Please use the rule-based assessment."
            )