import pymupdf
from docx import Document
from docx.text.paragraph import Paragraph
from docx.table import Table


# Extract text from PDF
def extract_text_from_pdf(pdf_path):
    text = ""
    document = pymupdf.open(pdf_path)

    try:
        for page in document:
            text += page.get_text() + "\n"
    finally:
        document.close()

    return text


def _paragraph_text(paragraph):
    """Preserve Word list formatting as visible bullet characters."""
    text = paragraph.text.strip()
    if not text:
        return ""

    style_name = (paragraph.style.name or "").lower() if paragraph.style else ""
    paragraph_properties = paragraph._p.pPr
    has_numbering = (
        paragraph_properties is not None
        and paragraph_properties.numPr is not None
    )
    is_list_style = "list" in style_name or "bullet" in style_name

    if has_numbering or is_list_style:
        if not text.startswith(("•", "●", "▪", "-", "*")):
            text = "• " + text

    return text


def _extract_table_text(table):
    """Extract text from table cells."""
    rows = []

    for row in table.rows:
        cells = []
        for cell in row.cells:
            cell_text = " ".join(
                value
                for value in (_paragraph_text(p) for p in cell.paragraphs)
                if value
            )
            if cell_text:
                cells.append(cell_text)

        if cells:
            rows.append(" | ".join(cells))

    return "\n".join(rows)


# Extract text from DOCX, preserving paragraphs, lists, and tables
def extract_text_from_docx(docx_path):
    document = Document(docx_path)
    content = []

    # Keep paragraphs and tables in their original document order.
    for child in document.element.body.iterchildren():
        if child.tag.endswith("}p"):
            paragraph = Paragraph(child, document)
            text = _paragraph_text(paragraph)
            if text:
                content.append(text)

        elif child.tag.endswith("}tbl"):
            table = Table(child, document)
            table_text = _extract_table_text(table)
            if table_text:
                content.append(table_text)

    return "\n".join(content)


# Automatically detect file type
def extract_resume_text(file_path):
    try:
        lower_path = str(file_path).lower()

        if lower_path.endswith(".pdf"):
            text = extract_text_from_pdf(file_path)
        elif lower_path.endswith(".docx"):
            text = extract_text_from_docx(file_path)
        else:
            raise ValueError("Unsupported file format!")

        if not text.strip():
            raise ValueError("No readable text found in resume!")

        return text

    except Exception as error:
        print("Error processing resume:", error)
        return None


# Run this test only when this file is executed directly
if __name__ == "__main__":
    resume_text = extract_resume_text("sample_resume.pdf")

    if resume_text:
        print("Resume extracted successfully!")
        print(resume_text)
