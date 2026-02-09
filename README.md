# RAG Business Channel Classifier

A LangChain-powered RAG system that classifies businesses into channel types
(VAR, MSP, SI, ISV, Distributor, etc.) based on definitions from a PDF document.

Enter a company name or website URL → the system researches it online → then
classifies it against your channel definitions using retrieval-augmented generation.

## Architecture

```
User Input (company / URL)
        │
        ▼
┌─────────────────┐     ┌──────────────────┐
│  Web Research    │     │  PDF Loader      │
│  (DuckDuckGo +  │     │  (PyPDF →        │
│   scraping)     │     │   text chunks)   │
└────────┬────────┘     └────────┬─────────┘
         │                       │
         │                       ▼
         │              ┌──────────────────┐
         │              │  ChromaDB Vector  │
         │              │  Store            │
         │              └────────┬─────────┘
         │                       │
         ▼                       ▼
┌──────────────────────────────────────────┐
│  LangChain RetrievalQA Chain (GPT-4o)   │
│  prompt = research + retrieved defs      │
└──────────────────┬───────────────────────┘
                   │
                   ▼
          Classification Result
```

## Quick Start

```bash
# 1. Install dependencies
pip install -r requirements.txt

# 2. Set your OpenAI API key
cp .env.example .env
# edit .env and add your key

# 3. Generate the sample channel-definitions PDF (or drop your own into data/)
python create_sample_pdf.py

# 4. Run the app
streamlit run app.py
```

## Project Structure

```
├── app.py                  # Streamlit UI
├── rag_engine.py           # PDF ingestion, vector store, QA chain
├── researcher.py           # Web search + scraping for company info
├── create_sample_pdf.py    # Generates a sample channel-definitions PDF
├── data/
│   └── channel_definitions.pdf
├── requirements.txt
├── .env.example
└── .gitignore
```

## Configuration

| Variable | Default | Description |
|---|---|---|
| `OPENAI_API_KEY` | — | Required. Your OpenAI API key |
| `CHANNEL_PDF_PATH` | `data/channel_definitions.pdf` | Path to your channel definitions PDF |

You can set these in `.env` or enter them in the sidebar at runtime.

## Replacing the PDF

Drop any PDF with your own channel definitions into `data/` and update the
path in the sidebar (or the `CHANNEL_PDF_PATH` env var). The system will
re-index automatically on next run.
