"""
Streamlit UI for the RAG Business Channel Classifier.
Run with: streamlit run app.py
"""

import os
import streamlit as st
from dotenv import load_dotenv

load_dotenv()

# ── Page config ─────────────────────────────────────────────────────────
st.set_page_config(page_title="Channel Classifier", page_icon="🏢", layout="centered")

st.title("Business Channel Classifier")
st.markdown(
    "Enter a **company name** or **website URL** and this tool will research "
    "the company and classify it into a channel type using the definitions "
    "from your PDF."
)

# ── Sidebar: API key + PDF path ─────────────────────────────────────────
with st.sidebar:
    st.header("Settings")
    api_key = st.text_input(
        "OpenAI API Key",
        type="password",
        value=os.getenv("OPENAI_API_KEY", ""),
        help="Required. Get one at https://platform.openai.com/api-keys",
    )
    pdf_path = st.text_input(
        "PDF Path",
        value=os.getenv("CHANNEL_PDF_PATH", "data/channel_definitions.pdf"),
        help="Path to the channel definitions PDF.",
    )
    if api_key:
        os.environ["OPENAI_API_KEY"] = api_key
    if pdf_path:
        os.environ["CHANNEL_PDF_PATH"] = pdf_path

    st.markdown("---")
    st.markdown(
        "**How it works**\n"
        "1. Loads channel definitions from your PDF\n"
        "2. Searches the web for company info\n"
        "3. Uses RAG to classify the company"
    )

# ── Main input ──────────────────────────────────────────────────────────
company_input = st.text_input(
    "Company name or website URL",
    placeholder="e.g. Accenture, https://www.cdw.com, Datto ...",
)

if st.button("Classify", type="primary", use_container_width=True):
    if not api_key:
        st.error("Please enter your OpenAI API key in the sidebar.")
    elif not company_input.strip():
        st.warning("Please enter a company name or URL.")
    else:
        with st.spinner(f"Researching **{company_input}** ..."):
            # Lazy-import so the page loads fast even before the key is set
            from researcher import research_company, classify_company

            # Step 1: show research
            research_text = research_company(company_input)

        with st.expander("Raw research data", expanded=False):
            st.text(research_text)

        with st.spinner("Classifying with RAG ..."):
            result = classify_company(company_input)

        # Step 2: show classification
        st.markdown("---")
        st.subheader("Classification Result")
        st.markdown(result["result"])

        # Source chunks
        with st.expander("Source chunks from PDF", expanded=False):
            for i, doc in enumerate(result.get("source_documents", []), 1):
                st.markdown(f"**Chunk {i}** (page {doc.metadata.get('page', '?')})")
                st.text(doc.page_content[:500])
                st.markdown("---")

# ── Footer ──────────────────────────────────────────────────────────────
st.markdown("---")
st.caption("Powered by LangChain + OpenAI + ChromaDB")
