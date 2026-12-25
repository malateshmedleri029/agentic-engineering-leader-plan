import json
from pathlib import Path

from pydantic import ValidationError

from fde_lab.models import Claim


def load_claims(path: str) -> tuple[list[Claim], list[str]]:
    good: list[Claim] = []
    errors: list[str] = []
    for row in json.loads(Path(path).read_text()):
        try:
            good.append(Claim.model_validate(row))
        except ValidationError as exc:
            for item in exc.errors():
                field = ".".join(str(part) for part in item["loc"])
                errors.append(f"{row.get('claim_id', '?')} {field}: {item['msg']}")
    return good, errors


if __name__ == "__main__":
    claims, problems = load_claims("data/claims.json")
    print(f"{len(claims)} good, {len(problems)} problems")
    print("\n".join(problems))
