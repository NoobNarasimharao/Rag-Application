import re
from pathlib import Path

# ---------- CONFIG ----------
INPUT_FILES = [
    "Data_In_Text.txt",
    "wiki_isro_knowledge.txt"
]

OUTPUT_FILE = "final_clean_corpus.txt"
# ----------------------------


def clean_text(text: str) -> str:
    text = re.sub(r"/uni[0-9A-Fa-f]{4}", " ", text)
    text = re.sub(r"/g[0-9]{3,5}", " ", text)
    text = text.replace("/", " ")
    text = text.encode("ascii", errors="ignore").decode()
    text = re.sub(r"[^\w\s\.\,\-\(\)]", " ", text)
    text = re.sub(r"\s+", " ", text)
    return text.strip()


def is_valid_paragraph(p: str) -> bool:
    if len(p) < 80:
        return False
    letters = sum(c.isalpha() for c in p)
    return letters / max(len(p), 1) > 0.6


def normalize_for_dedupe(text: str) -> str:
    """Aggressive normalization for repetition removal"""
    text = text.lower()
    text = re.sub(r"\s+", " ", text)
    text = re.sub(r"[^\w\s]", "", text)
    return text.strip()


def process_files():
    seen = set()
    final_paragraphs = []

    for file in INPUT_FILES:
        path = Path(file)
        if not path.exists():
            print(f"Skipping missing file: {file}")
            continue

        print(f"Processing: {file}")
        raw = path.read_text(encoding="utf-8", errors="ignore")

        paragraphs = re.split(r"\n\s*\n", raw)

        for p in paragraphs:
            p = clean_text(p)
            if not is_valid_paragraph(p):
                continue

            key = normalize_for_dedupe(p)
            if key in seen:
                continue

            seen.add(key)
            final_paragraphs.append(p)

    Path(OUTPUT_FILE).write_text(
        "\n\n".join(final_paragraphs),
        encoding="utf-8"
    )

    print(f"\nDONE → Final deduplicated corpus saved as: {OUTPUT_FILE}")
    print(f"Total unique paragraphs: {len(final_paragraphs)}")


if __name__ == "__main__":
    process_files()
