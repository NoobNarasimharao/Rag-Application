import wikipediaapi
import re
import time
import random
from collections import deque
from requests.exceptions import RequestException

# ================= CONFIG =================

OUTPUT_RAW = "wiki_isro_knowledge.txt"

START_PAGE = "Indian Space Research Organisation"
MAX_PAGES = 250          # hard stop
SLEEP_RANGE = (1.2, 2.5) # polite crawling

# ================= WIKI SETUP =================

wiki = wikipediaapi.Wikipedia(
    language="en",
    user_agent="isro-rag-project/1.0 (education)",
    extract_format=wikipediaapi.ExtractFormat.WIKI
)

# ================= FILTERS =================

BAD_PREFIXES = (
    "Template:",
    "Template talk:",
    "Category:",
    "Help:",
    "Wikipedia:",
    "Portal:",
    "File:"
)

def is_bad_page(title: str) -> bool:
    return title.startswith(BAD_PREFIXES)

def is_relevant(title: str) -> bool:
    keywords = [
        "ISRO", "Indian Space", "Chandrayaan", "Gaganyaan",
        "PSLV", "GSLV", "LVM", "Sriharikota",
        "Vikram Sarabhai", "Satish Dhawan",
        "Mars Orbiter", "Aditya", "NavIC",
        "Indian satellite", "Space programme of India"
    ]
    t = title.lower()
    return any(k.lower() in t for k in keywords)

def clean_text(text: str) -> str:
    text = re.sub(r"\n{3,}", "\n\n", text)
    text = re.sub(r"\[[0-9]+\]", "", text)
    text = re.sub(r"\s+", " ", text)
    return text.strip()

# ================= CRAWLER =================

visited = set()
queue = deque([START_PAGE])

with open(OUTPUT_RAW, "w", encoding="utf-8") as out:

    while queue and len(visited) < MAX_PAGES:
        title = queue.popleft()

        if title in visited or is_bad_page(title):
            continue

        try:
            page = wiki.page(title)
            if not page.exists():
                continue

            visited.add(title)
            print(f"Fetching: {title}")

            out.write(f"\n\n===== {title.upper()} =====\n\n")
            out.write(clean_text(page.text))
            out.write("\n")

            # polite delay
            time.sleep(random.uniform(*SLEEP_RANGE))

            # LINKS
            try:
                for link in page.links.keys():
                    if (
                        link not in visited
                        and not is_bad_page(link)
                        and is_relevant(link)
                    ):
                        queue.append(link)
            except RequestException:
                print(f"Link fetch failed: {title}")

        except RequestException:
            print(f"Network error, skipping: {title}")
            time.sleep(5)
            continue

print(f"\nDONE. Pages collected safely: {len(visited)}")
