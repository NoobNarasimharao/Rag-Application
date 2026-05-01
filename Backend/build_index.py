import os
import warnings
import logging

# Suppress warnings and logs
os.environ["HF_HUB_DISABLE_TELEMETRY"] = "1"
os.environ["TOKENIZERS_PARALLELISM"] = "false"
warnings.filterwarnings('ignore')
logging.getLogger("huggingface_hub").setLevel(logging.ERROR)
logging.getLogger("transformers").setLevel(logging.ERROR)
logging.getLogger("sentence_transformers").setLevel(logging.ERROR)

from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_community.vectorstores import FAISS
from langchain_community.document_loaders import TextLoader
import pickle

TEXT_FILE = "Data_In_Text.txt"
INDEX_FILE = "faiss.index"
META_FILE = "chunks.pkl"

CHUNK_SIZE = 800
CHUNK_OVERLAP = 200

def build_index():
    # Load documents
    loader = TextLoader(TEXT_FILE, encoding="utf-8")
    documents = loader.load()

    # Split text
    text_splitter = RecursiveCharacterTextSplitter(
        chunk_size=CHUNK_SIZE,
        chunk_overlap=CHUNK_OVERLAP,
        separators=["\n\n", "\n", " ", ""]
    )
    chunks = text_splitter.split_documents(documents)

    # Add source metadata
    for chunk in chunks:
        if "WIKIPEDIA" in chunk.page_content.upper():
            chunk.metadata["source"] = "Wikipedia"
        else:
            chunk.metadata["source"] = "ISRO Documents"

    # Create embeddings
    embeddings = HuggingFaceEmbeddings(model_name="all-MiniLM-L6-v2")

    # Build FAISS index
    vectorstore = FAISS.from_documents(chunks, embeddings)

    # Save index
    vectorstore.save_local(INDEX_FILE.replace(".index", ""))

    # Save chunks metadata
    with open(META_FILE, "wb") as f:
        pickle.dump(chunks, f)

    print(f"FAISS index built successfully with {len(chunks)} chunks.")

if __name__ == "__main__":
    build_index()