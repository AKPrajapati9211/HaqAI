from pathlib import Path
import hashlib
import json
from datetime import datetime, timezone

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw"
REPORTS = ROOT / "reports"

EXPECTED_FILES = [
"pm_kisan.pdf",
"pm_kisan_faq.pdf",
"pm_kisan_notice.html",
"pm_ujjwala.html",
"pm_ujjwala_faq.html",
"pm_vishwakarma.pdf",
"pm_vishwakarma_overview.html",
]

def main():
    manifest_path = RAW / "manifest.json"

    manifest = json.loads(
        manifest_path.read_text(encoding="utf-8-sig")
    )

    existing = {
        entry["file"]: entry
        for entry in manifest
    }

    records = []

    for filename in EXPECTED_FILES:
        path = RAW / filename

        if not path.exists():
            records.append({
                "file": filename,
                "status": "MISSING",
            })
            continue

        content = path.read_bytes()
        checksum = hashlib.sha256(content).hexdigest()
        previous = existing.get(filename, {})

        records.append({
            "file": filename,
            "status": "PRESENT",
            "size_bytes": len(content),
            "sha256": checksum,
            "source_url": previous.get("url"),
            "retrieved_at": previous.get("retrieved_at"),
            "manifest_tracked": filename in existing,
            "checksum_matches_manifest": (
                checksum == previous["sha256"]
                if previous.get("sha256")
                else None
            ),
            "provenance_verified": False,
        })

    report = {
        "audited_at": datetime.now(
            timezone.utc
        ).isoformat(),
        "expected_sources": len(EXPECTED_FILES),
        "present_sources": sum(
            r["status"] == "PRESENT"
            for r in records
        ),
        "manifest_tracked_sources": sum(
            r.get("manifest_tracked", False)
            for r in records
        ),
        "sources": records,
    }

    REPORTS.mkdir(parents=True, exist_ok=True)

    output = REPORTS / "source_audit.json"

    output.write_text(
        json.dumps(report, indent=2),
        encoding="utf-8",
    )

    print(json.dumps(report, indent=2))
    print(f"\nAudit saved to: {output}")

if __name__ == "__main__":
    main()