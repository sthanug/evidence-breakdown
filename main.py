import streamlit as st
from document_reader import extract_text

st.set_page_config(
    page_title="Evidence Breakdown",
    layout="centered"
)

st.title("Evidence Breakdown")

st.write(
    "Break down the evidence and own reasoning of a writing piece."
)

st.divider()

st.subheader("Upload a document")

uploaded_file = st.file_uploader(
    "Choose a PDF, DOCX, or TXT file",
    type=["pdf", "docx", "txt"]
)

if uploaded_file is not None:
    try:
        text = extract_text(uploaded_file)

        if not text.strip():
            st.warning("No readable text was found in this document.")

        else:
            st.success("Document uploaded successfully!")

            word_count = len(text.split())
            paragraph_count = len([
                p for p in text.split("\n") if p.strip()
            ])

            st.write(f"**Word count:** {word_count}")
            st.write(f"**Paragraphs:** {paragraph_count}")

            with st.expander("View extracted text"):
                st.text(text)

    except Exception as error:
        st.error(f"Could not read document: {error}")
