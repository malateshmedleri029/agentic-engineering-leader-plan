from pathlib import Path

from fde_lab.audit import Audit
from fde_lab.privacy import redact


def test_redact() -> None:
    text = redact("Ana Ruiz, 14 River Road, ana@x.com, 555-201-3344. Ana Ruiz called.", ["Ana Ruiz"])
    assert not any(part in text for part in ("Ana", "River", "ana@", "3344"))
    first = text.split(",")[0]
    assert text.count(first) == 2


def test_a_changed_record_breaks_the_chain(tmp_path: Path) -> None:
    audit = Audit(str(tmp_path / "a.jsonl"))
    for amount in (1200, 300):
        audit.add("C-1", "adjuster-7", f"pay {amount} dollars", ["repair report"], "claims-rules-v3", "approved", ["Ana Ruiz"])
    assert audit.intact() and "claims-rules-v3" in audit.explain("C-1")
    audit.path.write_text(audit.path.read_text().replace("pay 1200", "pay 9200"))
    assert not audit.intact()
