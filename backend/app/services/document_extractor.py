"""Extract searchable text from supported office document formats.

Extraction returns page/paragraph-level source units so later chunking can retain provenance.
Scanned PDFs require OCR and are not silently represented as successfully extracted text.
"""

from dataclasses import dataclass
from io import BytesIO

import fitz
from docx import Document


@dataclass(frozen=True, slots=True)
class ExtractedPage:
    """Text extracted from one source page or logical document section."""

    page_number: int
    text: str


class UnsupportedDocumentError(ValueError):
    """Raised when an upload uses a format the extractor does not support."""


class DocumentExtractor:
    """Extract text from PDF and DOCX byte streams without persisting the original file."""

    SUPPORTED_EXTENSIONS = {".pdf", ".docx"}

    def extract(self, filename: str, content: bytes) -> list[ExtractedPage]:
        """Extract page-aware text from a PDF or paragraph-grouped DOCX document."""
        extension = "." + filename.rsplit(".", 1)[-1].lower() if "." in filename else ""
        if extension not in self.SUPPORTED_EXTENSIONS:
            raise UnsupportedDocumentError(f"Unsupported file extension: {extension or 'none'}")
        if not content:
            raise ValueError("Document content must not be empty")
        if extension == ".pdf":
            with fitz.open(stream=content, filetype="pdf") as document:
                return [
                    ExtractedPage(page_number=index + 1, text=page.get_text().strip())
                    for index, page in enumerate(document)
                    if page.get_text().strip()
                ]

        document = Document(BytesIO(content))
        paragraphs = [
            paragraph.text.strip()
            for paragraph in document.paragraphs
            if paragraph.text.strip()
        ]
        if not paragraphs:
            return []
        return [ExtractedPage(page_number=1, text="\n".join(paragraphs))]
