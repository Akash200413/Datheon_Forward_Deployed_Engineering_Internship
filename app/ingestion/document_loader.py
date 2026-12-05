
from pathlib import Path
from typing import Union
import csv

from pypdf import PdfReader
from docx import Document


def load_pdf(file_path: Union[str, Path]) -> str:
    """Extract text from a PDF document."""

    reader = PdfReader(str(file_path))
    extracted_text = []

    for page in reader.pages:
        text = page.extract_text()
        if text:
            extracted_text.append(text)

    return "\n".join(extracted_text)


def load_docx(file_path: Union[str, Path]) -> str:
    """Extract text from a Word document."""

    document = Document(str(file_path))

    extracted_text = [
        paragraph.text
        for paragraph in document.paragraphs
        if paragraph.text.strip()
    ]

    return "\n".join(extracted_text)


def load_txt(file_path: Union[str, Path]) -> str:
    """Extract text from a TXT document."""

    return Path(file_path).read_text(encoding="utf-8")


def load_csv(file_path: Union[str, Path]) -> str:
    """Extract structured text from a CSV document."""

    rows = []

    with open(file_path, "r", encoding="utf-8-sig", newline="") as file:
        reader = csv.reader(file)

        for row in reader:
            cleaned_row = [cell.strip() for cell in row]

            if any(cleaned_row):
                rows.append(" | ".join(cleaned_row))

    return "\n".join(rows)


def load_markdown(file_path: Union[str, Path]) -> str:
    """Extract text from a Markdown document."""

    return Path(file_path).read_text(encoding="utf-8")


def load_document(file_path: Union[str, Path]) -> str:
    """Load a supported document."""

    path = Path(file_path)

    if not path.exists():
        raise FileNotFoundError(f"File not found: {path}")

    extension = path.suffix.lower()

    if extension == ".pdf":
        return load_pdf(path)

    elif extension == ".docx":
        return load_docx(path)

    elif extension == ".txt":
        return load_txt(path)

    elif extension == ".csv":
        return load_csv(path)

    elif extension in [".md", ".markdown"]:
        return load_markdown(path)

    else:
        raise ValueError(
            f"Unsupported file format: {extension}"
        )
