
import fitz
from docx import Document
from io import BytesIO


def extract_text(uploaded_file):
    file_name = uploaded_file.name.lower()
    file_bytes = uploaded_file.getvalue()

    if file_name.endswith(".pdf"):
        pdf = fitz.open(stream=file_bytes, filetype="pdf")
        pages = []

        for page in pdf:
            blocks = page.get_text("blocks", sort=True)
            page_text = [
                block[4].strip()
                for block in blocks
                if block[6] == 0 and block[4].strip()
            ]
            pages.append("\n\n".join(page_text))

        return "\n\n".join(pages)

    elif file_name.endswith(".docx"):
        document = Document(BytesIO(file_bytes))
        return "\n\n".join(
            paragraph.text
            for paragraph in document.paragraphs
            if paragraph.text.strip()
        )

    elif file_name.endswith(".txt"):
        return file_bytes.decode("utf-8")

    else:
        raise ValueError("Unsupported file format.")
