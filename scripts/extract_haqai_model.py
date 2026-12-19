
from pathlib import Path
import json
import shutil
import tarfile
import zipfile
import hashlib

import zstandard as zstd

ROOT = Path(__file__).resolve().parents[1]

MODEL_DIR = ROOT / "models/haqai-2b-v1"

SOURCE = MODEL_DIR / "haqai_artifact.bin"
DECOMPRESSED = MODEL_DIR / "haqai_decompressed.bin"
EXTRACTED = MODEL_DIR / "extracted"


def main():

    if not SOURCE.exists():
        raise FileNotFoundError(SOURCE)

    if DECOMPRESSED.exists():
        raise FileExistsError(
            "Decompressed file already exists."
        )

    if EXTRACTED.exists():
        raise FileExistsError(
            "Extraction directory already exists."
        )

    print("Checking artifact integrity...")

    metadata = json.loads(
        (MODEL_DIR / "training_metadata.json")
        .read_text(encoding="utf-8")
    )

    digest = hashlib.sha256()

    with SOURCE.open("rb") as f:
        for chunk in iter(
            lambda: f.read(1024 * 1024), b""
        ):
            digest.update(chunk)

    if digest.hexdigest() != metadata["sha256"]:
        raise RuntimeError("Artifact checksum mismatch")

    print("Checksum verified.")
    print("Decompressing Zstandard artifact...")

    temporary = DECOMPRESSED.with_suffix(".part")

    try:
        with SOURCE.open("rb") as source:
            with temporary.open("wb") as output:

                decompressor = zstd.ZstdDecompressor()

                with decompressor.stream_reader(
                    source
                ) as reader:
                    shutil.copyfileobj(reader, output)

        temporary.rename(DECOMPRESSED)

    except Exception:
        temporary.unlink(missing_ok=True)
        raise

    print("Decompression completed.")

    print(
        "Decompressed size:",
        round(DECOMPRESSED.stat().st_size / 1e6, 2),
        "MB"
    )

    if tarfile.is_tarfile(DECOMPRESSED):

        print("Detected TAR archive.")

        with tarfile.open(DECOMPRESSED) as archive:

            print("\nARCHIVE CONTENTS:")

            for member in archive.getmembers():
                print(member.name)

            EXTRACTED.mkdir()

            archive.extractall(
                EXTRACTED,
                filter="data"
            )

    elif zipfile.is_zipfile(DECOMPRESSED):

        print("Detected ZIP archive.")

        with zipfile.ZipFile(DECOMPRESSED) as archive:

            for member in archive.infolist():

                target = (
                    EXTRACTED / member.filename
                ).resolve()

                if not target.is_relative_to(
                    EXTRACTED.resolve()
                ):
                    raise ValueError(
                        "Unsafe archive path"
                    )

                print(member.filename)

            EXTRACTED.mkdir()
            archive.extractall(EXTRACTED)

    else:

        print("Not a TAR or ZIP archive.")

        with DECOMPRESSED.open("rb") as f:
            print("Header:", f.read(64).hex(" "))

        print("Further format inspection required.")
        return

    print("\nEXTRACTED FILES:")

    for path in sorted(EXTRACTED.rglob("*")):

        if path.is_file():
            print(
                path.relative_to(MODEL_DIR),
                "|",
                path.stat().st_size,
                "bytes"
            )

    print("\nExtraction completed successfully.")


if __name__ == "__main__":
    main()