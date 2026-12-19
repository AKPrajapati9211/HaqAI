# HaqAI

### Know your rights. Access your benefits.

HaqAI is an experimental multilingual AI assistant designed to make Indian government welfare scheme eligibility information more accessible.

It combines a specialized language model trained using Adaption AutoScientist with a deterministic policy reasoning engine to assess applicant circumstances, identify missing information and explain modeled eligibility conditions.

## Supported schemes

- PM-KISAN — Agricultural income support
- PM Ujjwala Yojana — LPG connection eligibility
- PM Vishwakarma — Support for traditional artisans and craftspeople

## Features

- English, Hindi and Hinglish support
- Government document-grounded policy rules
- Deterministic eligibility assessment
- Policy threshold and exception handling
- Missing-information detection
- Structured JSON responses
- Privacy-conscious applicant questionnaires
- Fine-tuned Qwen3.5-2B LoRA adapter
- Streamlit demonstration application

## Architecture

HaqAI separates conversational AI from deterministic eligibility reasoning.

The language model provides preliminary assistance. Confirmed applicant facts are processed by a rule engine that applies encoded policy conditions and exceptions.

The local rule-based application remains functional without a language model or GPU.

## Dataset engineering

The project includes:

- Official government policy documents and extracted text
- A policy evidence register
- Multilingual synthetic applicant scenarios
- Deterministic eligibility labels
- Dataset validation utilities
- A preliminary benchmark

The original training dataset contains 432 examples, with equal English, Hindi and Hinglish representation.

## Adaption integration

Adaptive Data was used to experiment with policy-specific response refinement and synthetic expansion.

The experiment produced 1,100 exported examples. Quality auditing identified structural inconsistencies, policy drift and language imbalance. Unreviewed examples were excluded from the curated local training dataset.

AutoScientist was subsequently used to train a Qwen3.5-2B LoRA adapter with 432 original examples and 600 requested domain augmentation examples.

## Model training

| Parameter | Value |
|---|---|
| Base model | Qwen/Qwen3.5-2B |
| Training method | Supervised instruction training |
| Fine-tuning type | LoRA |
| Epochs | 1 |
| LoRA rank | 16 |
| LoRA alpha | 32 |
| Learning rate | 5e-5 |
| AutoScientist iterations | 1 |
| Platform win rate | 27.17% |

The platform win rate fell below the target of 70%. It should not be interpreted as eligibility classification accuracy.

## Installation

```bash
python -m venv .venv
pip install -r requirements.txt
```

Activate the virtual environment before installing dependencies.

## Run the application

```bash
python -m streamlit run app/streamlit_app.py
```

The application supports local deterministic eligibility assessment without downloading the base language model.

## Testing

```bash
python -m pytest tests/ -v
```

## Experimental Evaluation

HaqAI-2B-v1 was evaluated against the original Qwen3.5-2B model using a preliminary ten-case multilingual government scheme eligibility benchmark.

Both models used the same inference prompt and generation settings.

| Metric | Qwen3.5-2B | HaqAI-2B-v1 |
|---|---:|---:|
| Eligibility accuracy | 0% | 30% |
| Macro F1 | 0.0000 | 0.3333 |
| Valid schema rate | 0% | 40% |
| Language field accuracy | 0% | 30% |
| Scheme accuracy | 0% | 30% |
| Mean inference latency | 18.82s | 24.83s |

Fine-tuning improved end-to-end eligibility classification accuracy by 30 percentage points and structured response validity by 40 percentage points under the tested configuration.

However, the adapted model still produced invalid structured responses in six out of ten cases. Its AutoScientist win rate was 27.17%, below the target of 70%.

The baseline's zero schema validity limits the interpretation of the comparison: the results do not establish that the baseline lacks policy reasoning ability.

These findings motivate HaqAI's hybrid architecture, where language model outputs are treated as preliminary assistance and deterministic policy rules assess confirmed applicant circumstances.

### Evaluation limitations

- The benchmark contains only ten preliminary cases.
- Strict structured-output validation affects measured classification accuracy.
- Some evaluation concepts overlap with training scenario families.
- Automatically augmented training examples were not independently reviewed.
- Results do not establish general model superiority or production readiness.

## Limitations

- Only three government schemes are supported.
- Policy coverage is incomplete and current policy requires independent confirmation.
- Synthetic augmentation may introduce inaccuracies.
- The preliminary benchmark is small.
- The fine-tuned model has not demonstrated general performance improvement.
- Live AI inference requires a compatible backend.
- Eligibility assessments are informational and do not constitute official government approval.

## Privacy

HaqAI does not require Aadhaar numbers, OTPs, passwords or bank account numbers.

## Disclaimer
 
HaqAI is an experimental educational and research prototype. It is not affiliated with the Government of India and does not determine official entitlement to government benefits.

Users should confirm eligibility and application requirements through the relevant official government portals.