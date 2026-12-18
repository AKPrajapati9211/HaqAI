
from pathlib import Path
from pypdf import PdfReader
from bs4 import BeautifulSoup

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw"
OUTPUT = ROOT / "data" / "processed"

OUTPUT.mkdir(parents=True, exist_ok=True)

for path in sorted(RAW.iterdir()):

    if path.suffix == ".pdf":
        reader = PdfReader(path)

        text = "\n\n".join(
            f"[PAGE {i + 1}]\n{page.extract_text() or ''}"
            for i, page in enumerate(reader.pages)
        )

    elif path.suffix == ".html":
        soup = BeautifulSoup(
            path.read_bytes(),
            "html.parser"
        )

        for tag in soup([
            "script", "style", "nav", "footer"
        ]):
            tag.decompose()

        text = soup.get_text(
            separator="\n",
            strip=True
        )

    else:
        continue

    output = OUTPUT / f"{path.stem}.txt"
    output.write_text(text, encoding="utf-8")

    print(f"[OK] {output.name}: {len(text)} characters")