import io
import pdfplumber
from docx import Document


class TextExtractor:
    """Handles text extraction from PDF and DOCX files."""

    @staticmethod
    def extract_from_pdf(file_bytes: bytes) -> str:
        """
        Extract text content from a PDF file.

        Args:
            file_bytes: Raw bytes of the PDF file

        Returns:
            Extracted text as a single string
        """
        text_chunks = []

        with pdfplumber.open(io.BytesIO(file_bytes)) as pdf:
            for page in pdf.pages:
                page_text = page.extract_text()
                if page_text:
                    text_chunks.append(page_text)

        return "\n".join(text_chunks)

    @staticmethod
    def extract_from_docx(file_bytes: bytes) -> str:
        """
        Extract text content from a DOCX file.

        Args:
            file_bytes: Raw bytes of the DOCX file

        Returns:
            Extracted text as a single string
        """
        doc = Document(io.BytesIO(file_bytes))
        paragraphs = [p.text for p in doc.paragraphs if p.text.strip()]
        return "\n".join(paragraphs)

    @classmethod
    def extract(cls, file_bytes: bytes, filename: str) -> str:
        """
        Extract text from a file based on its extension.

        Args:
            file_bytes: Raw bytes of the file
            filename: Original filename (used to determine type)

        Returns:
            Extracted text

        Raises:
            ValueError: If file type is not supported
        """
        extension = filename.rsplit(".", 1)[-1].lower()

        if extension == "pdf":
            return cls.extract_from_pdf(file_bytes)
        elif extension == "docx":
            return cls.extract_from_docx(file_bytes)
        else:
            raise ValueError(f"Unsupported file type: {extension}")
