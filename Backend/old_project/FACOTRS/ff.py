import re
from pathlib import Path

MAIN_FILE = "Data_In_Text.txt"
WIKI_FILE = "wiki_isro_projects.txt"
OUTPUT_FILE = "Data_In_Text.txt"   # overwrite intentionally

def clean_text(text: str) -> str:
    # Remove PDF font garbage
    text = re.sub(r"/uni[0-9A-Fa-f]{4}", " ", text)
    text = re.sub(r"/g\d{3,5}", " ", text)

    # Remove wikipedia citations [1], [12], etc.
    text = re.sub(r"\[\d+\]", "", text)

    # ASCII only (English-safe)
    text = text.encode("ascii", errors="ignore").decode()

    # Normalize whitespace
    text = re.sub(r"\s+", " ", text)

    return text.strip()

def valid_line(line: str) -> bool:
    if len(line) < 40:
        return False
    if not re.search(r"[A-Za-z]", line):
        return False
    return True

def process_file(path: Path):
    lines_out = []
    with path.open("r", encoding="utf-8", errors="ignore") as f:
        for raw in f:
            cleaned = clean_text(raw)
            if valid_line(cleaned):
                lines_out.append(cleaned)
    return lines_out

print("Reading main corpus...")
main_lines = process_file(Path(MAIN_FILE))

print("Reading Wikipedia additions...")
wiki_lines = process_file(Path(WIKI_FILE))

print("Deduplicating...")
seen = set()
final_lines = []

for line in main_lines + wiki_lines:
    key = line.lower()
    if key not in seen:
        seen.add(key)
        final_lines.append(line)

print("Writing final Data_In_Text.txt...")
with open(OUTPUT_FILE, "w", encoding="utf-8") as out:
    out.write("\n".join(final_lines))

print("DONE. Data_In_Text.txt refactored and updated.")
