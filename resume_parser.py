
import pymupdf
from docx import Document


# Extract text from PDF
def extract_text_from_pdf(pdf_path):
    text = ""

    document = pymupdf.open(pdf_path)

    try:
        for page in document:
            text += page.get_text()
    finally:
        document.close()

    return text


# Extract text from DOCX
def extract_text_from_docx(docx_path):
    document = Document(docx_path)

    text = ""

    for paragraph in document.paragraphs:
        text += paragraph.text + "\n"

    return text


# Automatically detect file type
def extract_resume_text(file_path):

    try:
        if file_path.lower().endswith(".pdf"):
            text = extract_text_from_pdf(file_path)

        elif file_path.lower().endswith(".docx"):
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
