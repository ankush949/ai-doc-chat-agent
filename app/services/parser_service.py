from pathlib import Path

from app.parsers.csv_parser import parse_csv
from app.parsers.docx_parser import parse_docx
from app.parsers.pdf_parser import parse_pdf
from app.parsers.txt_parser import parse_txt


class ParserService:
    _parsers = {
        ".pdf": parse_pdf,
        ".docx": parse_docx,
        ".txt": parse_txt,
        ".md": parse_txt,
        ".csv": parse_csv,
    }

    def parse(self, file_path: Path) -> tuple[str, dict]:
        suffix = file_path.suffix.lower()
        parser = self._parsers.get(suffix)
        if parser is None:
            raise ValueError(f"Unsupported file type: {suffix or 'unknown'}")

        text, metadata = parser(file_path)
        cleaned = text.strip()
        if not cleaned:
            raise ValueError("The uploaded document does not contain readable text.")
        return cleaned, metadata

    @property
    def supported_extensions(self) -> set[str]:
        return set(self._parsers)
