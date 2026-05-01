import os
import re
import uuid
import json
import datetime
import warnings
import logging
from typing import Dict, List, Optional

# Suppress warnings and logs
os.environ["HF_HUB_DISABLE_TELEMETRY"] = "1"
os.environ["TOKENIZERS_PARALLELISM"] = "false"
warnings.filterwarnings('ignore')
logging.getLogger("huggingface_hub").setLevel(logging.ERROR)
logging.getLogger("transformers").setLevel(logging.ERROR)
logging.getLogger("sentence_transformers").setLevel(logging.ERROR)

import bcrypt
import jwt
import mysql.connector
from mysql.connector import pooling
import ollama
from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException, Header
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse
from pydantic import BaseModel

from langchain_community.vectorstores import FAISS
from langchain_huggingface import HuggingFaceEmbeddings

# ================= CONFIG =================

INDEX_FILE = "faiss.index"
TOP_K = 12
MAX_CONTEXT_CHARS = 5000
MAX_HISTORY_TURNS = 4

load_dotenv()
os.environ["OLLAMA_HOST"] = "http://127.0.0.1:11434"

# ================= DB CONFIG =================

DB_CONFIG = {
    "host":     os.getenv("DB_HOST", "localhost"),
    "port":     int(os.getenv("DB_PORT", 3306)),
    "user":     os.getenv("DB_USER", "root"),
    "password": os.getenv("DB_PASSWORD", ""),
    "database": os.getenv("DB_NAME", "isro_rag"),
}

JWT_SECRET      = os.getenv("JWT_SECRET", "isro_super_secret_key_change_me")
JWT_EXPIRE_HRS  = int(os.getenv("JWT_EXPIRE_HOURS", 72))
JWT_ALGORITHM   = "HS256"

try:
    db_pool = pooling.MySQLConnectionPool(pool_name="isro", pool_size=5, **DB_CONFIG)
    print("MySQL connected.")
except Exception as e:
    print(f"MySQL connection failed: {e}")
    db_pool = None

MODEL_NAME = "llama3:8b-instruct-q4_K_M"

# ================= APP =================

app = FastAPI(title="ISRO RAG Server")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# ================= LOAD COMPONENTS =================

embeddings = HuggingFaceEmbeddings(model_name="all-MiniLM-L6-v2")
vectorstore = FAISS.load_local(
    INDEX_FILE.replace(".index", ""),
    embeddings,
    allow_dangerous_deserialization=True
)
retriever = vectorstore.as_retriever(search_kwargs={"k": TOP_K})

# ================= MEMORY =================

chat_memory: Dict[str, List[Dict[str, str]]] = {}

# ================= PROMPT =================

def build_prompt(context: str, history: List[Dict[str, str]], query: str) -> str:
    history_text = ""
    if history:
        for turn in history[-MAX_HISTORY_TURNS:]:
            history_text += f"Q: {turn['question']}\nA: {turn['answer']}\n\n"

    return f"""
You are an expert ISRO assistant.

Use the provided context when relevant.
If the context is insufficient, use your general knowledge.

Be accurate, concise, and factual.

{history_text}

Context:
{context}

Question: {query}

Answer:
"""

# ================= REQUEST MODEL =================

class AskRequest(BaseModel):
    question: str
    session_id: str | None = None

# ================= HELPERS =================

def normalize_query(q: str) -> str:
    return re.sub(r"\s+", " ", q.strip())

def build_context_from_docs(docs):
    context = ""
    for doc in docs:
        if len(context) + len(doc.page_content) > MAX_CONTEXT_CHARS:
            break
        context += doc.page_content + "\n\n"
    return context.strip()

def confidence_level(answer: str, context: str) -> str:
    if len(answer) < 50:
        return "Low"
    if len(context) > 1500:
        return "High"
    return "Medium"

# ================= SSE ENDPOINT =================

@app.post("/ask/stream")
def ask_stream(req: AskRequest):

    session_id = req.session_id or str(uuid.uuid4())
    query = normalize_query(req.question)

    if session_id not in chat_memory:
        chat_memory[session_id] = []

    def event_stream():
        try:
            yield "data: " + json.dumps({"token": "Thinking...\n"}) + "\n\n"

            docs = retriever.invoke(query)
            context = build_context_from_docs(docs)

            # fallback instead of blocking
            if len(context) < 300:
                context += "\n(Note: Limited context, relying on general knowledge.)"

            prompt = build_prompt(context, chat_memory[session_id], query)

            full_answer = ""

            stream = ollama.chat(
                model=MODEL_NAME,
                messages=[
                    {"role": "system", "content": "You are an expert ISRO assistant."},
                    {"role": "user", "content": prompt}
                ],
                stream=True,
                options={
                    "temperature": 0.2,
                    "num_ctx": 4096,
                    "num_predict": 400,
                }
            )

            for chunk in stream:
                token = chunk.get("message", {}).get("content", "")
                if token:
                    full_answer += token
                    yield "data: " + json.dumps({"token": token}) + "\n\n"

            conf = confidence_level(full_answer, context)

            chat_memory[session_id].append({
                "question": query,
                "answer": full_answer
            })

            yield "data: " + json.dumps({"confidence": conf}) + "\n\n"
            yield "data: [DONE]\n\n"

        except Exception as e:
            yield "data: " + json.dumps({"error": str(e)}) + "\n\n"
            yield "data: [DONE]\n\n"

    return StreamingResponse(
        event_stream(),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "X-Accel-Buffering": "no",
        },
    )

# ================= HEALTH =================

@app.get("/health")
def health_check():
    return {"status": "ok", "model": MODEL_NAME}

# ================= AUTH =================

def get_db():
    if db_pool is None:
        raise HTTPException(status_code=503, detail="Database unavailable")
    return db_pool.get_connection()

def make_token(user_id: int, email: str, name: str) -> str:
    payload = {
        "sub": str(user_id),
        "email": email,
        "name": name,
        "exp": datetime.datetime.utcnow() + datetime.timedelta(hours=JWT_EXPIRE_HRS),
    }
    return jwt.encode(payload, JWT_SECRET, algorithm=JWT_ALGORITHM)

def verify_token(authorization: Optional[str]) -> dict:
    if not authorization or not authorization.startswith("Bearer "):
        raise HTTPException(status_code=401, detail="Missing token")
    token = authorization.split(" ", 1)[1]
    return jwt.decode(token, JWT_SECRET, algorithms=[JWT_ALGORITHM])

class RegisterRequest(BaseModel):
    name: str
    email: str
    password: str

class LoginRequest(BaseModel):
    email: str
    password: str

@app.post("/auth/register")
def register(req: RegisterRequest):
    pw_hash = bcrypt.hashpw(req.password.encode(), bcrypt.gensalt()).decode()

    conn = get_db()
    cursor = conn.cursor()
    cursor.execute(
        "INSERT INTO users (name, email, password_hash) VALUES (%s, %s, %s)",
        (req.name, req.email, pw_hash),
    )
    conn.commit()
    user_id = cursor.lastrowid
    cursor.close()
    conn.close()

    token = make_token(user_id, req.email, req.name)
    return {"token": token}

@app.post("/auth/login")
def login(req: LoginRequest):
    conn = get_db()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("SELECT * FROM users WHERE email = %s", (req.email,))
    user = cursor.fetchone()
    cursor.close()
    conn.close()

    if not user or not bcrypt.checkpw(req.password.encode(), user["password_hash"].encode()):
        raise HTTPException(status_code=401, detail="Invalid credentials")

    token = make_token(user["id"], user["email"], user["name"])
    return {"token": token}

# ================= RUN =================

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)