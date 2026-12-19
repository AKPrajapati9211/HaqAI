
from pathlib import Path
import json
import struct
import zipfile
import tarfile

ROOT = Path(__file__).resolve().parents[1]

PATH = ROOT / "models/haqai-2b-v1/haqai_artifact.bin"


def main():

    size = PATH.stat().st_size

    print("File:", PATH.name)
    print("Size in MB:", round(size / 1_000_000, 2))

    with PATH.open("rb") as f:
        header = f.read(64)

    print("Header HEX:", header.hex(" "))
    print("Header RAW:", repr(header))

    if zipfile.is_zipfile(PATH):
        print("FORMAT: ZIP")

        with zipfile.ZipFile(PATH) as archive:
            print(archive.namelist()[:30])

        return

    if tarfile.is_tarfile(PATH):
        print("FORMAT: TAR")
        return

    if header.startswith(b"GGUF"):
        print("FORMAT: GGUF")
        return

    if header.startswith(b"\x1f\x8b"):
        print("FORMAT: GZIP")
        return

    if header.startswith(b"\x28\xb5\x2f\xfd"):
        print("FORMAT: Zstandard")
        return

    # Safetensors stores its JSON header length
    # in the first eight bytes.
    header_size = struct.unpack("<Q", header[:8])[0]

    if 0 < header_size <= min(
        size - 8, 100_000_000
    ):
        try:
            with PATH.open("rb") as f:
                f.seek(8)
                metadata = json.loads(
                    f.read(header_size)
                )

            tensors = {
                k: v
                for k, v in metadata.items()
                if k != "__metadata__"
            }

            if tensors and all(
                isinstance(v, dict)
                and "dtype" in v
                and "shape" in v
                and "data_offsets" in v
                for v in tensors.values()
            ):
                print("FORMAT: SAFETENSORS")
                print("Tensor count:", len(tensors))

                print("\nMETADATA:")
                print(json.dumps(
                    metadata.get("__metadata__", {}),
                    indent=2
                ))

                print("\nFIRST 15 TENSORS:")

                for name, info in list(
                    tensors.items()
                )[:15]:
                    print(
                        name,
                        info.get("shape"),
                        info.get("dtype")
                    )

                return

        except (ValueError, UnicodeError):
            pass

    print("FORMAT: UNKNOWN")
    print("Further inspection required.")


if __name__ == "__main__":
    main()