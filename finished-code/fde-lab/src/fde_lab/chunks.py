from dataclasses import dataclass
from pathlib import Path

import pdfplumber

HEADINGS = {"Appetite", "Referral", "Exclusions", "Limits table", "Summary", "Cover", "Flood", "Notice"}


@dataclass
class Chunk:
    source: str
    page: int
    heading: str
    text: str


def read_chunks(folder: str) -> list[Chunk]:
    found: list[Chunk] = []
    for path in sorted(Path(folder).glob("*.pdf")):
        with pdfplumber.open(path) as pdf:
            title = (pdf.pages[0].extract_text() or "").splitlines()[0]
            for number, page in enumerate(pdf.pages, 1):
                tables = page.find_tables()
                body = page
                for table in tables:
                    body = body.outside_bbox(table.bbox)
                heading, lines = "Title", list[str]()
                for line in [*(body.extract_text() or "").splitlines(), ""]:
                    if line in HEADINGS or not line:
                        if lines and heading != "Title":
                            found.append(Chunk(path.name, number, heading, f"{title}. {heading}. {' '.join(lines)}"))
                        heading, lines = line, []
                    else:
                        lines.append(line)
                for table in tables:
                    header, *rows = table.extract()
                    for row in rows:
                        cells = "; ".join(f"{name}: {value}" for name, value in zip(header, row))
                        found.append(Chunk(path.name, number, "Limits table", f"{title}. Limits table. {cells}"))
    return found


if __name__ == "__main__":
    chunks = read_chunks("data/pdfs")
    print(f"{len(chunks)} chunks")
    for chunk in chunks[:6]:
        print(f"[{chunk.source} p{chunk.page} {chunk.heading}] {chunk.text}")
