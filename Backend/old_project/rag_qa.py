import os
os.environ["OLLAMA_HOST"] = "http://127.0.0.1:11434"

import faiss
import pickle
import ollama
import re
import torch
from sentence_transformers import SentenceTransformer

# -------------------- CONFIG --------------------

INDEX_FILE = "faiss.index"
META_FILE = "chunks.pkl"

TOP_K = 10
MAX_CONTEXT_CHARS = 3800
MODEL_NAME = "llama3:8b-instruct-q4_K_M"

# -------------------- HELPERS --------------------

def normalize_query(q: str) -> str:
    return re.sub(r"\s+", " ", q.strip())


def confidence_level(answer: str, context: str) -> str:
    a = answer.lower()
    low_signals = [
        "not mentioned", "not provided", "not specified",
        "insufficient information", "does not contain",
        "i don't know", "cannot find", "no information",
        "not available", "not found in",
    ]
    if any(x in a for x in low_signals):
        return "Low"
    if len(context) > 2500 and answer.count(".") >= 3 and len(answer) > 150:
        return "High"
    return "Medium"


# -------------------- LOAD INDEX --------------------

print("Loading FAISS index...")
index = faiss.read_index(INDEX_FILE)

with open(META_FILE, "rb") as f:
    chunks = pickle.load(f)

device = "cuda" if torch.cuda.is_available() else "cpu"
print(f"Embedding device: {device}")

print("Loading embedding model...")
model = SentenceTransformer("all-MiniLM-L6-v2", device=device)
if device == "cuda":
    model = model.half()  # FP16 for speed


# -------------------- MAIN LOOP --------------------

while True:
    query = input("\nAsk a question (type 'exit' to quit): ")
    query = normalize_query(query)

    if not query:
        print("Please enter a question.")
        continue
    if query.lower() == "exit":
        break

    # ---- Embed query ----
    query_embedding = model.encode([query], convert_to_numpy=True)

    # ---- Retrieve context ----
    _, indices = index.search(query_embedding, TOP_K)

    context = ""
    sources = []

    for i in indices[0]:
        chunk = chunks[i]
        if len(context) + len(chunk["text"]) > MAX_CONTEXT_CHARS:
            break
        context += chunk["text"] + "\n\n"
        sources.append(chunk["source"])

    # Fast fail
    if len(context.strip()) < 300:
        print("\nAnswer:")
        print("The documents do not contain sufficient information to answer this question.")
        print("\nConfidence: Low")
        continue

    # ---- Prompt ----
    prompt = f"""<|begin_of_text|><|start_header_id|>system<|end_header_id|>
You are an expert ISRO (Indian Space Research Organisation) factual assistant.
Answer questions accurately and concisely using ONLY the provided context.
NEVER hallucinate or invent facts. If information is missing, say so clearly.
Respond in plain text without markdown.
<|eot_id|><|start_header_id|>user<|end_header_id|>
Context:
{context}

Question: {query}<|eot_id|><|start_header_id|>assistant<|end_header_id|>
"""

    print("\nAnswer:")
    full_answer = ""

    try:
        stream = ollama.chat(
            model=MODEL_NAME,
            messages=[{
                "role": "user",
                "content": prompt
            }],
            stream=True,
            options={
                "temperature": 0.1,
                "top_p": 0.9,
                "num_ctx": 4096,
                "num_predict": 500,
                "repeat_penalty": 1.1,
                "stop": ["<|eot_id|>", "<|end_of_text|>"],
            }
        )
        for chunk in stream:
            token = chunk["message"]["content"]
            print(token, end="", flush=True)
            full_answer += token

    except Exception as e:
        print("\n\nLLM is not responding. Make sure Ollama is running and the model is pulled.")
        print(f"Error: {e}")
        continue

    conf = confidence_level(full_answer, context)

    print(f"\n\nConfidence: {conf}")

    print("\nSources:")
    for i, src in enumerate(sorted(set(sources)), 1):
        print(f"[{i}] {src}")