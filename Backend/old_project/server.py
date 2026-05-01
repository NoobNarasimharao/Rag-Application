import faiss
import pickle
import re
import uuid
import json
import datetime
from typing import Dict, List, Optional

import bcrypt
import jwt
import mysql.connector
from mysql.connector import pooling
import ollama
import torch
from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException, Header
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse
from pydantic import BaseModel, EmailStr
from sentence_transformers import SentenceTransformer

# ================= CONFIG =================

INDEX_FILE = "faiss.index"
META_FILE = "chunks.pkl"

TOP_K = 8
MAX_CONTEXT_CHARS = 3000
MAX_HISTORY_TURNS = 4
import os
load_dotenv()  # loads Backend/.env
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
    print(f"MySQL connection failed: {e} — auth endpoints will be unavailable.")
    db_pool = None

MODEL_NAME = "llama3:8b-instruct-q4_K_M"
DEVICE = "cuda" if torch.cuda.is_available() else "cpu"

# ================= APP =================

app = FastAPI(title="ISRO RAG Server")

app.add_middleware(
    CORSMiddleware,
    allow_origin_regex=r"http://(localhost|127\.0\.0\.1|192\.168\.\d+\.\d+|10\.\d+\.\d+\.\d+|172\.(1[6-9]|2\d|3[01])\.\d+\.\d+)(:\d+)?",
    allow_methods=["*"],
    allow_headers=["*"],
    allow_credentials=True,
)

# ================= MEMORY =================

chat_memory: Dict[str, List[Dict[str, str]]] = {}
embedding_cache: Dict[str, object] = {}

# ================= REQUEST MODEL =================

class AskRequest(BaseModel):
    question: str
    session_id: str | None = None

# ================= HELPERS =================

def normalize_query(q: str) -> str:
    return re.sub(r"\s+", " ", q.strip())

def confidence_level(answer: str, context: str) -> str:
    a = answer.lower()
    low_signals = [
        "not mentioned", "not provided", "not specified",
        "insufficient information", "i don't know", "cannot find",
        "no information", "not available", "does not contain",
        "not found in",
    ]
    if any(x in a for x in low_signals):
        return "Low"
    if len(context) > 1500 and answer.count(".") >= 2 and len(answer) > 100:
        return "High"
    return "Medium"

def build_context(indices):
    context = ""
    for i in indices:
        text = chunks[i]["text"]
        if len(context) + len(text) > MAX_CONTEXT_CHARS:
            break
        context += text + "\n\n"
    return context.strip()

def build_prompt(context, history, query):
    hist = ""
    for h in history[-MAX_HISTORY_TURNS:]:
        hist += f"User: {h['question']}\nAssistant: {h['answer']}\n\n"

    hist_section = f"\n\nConversation History:\n{hist.strip()}" if hist.strip() else ""

    return f"""<|begin_of_text|><|start_header_id|>system<|end_header_id|>
You are an expert ISRO (Indian Space Research Organisation) factual assistant.
Your job is to answer questions accurately and concisely using ONLY the provided context.
NEVER hallucinate or invent facts. If the context does not contain the answer, say so clearly.
Do not use markdown formatting in your answers — respond in plain text.
<|eot_id|><|start_header_id|>user<|end_header_id|>{hist_section}

Context:
{context}

Question: {query}<|eot_id|><|start_header_id|>assistant<|end_header_id|>
""".strip()

# ================= LOAD =================

print("Loading FAISS index...")
index = faiss.read_index(INDEX_FILE)

with open(META_FILE, "rb") as f:
    chunks = pickle.load(f)

print(f"Loading embedder on {DEVICE}...")
embedder = SentenceTransformer(
    "all-MiniLM-L6-v2",
    device=DEVICE
)

# ---- Ollama warm-up ----
print("Warming up Ollama...")
ollama.chat(
    model=MODEL_NAME,
    messages=[{"role": "user", "content": "warm up"}],
    options={"num_predict": 1}
)
print("Server ready (GPU active).")

# ================= SSE ENDPOINT =================

@app.post("/ask/stream")
def ask_stream(req: AskRequest):

    session_id = req.session_id or str(uuid.uuid4())
    query = normalize_query(req.question)

    if session_id not in chat_memory:
        chat_memory[session_id] = []

    def event_stream():
        # immediate feedback
        yield "data: " + json.dumps({"token": "Thinking...\n"}) + "\n\n"

        # embedding (GPU + cache)
        if query in embedding_cache:
            q_emb = embedding_cache[query]
        else:
            q_emb = embedder.encode([query], convert_to_numpy=True)
            embedding_cache[query] = q_emb

        _, indices = index.search(q_emb, TOP_K)
        context = build_context(indices[0])

        if len(context) < 300:
            yield "data: " + json.dumps({"token": "Insufficient information."}) + "\n\n"
            yield "data: " + json.dumps({"confidence": "Low"}) + "\n\n"
            yield "data: [DONE]\n\n"
            return

        prompt = build_prompt(context, chat_memory[session_id], query)
        full_answer = ""

        stream = ollama.chat(
            model=MODEL_NAME,
            messages=[{"role": "user", "content": prompt}],
            stream=True,
            options={
                "temperature": 0.1,
                "num_ctx": 4096,
                "num_predict": 400,
                "repeat_penalty": 1.1,
                "stop": ["<|eot_id|>", "<|end_of_text|>"],
            }
        )

        for chunk in stream:
            token = chunk["message"].get("content", "")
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

    return StreamingResponse(
        event_stream(),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "X-Accel-Buffering": "no",
        },
    )


@app.get("/health")
def health_check():
    return {"status": "ok", "model": MODEL_NAME}


# ================= AUTH HELPERS =================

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
        raise HTTPException(status_code=401, detail="Missing or invalid token")
    token = authorization.split(" ", 1)[1]
    try:
        return jwt.decode(token, JWT_SECRET, algorithms=[JWT_ALGORITHM])
    except jwt.ExpiredSignatureError:
        raise HTTPException(status_code=401, detail="Token expired")
    except jwt.InvalidTokenError:
        raise HTTPException(status_code=401, detail="Invalid token")


# ================= AUTH ENDPOINTS =================

class RegisterRequest(BaseModel):
    name: str
    email: str
    password: str


class LoginRequest(BaseModel):
    email: str
    password: str


@app.post("/auth/register")
def register(req: RegisterRequest):
    if len(req.password) < 6:
        raise HTTPException(status_code=400, detail="Password must be at least 6 characters")

    pw_hash = bcrypt.hashpw(req.password.encode(), bcrypt.gensalt()).decode()

    conn = get_db()
    try:
        cursor = conn.cursor()
        cursor.execute(
            "INSERT INTO users (name, email, password_hash) VALUES (%s, %s, %s)",
            (req.name.strip(), req.email.strip().lower(), pw_hash),
        )
        conn.commit()
        user_id = cursor.lastrowid
    except mysql.connector.IntegrityError:
        raise HTTPException(status_code=409, detail="Email already registered")
    finally:
        cursor.close()
        conn.close()

    token = make_token(user_id, req.email, req.name)
    return {"token": token, "user": {"id": user_id, "name": req.name, "email": req.email}}


@app.post("/auth/login")
def login(req: LoginRequest):
    conn = get_db()
    try:
        cursor = conn.cursor(dictionary=True)
        cursor.execute(
            "SELECT id, name, email, password_hash FROM users WHERE email = %s",
            (req.email.strip().lower(),),
        )
        user = cursor.fetchone()
    finally:
        cursor.close()
        conn.close()

    if not user or not bcrypt.checkpw(req.password.encode(), user["password_hash"].encode()):
        raise HTTPException(status_code=401, detail="Invalid email or password")

    token = make_token(user["id"], user["email"], user["name"])
    return {"token": token, "user": {"id": user["id"], "name": user["name"], "email": user["email"]}}


@app.get("/auth/me")
def me(authorization: Optional[str] = Header(default=None)):
    payload = verify_token(authorization)
    return {"id": payload["sub"], "name": payload["name"], "email": payload["email"]}
