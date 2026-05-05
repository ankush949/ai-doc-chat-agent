from pathlib import Path

from docx import Document


def parse_docx(file_path: Path) -> tuple[str, dict]:
    document = Document(file_path)
    paragraphs = [paragraph.text.strip() for paragraph in document.paragraphs if paragraph.text.strip()]
    return "\n".join(paragraphs), {"paragraphs": len(paragraphs)}
