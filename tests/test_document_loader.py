
from pathlib import Path

import pytest
from docx import Document
from pypdf import PdfWriter

from app.ingestion.document_loader import (
    load_document,
    load_txt,
    load_csv,
    load_markdown,
    load_pdf,
    load_docx
)


def test_load_txt(tmp_path):
    file_path = tmp_path / "sample.txt"
    file_path.write_text("Datheon internship project", encoding="utf-8")

    assert load_txt(file_path) == "Datheon internship project"


def test_load_csv(tmp_path):
    file_path = tmp_path / "sample.csv"
    file_path.write_text(
        "Name,Department\nAkash,Engineering",
        encoding="utf-8"
    )

    result = load_csv(file_path)

    assert "Name | Department" in result
    assert "Akash | Engineering" in result


def test_load_markdown(tmp_path):
    file_path = tmp_path / "sample.md"
    file_path.write_text("# Datheon Project", encoding="utf-8")

    assert load_markdown(file_path) == "# Datheon Project"


def test_load_pdf(tmp_path):
    file_path = tmp_path / "sample.pdf"

    writer = PdfWriter()
    writer.add_blank_page(width=300, height=300)

    with open(file_path, "wb") as file:
        writer.write(file)

    # A blank PDF has no extractable text.
    assert load_pdf(file_path) == ""


def test_load_docx(tmp_path):
    file_path = tmp_path / "sample.docx"

    document = Document()
    document.add_paragraph("Datheon DOCX Test")
    document.add_paragraph("Engineering department")
    document.save(file_path)

    result = load_docx(file_path)

    assert "Datheon DOCX Test" in result
    assert "Engineering department" in result


def test_unsupported_file_format(tmp_path):
    file_path = tmp_path / "sample.xyz"
    file_path.write_text("Test", encoding="utf-8")

    with pytest.raises(ValueError):
        load_document(file_path)


def test_missing_file():
    with pytest.raises(FileNotFoundError):
        load_document(Path("missing_file.txt"))
