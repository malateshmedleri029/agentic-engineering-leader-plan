import sys

import pdfplumber
from pypdf import PdfReader

path = sys.argv[1]
print("=== plain text")
print(PdfReader(path).pages[0].extract_text())
print("=== tables, with row and column names")
with pdfplumber.open(path) as pdf:
    for table in pdf.pages[0].extract_tables():
        header, *rows = table
        for row in rows:
            print("; ".join(f"{name}: {value}" for name, value in zip(header, row)))
