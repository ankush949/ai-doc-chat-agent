from pathlib import Path

import fitz


def parse_pdf(file_path: Path) -> tuple[str, dict]:
    doc = fitz.open(file_path)
    pages: list[str] = []
    page_map: list[dict] = []

    for page_index, page in enumerate(doc, start=1):
        text = page.get_text("text").strip()
        if text:
            pages.append(text)
            page_map.append({"page": page_index, "text": text})

    return "\n\n".join(pages), {"pages": len(doc), "page_map": page_map}
