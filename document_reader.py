
import fitz
from docx import Document
from io import BytesIO


def extract_text(uploaded_file):
    file_name = uploaded_file.name.lower()
    file_bytes = uploaded_file.getvalue()

    if file_name.endswith(".pdf"):
        pdf = fitz.open(stream=file_bytes, filetype="pdf")
        pages = []
        in_references = False

        for page_number, page in enumerate(pdf):
            page_lines = []
            data = page.get_text("dict", sort=True)

            for block in data["blocks"]:
                if block.get("type") != 0:
                    continue

                for line in block["lines"]:
                    spans = line["spans"]
                    line_text = "".join(
                        span["text"] for span in spans
                    ).replace("\u200b", "").strip()

                    if not line_text:
                        continue

                    x_position = min(
                        span["bbox"][0]
                        for span in spans
                        if span["text"].strip()
                    )

                    if line_text.lower().rstrip(":") in [
                        "works cited",
                        "references",
                        "bibliography",
                        "sources"
                    ]:
                        in_references = True

                    if in_references:
                        if x_position <= 80 and page_lines:
                            page_lines.append("")

                    elif page_number > 0 or line["bbox"][1] > 270:
                        if 100 <= x_position <= 120 and page_lines:
                            page_lines.append("")

                    page_lines.append(line_text)

            pages.append("\n".join(page_lines))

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
