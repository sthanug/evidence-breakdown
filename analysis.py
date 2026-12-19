
import re


def detect_references(text):
    headings = [
        "works cited",
        "references",
        "bibliography",
        "sources"
    ]

    lines = text.splitlines()
    reference_start = None

    for i, line in enumerate(lines):
        if line.strip().lower().rstrip(":") in headings:
            reference_start = i
            break

    if reference_start is None:
        return []

    reference_text = "\n".join(lines[reference_start + 1:])

    # keep each reference together
    blocks = [
        block.strip()
        for block in re.split(r"\n\s*\n", reference_text)
        if block.strip()
    ]

    if len(blocks) > 1:
        return blocks

    entries = []
    current_entry = []

    for line in reference_text.splitlines():
        if not line.strip():
            if current_entry:
                entries.append(" ".join(current_entry))
                current_entry = []

        elif not line.startswith((" ", "\t")):
            if current_entry:
                entries.append(" ".join(current_entry))
            current_entry = [line.strip()]

        elif current_entry:
            current_entry.append(line.strip())

    if current_entry:
        entries.append(" ".join(current_entry))

    return entries


def analyze_structure(text):
    references = detect_references(text)

    headings = [
        "works cited",
        "references",
        "bibliography",
        "sources"
    ]

    lines = text.splitlines()
    body_lines = lines[:]

    # remove the reference list from the essay
    for i, line in enumerate(lines):
        if line.strip().lower().rstrip(":") in headings:
            body_lines = lines[:i]
            break

    # remove the four-line mla heading when a date is found
    nonempty_lines = [
        line.strip()
        for line in body_lines
        if line.strip()
    ]

    date_pattern = (
        r"\b(?:\d{1,2}\s+"
        r"(?:January|February|March|April|May|June|July|August|"
        r"September|October|November|December)\s+\d{4}|"
        r"(?:January|February|March|April|May|June|July|August|"
        r"September|October|November|December)\s+\d{1,2},?\s+\d{4})\b"
    )

    if len(nonempty_lines) >= 4:
        if re.search(date_pattern, nonempty_lines[3], re.IGNORECASE):
            date_line = nonempty_lines[3]

            for i, line in enumerate(body_lines):
                if line.strip() == date_line:
                    body_lines = body_lines[i + 1:]
                    break

    body_text = "\n".join(body_lines)

    # count individual parenthetical citations
    parentheticals = re.findall(r"\(([^()]*)\)", body_text)
    citations = []

    for group in parentheticals:
        parts = group.split(";")

        for part in parts:
            part = part.strip()

            mla_citation = re.search(
                r"\b[A-Z][a-zA-Z'-]+"
                r"(?:\s+(?:and|&)\s+[A-Z][a-zA-Z'-]+)?"
                r"(?:\s+et al\.?)?\s+\d+\b",
                part
            )

            apa_citation = re.search(
                r"\b[A-Z][a-zA-Z'-]+"
                r"(?:\s+(?:and|&)\s+[A-Z][a-zA-Z'-]+)?"
                r"(?:\s+et al\.?)?,\s*(?:19|20)\d{2}\b",
                part
            )

            if mla_citation or apa_citation:
                citations.append(part)

    citations.extend(references)

    # count paragraphs using the preserved paragraph breaks
    paragraphs = [
        paragraph.strip()
        for paragraph in re.split(r"\n\s*\n", body_text)
        if paragraph.strip()
    ]

    sentences = re.split(r"(?<=[.!?])\s+", body_text.strip())
    sentences = [
        sentence.strip()
        for sentence in sentences
        if sentence.strip()
    ]

    return {
        "paragraphs": paragraphs,
        "sentences": sentences,
        "citations": citations,
        "references": references,
        "paragraph_count": len(paragraphs),
        "sentence_count": len(sentences),
        "citation_count": len(citations)
    }
