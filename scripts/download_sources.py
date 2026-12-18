
from pathlib import Path
from datetime import datetime, timezone
import hashlib
import json
import requests

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw"
RAW.mkdir(parents=True, exist_ok=True)

SOURCES = {
    "pm_kisan.pdf":
        "https://pmkisan.gov.in/Documents/"
        "RevisedPM-KISANOperationalGuidelines%28English%29.pdf",

    "pm_kisan_faq.pdf":
        "https://pmkisan.gov.in/Documents/RevisedFAQ.pdf",

    "pm_kisan_notice.html":
        "https://www.pmkisan.gov.in/",

    "pm_ujjwala.html":
        "https://pmuy.gov.in/ujjwala2.html",

    "pm_ujjwala_faq.html":
        "https://pmuy.gov.in/faq.html",

    "pm_vishwakarma.pdf":
        "https://www.dcmsme.gov.in/PMV-Ebook/PMV.pdf",

    "pm_vishwakarma_overview.html":
        "https://www.pib.gov.in/PressNoteDetails.aspx"
        "?ModuleId=3&NoteId=159998&lang=8&reg=20",
}

manifest = []

for filename, url in SOURCES.items():
    try:
        response = requests.get(
            url,
            timeout=90,
            headers={"User-Agent": "Mozilla/5.0"}
        )
        response.raise_for_status()

        content = response.content

        if filename.endswith(".pdf"):
            if not content.startswith(b"%PDF"):
                raise ValueError("Response is not a PDF")

        path = RAW / filename
        path.write_bytes(content)

        manifest.append({
            "file": filename,
            "url": url,
            "retrieved_at": datetime.now(
                timezone.utc
            ).isoformat(),
            "sha256": hashlib.sha256(content).hexdigest(),
            "size_bytes": len(content),
        })

        print(f"[OK] {filename}")

    except Exception as exc:
        print(f"[FAILED] {filename}: {exc}")

(RAW / "manifest.json").write_text(
    json.dumps(manifest, indent=2),
    encoding="utf-8"
)

print(f"Downloaded {len(manifest)}/{len(SOURCES)} sources")