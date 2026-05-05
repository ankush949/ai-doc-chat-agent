from pathlib import Path


def parse_txt(file_path: Path) -> tuple[str, dict]:
    text = file_path.read_text(encoding="utf-8", errors="ignore")
    return text, {"characters": len(text)}
