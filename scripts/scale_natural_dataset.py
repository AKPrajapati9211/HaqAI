
from pathlib import Path
from datetime import date
from collections import Counter
import json
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from src.fact_derivation import assess
from src.response_templates import build_response

ASSESSMENT_DATE = date(2026, 12, 18)
LANGS = ("english", "hindi", "hinglish")


def scenarios():

    # Ujjwala: age, household connection and
    # explicitly confirmed deprivation eligibility.
    for age in [16, 17, 18, 19, 25, 40, 60]:
        for lpg in [True, False, None]:
            for poor in [True, False, None]:

                facts = {
                    "age": age,
                    "applicant_gender": "female",
                    "existing_household_lpg": lpg,
                    "deprivation_criteria_met": poor,
                }

                questions = [
                    f"I am a {age}-year-old woman.",
                    f"मैं {age} साल की महिला हूँ।",
                    f"Main {age} saal ki mahila hoon.",
                ]

                if lpg is True:
                    parts = [
                        "My household already has LPG.",
                        "मेरे घर में पहले से एलपीजी है।",
                        "Ghar mein pehle se LPG hai.",
                    ]
                elif lpg is False:
                    parts = [
                        "Nobody in my household has LPG.",
                        "मेरे घर में किसी के पास एलपीजी नहीं है।",
                        "Ghar mein kisi ke paas LPG nahi hai.",
                    ]
                else:
                    parts = ["", "", ""]

                questions = [
                    q + " " + p
                    for q, p in zip(questions, parts)
                ]

                if poor is True:
                    parts = [
                        "We satisfy the prescribed deprivation criteria.",
                        "हम निर्धारित वंचना की शर्तें पूरी करते हैं।",
                        "Hum deprivation criteria puri karte hain.",
                    ]
                elif poor is False:
                    parts = [
                        "We do not satisfy the prescribed deprivation criteria.",
                        "हम निर्धारित वंचना की शर्तें पूरी नहीं करते।",
                        "Hum deprivation criteria puri nahi karte.",
                    ]
                else:
                    parts = ["", "", ""]

                endings = [
                    "Can I qualify for PM Ujjwala?",
                    "क्या मैं उज्ज्वला योजना के लिए पात्र हूँ?",
                    "Kya mujhe Ujjwala ka benefit mil sakta hai?",
                ]

                questions = [
                    " ".join(
                        x for x in [q, p, e] if x.strip()
                    )
                    for q, p, e in zip(
                        questions, parts, endings
                    )
                ]

                yield (
                    "PM-UJJWALA",
                    facts,
                    questions,
                    "ujjwala_age_household",
                )

    # PM-KISAN: pension threshold and exceptions.
    for amount in [5000, 8000, 9999, 10000, 12500, 18000, 25000]:
        for category in [
            "Group D", "MTS", "Class IV", "non-exempt"
        ]:

            facts = {
                "retired_pensioner": True,
                "monthly_pension": amount,
                "employee_category": category,
            }

            questions = [
                (
                    f"I am a retired pensioner from the "
                    f"{category} employee category. My "
                    f"monthly pension is Rs {amount}. "
                    f"Can I receive PM-KISAN?"
                ),
                (
                    f"मैं {category} श्रेणी का सेवानिवृत्त "
                    f"पेंशनभोगी हूँ। मेरी मासिक पेंशन "
                    f"{amount} रुपये है। क्या मैं पीएम किसान "
                    f"के लिए पात्र हूँ?"
                ),
                (
                    f"Main {category} category ka retired "
                    f"pensioner hoon. Meri pension {amount} "
                    f"rupaye mahina hai. Kya PM-KISAN milega?"
                ),
            ]

            yield (
                "PM-KISAN",
                facts,
                questions,
                "kisan_pension",
            )

    # Vishwakarma: loan repayment and sanction dates.
    for scheme in ["MUDRA", "PM SVANidhi", "PMEGP"]:
        for year in [2019, 2020, 2023, 2024, 2025]:
            for repaid in [True, False, None]:

                facts = {
                    "loan_history_complete": True,
                    "loans": [{
                        "scheme": scheme,
                        "sanction_date": f"{year}-06-01",
                        "fully_repaid": repaid,
                    }],
                }

                repayment = {
                    True: (
                        "I have fully repaid it.",
                        "मैंने पूरा ऋण चुका दिया है।",
                        "Maine pura loan repay kar diya hai.",
                    ),
                    False: (
                        "The loan is still outstanding.",
                        "ऋण अभी बकाया है।",
                        "Loan abhi outstanding hai.",
                    ),
                    None: (
                        "I am unsure about repayment status.",
                        "मुझे भुगतान की स्थिति नहीं पता।",
                        "Mujhe repayment status nahi pata.",
                    ),
                }[repaid]

                questions = [
                    (
                        f"My only previous government "
                        f"business loan was {scheme}, "
                        f"sanctioned on 1 June {year}. "
                        f"{repayment[0]} "
                        f"Can I register for PM Vishwakarma?"
                    ),
                    (
                        f"मेरा एकमात्र सरकारी व्यवसाय ऋण "
                        f"{scheme} था, जो 1 जून {year} को "
                        f"स्वीकृत हुआ था। {repayment[1]} "
                        f"क्या मैं पीएम विश्वकर्मा के लिए पात्र हूँ?"
                    ),
                    (
                        f"Mera ek hi government business "
                        f"loan {scheme} tha, jo 1 June "
                        f"{year} ko sanction hua tha. "
                        f"{repayment[2]} "
                        f"Kya main Vishwakarma ke liye apply kar sakta hoon?"
                    ),
                ]

                yield (
                    "PM-VISHWAKARMA",
                    facts,
                    questions,
                    "vishwakarma_loan",
                )


def main():

    output = ROOT / "data/processed/train_scaled.jsonl"

    prompt = (
        ROOT / "configs/system_prompt.txt"
    ).read_text(encoding="utf-8-sig").strip()

    prompt += "\nAssessment date: 2026-12-18."

    rows = []
    seen = set()
    counts = Counter()

    # Preserve existing natural training seeds.
    seed_path = ROOT / "data/processed/train_v3.jsonl"

    for line in seed_path.read_text(
        encoding="utf-8"
    ).splitlines():

        if not line.strip():
            continue

        row = json.loads(line)
        question = row["messages"][1]["content"]

        if question not in seen:
            rows.append(row)
            seen.add(question)

            answer = json.loads(
                row["messages"][2]["content"]
            )
            counts[answer["status"]] += 1

    for scheme, facts, questions, family in scenarios():

        result = assess(
            scheme,
            facts,
            assessment_date=ASSESSMENT_DATE,
        )

        for language, question in zip(LANGS, questions):

            if question in seen:
                continue

            answer = build_response(
                scheme, result, language
            )

            rows.append({
                "messages": [
                    {
                        "role": "system",
                        "content": prompt,
                    },
                    {
                        "role": "user",
                        "content": question,
                    },
                    {
                        "role": "assistant",
                        "content": json.dumps(
                            answer,
                            ensure_ascii=False,
                        ),
                    },
                ]
            })

            seen.add(question)
            counts[result["status"]] += 1

    with output.open("w", encoding="utf-8") as f:
        for row in rows:
            f.write(
                json.dumps(row, ensure_ascii=False)
                + "\n"
            )

    print("Training examples:", len(rows))
    print("Status distribution:", dict(counts))
    print("Output:", output)


if __name__ == "__main__":
    main()