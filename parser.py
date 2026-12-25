import pdfplumber
from docx import Document


def extract_text_from_pdf(pdf_file):
    """
    Extract text from PDF files safely.
    """
    text_parts = []

    if hasattr(pdf_file, "seek"):
        pdf_file.seek(0)

    with pdfplumber.open(pdf_file) as pdf:
        for page in pdf.pages:
            page_text = page.extract_text()
            if page_text:
                text_parts.append(page_text)

    return "\n".join(text_parts).strip()


def extract_text_from_docx(docx_file):
    """
    Extract text from DOCX files, including both paragraphs and tables.
    """
    if hasattr(docx_file, "seek"):
        docx_file.seek(0)

    document = Document(docx_file)
    text_parts = []

    # Extract standard paragraphs
    for paragraph in document.paragraphs:
        if paragraph.text and paragraph.text.strip():
            text_parts.append(paragraph.text.strip())

    # Extract text inside tables (commonly used in modern multi-column resumes)
    seen_cells = set()
    for table in document.tables:
        for row in table.rows:
            row_values = []
            for cell in row.cells:
                cell_id = id(cell._tc)
                if cell_id in seen_cells:
                    continue
                seen_cells.add(cell_id)
                cell_text = cell.text.strip()
                if cell_text:
                    row_values.append(cell_text)
            if row_values:
                text_parts.append(" | ".join(row_values))

    return "\n".join(text_parts).strip()


def extract_resume_text(uploaded_file):
    """
    Detect file type and extract text safely.
    """
    if uploaded_file is None:
        return ""

    file_name = (getattr(uploaded_file, "name", "") or "").lower()

    try:
        if file_name.endswith(".pdf"):
            return extract_text_from_pdf(uploaded_file)

        elif file_name.endswith(".docx"):
            return extract_text_from_docx(uploaded_file)

        return ""
    except Exception:
        return ""
