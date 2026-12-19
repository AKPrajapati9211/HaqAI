
from pathlib import Path
import hashlib
import json
import sys
import zipfile
import tarfile

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from src.adaption_client import get_client

EXPERIMENT_ID = "64e32e99-2f97-4e89-9d27-a1c29989c063"

MODEL_DIR = ROOT / "models/haqai-2b-v1"


def calculate_sha256(path):

    digest = hashlib.sha256()

    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            digest.update(chunk)

    return digest.hexdigest()


def main():

    MODEL_DIR.mkdir(parents=True, exist_ok=True)

    client = get_client()

    status = client.autoscientist.get(EXPERIMENT_ID)

    if status.status != "succeeded":
        raise RuntimeError(
            f"Training status: {status.status}"
        )

    if not status.download_available:
        raise RuntimeError(
            "Model download is not available."
        )

    artifact = MODEL_DIR / "haqai_artifact.bin"

    if artifact.exists():
        raise FileExistsError(
            "Artifact already exists. Inspect it first."
        )

    print("Downloading HaqAI model...", flush=True)

    response = client.autoscientist.download(
        EXPERIMENT_ID,
        timeout=1800,
    )

    temporary = MODEL_DIR / "haqai_artifact.part"

    response.write_to_file(str(temporary))

    if temporary.stat().st_size == 0:
        raise RuntimeError("Downloaded artifact is empty.")

    temporary.rename(artifact)

    print("Download completed.")

    if zipfile.is_zipfile(artifact):
        destination = MODEL_DIR / "haqai_artifact.zip"
        archive_type = "zip"

    elif tarfile.is_tarfile(artifact):
        destination = MODEL_DIR / "haqai_artifact.tar"
        archive_type = "tar"

    else:
        destination = artifact
        archive_type = "unknown"

    if destination != artifact:
        artifact.rename(destination)

    metadata = {
        "experiment_id": EXPERIMENT_ID,
        "base_model": "Qwen/Qwen3.5-2B",
        "model_name": "HaqAI-2B-v1",
        "artifact": destination.name,
        "archive_type": archive_type,
        "size_bytes": destination.stat().st_size,
        "sha256": calculate_sha256(destination),
        "training_status": status.model_dump(mode="json"),
    }

    (MODEL_DIR / "training_metadata.json").write_text(
        json.dumps(metadata, indent=2),
        encoding="utf-8",
    )

    print(json.dumps(metadata, indent=2))

    print("\nARTIFACT CONTENTS:")

    if archive_type == "zip":

        with zipfile.ZipFile(destination) as archive:
            for name in archive.namelist()[:100]:
                print(name)

    elif archive_type == "tar":

        with tarfile.open(destination) as archive:
            for member in archive.getmembers()[:100]:
                print(member.name)

    else:
        print("Unknown format. Inspect before loading.")


if __name__ == "__main__":
    main()