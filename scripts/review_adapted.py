
from pathlib import Path
import json

ROOT = Path(__file__).resolve().parents[1]

CANDIDATES = (
    ROOT / "reports/adapted_review_candidates.jsonl"
)

APPROVED = (
    ROOT / "reports/approved_adapted_rows.json"
)

REVIEWED = (
    ROOT / "reports/reviewed_adapted_rows.json"
)


def load_ids(path):
    if path.exists():
        return set(json.loads(
            path.read_text(encoding="utf-8-sig")
        ))
    return set()


def save_ids(path, values):
    path.write_text(
        json.dumps(sorted(values), indent=2),
        encoding="utf-8",
    )


def main():

    rows = [
        json.loads(line)
        for line in CANDIDATES.read_text(
            encoding="utf-8"
        ).splitlines()
        if line.strip()
    ]

    approved = load_ids(APPROVED)
    reviewed = load_ids(REVIEWED)

    for row in rows:

        row_id = row["row"]

        if row_id in reviewed:
            continue

        print("\n" + "=" * 70)
        print("ROW:", row_id)

        print("\nQUESTION:")
        print(row["question"])

        print("\nORIGINAL ANSWER:")
        print(json.dumps(
            row["original_answer"],
            ensure_ascii=False,
            indent=2,
        ))

        print("\nADAPTED ANSWER:")
        print(json.dumps(
            row["adapted_answer"],
            ensure_ascii=False,
            indent=2,
        ))

        while True:
            choice = input(
                "\n[a] Approve | [r] Reject | "
                "[s] Skip | [q] Quit: "
            ).strip().lower()

            if choice in {"a", "r", "s", "q"}:
                break

        if choice == "q":
            break

        if choice == "s":
            continue

        reviewed.add(row_id)

        if choice == "a":
            approved.add(row_id)
        else:
            approved.discard(row_id)

        save_ids(APPROVED, approved)
        save_ids(REVIEWED, reviewed)

    print("\nApproved:", len(approved))
    print("Reviewed:", len(reviewed))
    print("Remaining:", len(rows) - len(reviewed))


if __name__ == "__main__":
    main()