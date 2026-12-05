"""Небольшие помощники для генерации документов Word."""
from __future__ import annotations

from typing import Sequence

from docx import Document
from docx.shared import Pt


def new_document(title: str) -> Document:
    doc = Document()
    style = doc.styles["Normal"]
    style.font.name = "Calibri"
    style.font.size = Pt(11)
    doc.add_heading(title, level=0)
    return doc


def add_table(doc: Document, headers: Sequence[str], rows: Sequence[Sequence]) -> None:
    table = doc.add_table(rows=1, cols=len(headers))
    table.style = "Light Grid Accent 1"
    for cell, text in zip(table.rows[0].cells, headers):
        cell.text = str(text)
    for row in rows:
        cells = table.add_row().cells
        for cell, value in zip(cells, row):
            cell.text = str(value)


def save(doc: Document, path: str) -> str:
    doc.save(path)
    return path
