"""
RAG engine: loads the channel-definitions PDF into a Chroma vector store
and exposes a retrieval-augmented QA chain using LCEL.
"""

import hashlib
import json
import os
import shutil
from pathlib import Path
from operator import itemgetter

from langchain_community.document_loaders import PyPDFLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_community.vectorstores import Chroma
from langchain_openai import OpenAIEmbeddings, ChatOpenAI
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser
from langchain_core.runnables import RunnablePassthrough

PDF_PATH = os.getenv("CHANNEL_PDF_PATH", "data/channel_definitions.pdf")
CHROMA_DIR = ".chroma_db"


def load_and_split_pdf(pdf_path: str = PDF_PATH):
    loader = PyPDFLoader(pdf_path)
    pages = loader.load()
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=800,
        chunk_overlap=150,
        separators=["\n\n", "\n", ". ", " ", ""],
    )
    return splitter.split_documents(pages)


def _pdf_hash(pdf_path: str) -> str:
    """Return MD5 hex digest of the PDF file for change detection."""
    h = hashlib.md5()
    with open(pdf_path, "rb") as f:
        for chunk in iter(lambda: f.read(8192), b""):
            h.update(chunk)
    return h.hexdigest()


def _needs_reindex(persist_dir: str, pdf_path: str) -> bool:
    """Check if the PDF changed since last indexing."""
    meta_file = Path(persist_dir) / "_pdf_hash.json"
    current_hash = _pdf_hash(pdf_path)
    if meta_file.exists():
        stored = json.loads(meta_file.read_text())
        if stored.get("hash") == current_hash:
            return False
    return True


def _save_index_meta(persist_dir: str, pdf_path: str):
    meta_file = Path(persist_dir) / "_pdf_hash.json"
    meta_file.write_text(json.dumps({"hash": _pdf_hash(pdf_path)}))


def build_vectorstore(docs, persist_dir: str = CHROMA_DIR, pdf_path: str = PDF_PATH):
    embeddings = OpenAIEmbeddings(model="text-embedding-3-small")

    # Reuse existing index only if the PDF hasn't changed
    if Path(persist_dir).exists() and not _needs_reindex(persist_dir, pdf_path):
        vectorstore = Chroma(
            persist_directory=persist_dir,
            embedding_function=embeddings,
        )
        if vectorstore._collection.count() > 0:
            return vectorstore

    # PDF changed or no index yet — rebuild
    if Path(persist_dir).exists():
        shutil.rmtree(persist_dir)

    vectorstore = Chroma.from_documents(
        docs,
        embedding=embeddings,
        persist_directory=persist_dir,
    )
    _save_index_meta(persist_dir, pdf_path)
    return vectorstore


CLASSIFY_PROMPT = ChatPromptTemplate.from_template(
    """You are a channel-classification expert. Use ONLY the channel
definitions provided below to classify the company or business described in the
question.

--- CHANNEL DEFINITIONS ---
{context}
--- END DEFINITIONS ---

Instructions:
1. Read the company research information in the question.
2. Match the company against the channel definitions above.
3. Pick the BEST matching channel type (you may pick up to 2 if the company
   clearly spans multiple models).
4. Explain WHY this classification fits in 2-3 concise bullet points.
5. Rate your confidence: High / Medium / Low.

Question:
{question}

Answer (use this format):
**Channel Classification:** <type(s)>
**Confidence:** <High/Medium/Low>
**Reasoning:**
- bullet 1
- bullet 2
- bullet 3
"""
)


def _format_docs(docs):
    return "\n\n".join(doc.page_content for doc in docs)


# ── convenience: one-call init ─────────────────────────────────────────
_vectorstore = None
_retriever = None
_chain = None


def init():
    global _vectorstore, _retriever, _chain
    docs = load_and_split_pdf()
    _vectorstore = build_vectorstore(docs)
    _retriever = _vectorstore.as_retriever(search_kwargs={"k": 6})
    llm = ChatOpenAI(model="gpt-4o-mini", temperature=0)

    _chain = (
        {
            "context": itemgetter("question") | _retriever | _format_docs,
            "question": itemgetter("question"),
        }
        | CLASSIFY_PROMPT
        | llm
        | StrOutputParser()
    )
    return _chain


def classify(question: str) -> dict:
    """Run classification and return result + source documents."""
    global _chain, _retriever
    if _chain is None:
        init()

    # Get source docs for display
    source_docs = _retriever.invoke(question)
    # Run the chain
    result = _chain.invoke({"question": question})

    return {
        "result": result,
        "source_documents": source_docs,
    }
