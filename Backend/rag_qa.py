import os
import sys
import warnings
import logging

# Suppress warnings and logs
os.environ["HF_HUB_DISABLE_TELEMETRY"] = "1"
os.environ["TOKENIZERS_PARALLELISM"] = "false"
warnings.filterwarnings('ignore')
logging.getLogger("huggingface_hub").setLevel(logging.ERROR)
logging.getLogger("transformers").setLevel(logging.ERROR)
logging.getLogger("sentence_transformers").setLevel(logging.ERROR)

os.environ["OLLAMA_HOST"] = "http://127.0.0.1:11434"

from langchain_community.vectorstores import FAISS
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_ollama import OllamaLLM
import re

INDEX_FILE = "faiss.index"
TOP_K = 10
MAX_CONTEXT_CHARS = 3800
MODEL_NAME = "llama3:8b-instruct-q4_K_M"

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

# Load vectorstore
embeddings = HuggingFaceEmbeddings(model_name="all-MiniLM-L6-v2")
vectorstore = FAISS.load_local(INDEX_FILE.replace(".index", ""), embeddings, allow_dangerous_deserialization=True)

# Retriever
retriever = vectorstore.as_retriever(search_kwargs={"k": TOP_K})

# LLM
llm = OllamaLLM(
    model=MODEL_NAME,
    temperature=0.1,
    num_ctx=4096,
    num_predict=500,
    repeat_penalty=1.1,
    stop=["<|eot_id|>", "<|end_of_text|>"],
)

# Prompt template
prompt_template = """<|begin_of_text|><|start_header_id|>system<|end_header_id|>
You are an expert ISRO (Indian Space Research Organisation) factual assistant.
Answer questions accurately and concisely using ONLY the provided context.
NEVER hallucinate or invent facts. If information is missing, say so clearly.
Respond in plain text without markdown.
<|eot_id|><|start_header_id|>user<|end_header_id|>
Context:
{context}

Question: {question}<|eot_id|><|start_header_id|>assistant<|end_header_id|>
"""

def main():
    while True:
        query = input("\nAsk a question (type 'exit' to quit): ")
        query = normalize_query(query)

        if not query:
            print("Please enter a question.")
            continue
        if query.lower() == "exit":
            break

        try:
            docs = retriever.invoke(query)
            context = "\n\n".join([doc.page_content for doc in docs])
            sources = [doc.metadata["source"] for doc in docs]

            if len(context.strip()) < 300:
                print("\nAnswer:")
                print("The documents do not contain sufficient information to answer this question.")
                print("\nConfidence: Low")
                continue

            prompt = prompt_template.format(context=context, question=query)
            answer = llm.invoke(prompt)

            print("\nAnswer:")
            print(answer)

            conf = confidence_level(answer, context)
            print(f"\nConfidence: {conf}")

            print("\nSources:")
            for i, src in enumerate(sorted(set(sources)), 1):
                print(f"[{i}] {src}")

        except Exception as e:
            print(f"Error: {e}")

if __name__ == "__main__":
    main()