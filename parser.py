import io
import pdfplumber
from docx import Document
from docx.oxml.table import CT_Tbl
from docx.oxml.text.paragraph import CT_P
from docx.table import Table
from docx.text.paragraph import Paragraph


def _extract_docx_table_rows(tables, seen_cells):
    rows_out = []
    for table in tables:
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
                rows_out.append(" | ".join(row_values))
    return rows_out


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
    Extract text from DOCX files, including headers, footers, paragraphs, and tables
    preserved in their exact original XML document order.
    """
    if hasattr(docx_file, "seek"):
        docx_file.seek(0)

    document = Document(docx_file)
    text_parts = []
    seen_cells = set()

    # Extract header text first (often contains candidate name, email, phone, links)
    seen_headers = set()
    for section in document.sections:
        for hf in (section.header, section.footer):
            if hf is None:
                continue
            for p in hf.paragraphs:
                txt = p.text.strip()
                if txt and txt not in seen_headers:
                    seen_headers.add(txt)
                    text_parts.append(txt)
            for row_txt in _extract_docx_table_rows(hf.tables, seen_cells):
                if row_txt not in seen_headers:
                    seen_headers.add(row_txt)
                    text_parts.append(row_txt)

    # Extract body paragraphs and tables strictly in original document order
    body = getattr(document.element, "body", None)
    if body is not None:
        for child in body.iterchildren():
            if isinstance(child, CT_P):
                txt = Paragraph(child, document).text.strip()
                if txt:
                    text_parts.append(txt)
            elif isinstance(child, CT_Tbl):
                text_parts.extend(_extract_docx_table_rows([Table(child, document)], seen_cells))
    else:
        for paragraph in document.paragraphs:
            if paragraph.text and paragraph.text.strip():
                text_parts.append(paragraph.text.strip())
        text_parts.extend(_extract_docx_table_rows(document.tables, seen_cells))

    return "\n".join(text_parts).strip()


def extract_resume_bytes(file_bytes, file_name):
    """
    Extract text from raw file bytes and filename. Returns (text, error_message).
    """
    if not file_bytes or not file_name:
        return "", "No file provided."

    lower_name = file_name.lower()
    stream = io.BytesIO(file_bytes)

    try:
        if lower_name.endswith(".pdf"):
            text = extract_text_from_pdf(stream)
        elif lower_name.endswith(".docx"):
            text = extract_text_from_docx(stream)
        else:
            return "", "Unsupported file format. Please upload a PDF or DOCX file."

        if not text:
            return "", "No readable text found. Ensure the PDF/DOCX is not a scanned image or encrypted."
        return text, ""
    except Exception as e:
        return "", f"Could not read file ({type(e).__name__}): ensure it is a valid, unencrypted PDF or DOCX."


def extract_resume_text(uploaded_file):
    """
    Backward-compatible helper returning extracted text string.
    """
    if uploaded_file is None:
        return ""
    file_name = getattr(uploaded_file, "name", "") or ""
    if hasattr(uploaded_file, "getvalue"):
        data = uploaded_file.getvalue()
    else:
        if hasattr(uploaded_file, "seek"):
            uploaded_file.seek(0)
        data = uploaded_file.read()
    text, _ = extract_resume_bytes(data, file_name)
    return text
