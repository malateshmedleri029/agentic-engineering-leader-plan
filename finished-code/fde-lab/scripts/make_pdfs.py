from pathlib import Path

from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer, Table

out = Path("data/pdfs")
out.mkdir(parents=True, exist_ok=True)
style = getSampleStyleSheet()


def write(name: str, title: str, parts: list[tuple[str, str]], table: list[list[str]]) -> None:
    story = [Paragraph(title, style["Title"])]
    for heading, body in parts:
        story += [Paragraph(heading, style["Heading2"]), Paragraph(body, style["BodyText"]), Spacer(1, 8)]
    story += [Paragraph("Limits table", style["Heading2"]), Table(table, colWidths=130, style=[("GRID", (0, 0), (-1, -1), 1, "black")])]
    SimpleDocTemplate(str(out / name), pagesize=letter).build(story)


lines = ["Property", "Flood", "Marine", "Cyber", "Crime"]
for i, line in enumerate(lines):
    write(f"guideline-{line.lower()}.pdf", f"{line} underwriting guideline", [
        ("Appetite", f"We accept {line.lower()} risks with fewer than {i + 2} losses in five years."),
        ("Referral", f"Refer any {line.lower()} risk above {i + 2} million dollars to a senior underwriter."),
        ("Exclusions", f"Do not quote {line.lower()} risks in the open sea or in war zones."),
    ], [["Class", "Maximum limit", "Deductible"], ["Small", f"${(i + 1) * 500_000:,}", "$1,000"],
        ["Large", f"${(i + 2)},000,000", f"${(i + 1) * 5},000"]])
    write(f"losses-{i + 1}.pdf", f"Loss history: Company {i + 1}", [
        ("Summary", f"Company {i + 1} had {i} losses in five years."),
    ], [["Year", "Cause", "Paid"], ["2023", "Water", f"${(i + 1) * 1200:,}"], ["2025", "Theft", f"${(i + 1) * 900:,}"]])
    write(f"policy-{i + 1}.pdf", f"Policy P-{i + 1}00", [
        ("Cover", f"This policy covers fire and theft for Company {i + 1}."),
        ("Flood", "Flood is not covered." if i % 2 else "Flood is covered up to the limit in the table."),
        ("Notice", f"Report a loss within {(i + 1) * 10} days."),
    ], [["Item", "Limit", "Deductible"], ["Building", f"${(i + 1)},000,000", "$5,000"],
        ["Flood", "$0" if i % 2 else f"${(i + 1) * 100},000", "$10,000"]])
print(f"wrote {len(list(out.glob('*.pdf')))} files")
