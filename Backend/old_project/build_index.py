import faiss
import pickle
import torch
from sentence_transformers import SentenceTransformer

TEXT_FILE = "Data_In_Text.txt"
INDEX_FILE = "faiss.index"
META_FILE = "chunks.pkl"

CHUNK_SIZE = 800
CHUNK_OVERLAP = 200
BATCH_SIZE = 64   # RTX 4050 friendly


def chunk_text_with_source(text):
    chunks = []
    start = 0
    current_source = "ISRO Documents"

    while start < len(text):
        end = start + CHUNK_SIZE
        chunk = text[start:end].strip()

        if "===== WIKIPEDIA PAGE:" in chunk:
            current_source = "Wikipedia"

        if len(chunk) > 120:
            chunks.append({
                "text": chunk,
                "source": current_source
            })

        start += CHUNK_SIZE - CHUNK_OVERLAP

    return chunks


print("Loading corpus...")
with open(TEXT_FILE, "r", encoding="utf-8") as f:
    text = f.read()

chunks = chunk_text_with_source(text)
print(f"Total chunks: {len(chunks)}")

device = "cuda" if torch.cuda.is_available() else "cpu"
print(f"Embedding device: {device}")

model = SentenceTransformer("all-MiniLM-L6-v2", device=device)

if device == "cuda":
    model = model.half()   # FP16 = faster + less VRAM

texts = [c["text"] for c in chunks]

print("Generating embeddings...")
embeddings = model.encode(
    texts,
    batch_size=BATCH_SIZE,
    show_progress_bar=True,
    convert_to_numpy=True
)

dim = embeddings.shape[1]
index = faiss.IndexFlatL2(dim)
index.add(embeddings)

faiss.write_index(index, INDEX_FILE)

with open(META_FILE, "wb") as f:
    pickle.dump(chunks, f)

print("FAISS index built successfully.")
