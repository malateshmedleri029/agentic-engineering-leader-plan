"""Run before each push. Adds a fingerprint to every script and style address, so that browsers never use an old copy."""
import hashlib
import re
from pathlib import Path

page = Path("index.html")


def stamped(match: re.Match[str]) -> str:
    name = match[2]
    return f'{match[1]}="{name}?v={hashlib.sha256(Path(name).read_bytes()).hexdigest()[:8]}"'


page.write_text(re.sub(r'(src|href)="([\w.-]+\.(?:js|css))(?:\?v=\w+)?"', stamped, page.read_text()))
