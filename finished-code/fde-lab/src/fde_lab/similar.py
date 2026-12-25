"""Reuse the answer to a similar question, but only when it is safe."""
import math
import re
from collections import Counter
from dataclasses import dataclass, field

NOT = {"not", "no", "never", "without", "except", "excluded", "isn't", "doesn't", "don't"}
SMALL = {"a", "an", "the", "is", "are", "do", "does", "for", "of", "in", "to", "we", "i", "what", "please", "our"}


def words(text: str) -> list[str]:
    return re.findall(r"[a-z0-9][a-z0-9'-]*", text.lower())


def alike(a: str, b: str) -> float:
    """0 is different and 1 is the same. A real system compares embeddings, and it makes the same mistakes."""
    x, y = (Counter(w for w in words(t) if w not in SMALL) for t in (a, b))
    size = math.sqrt(sum(v * v for v in x.values()) * sum(v * v for v in y.values()))
    return sum(x[w] * y[w] for w in x) / size if size else 0.0


def personal(question: str) -> bool:
    """A number usually means one policy, one claim or one amount. Those answers are never reused."""
    return bool(re.search(r"\d", question)) or bool({"my", "me", "mine", "customer", "claim"} & set(words(question)))


@dataclass
class Answers:
    """Answers to general questions. Clear it when the guidelines change."""
    limit: float = 0.85
    saved: dict[str, dict[str, str]] = field(default_factory=dict)

    def find(self, tenant: str, question: str) -> str | None:
        if personal(question):
            return None
        for old, answer in self.saved.get(tenant, {}).items():
            same_side = (NOT & set(words(old))) == (NOT & set(words(question)))
            if same_side and alike(old, question) >= self.limit:
                return answer
        return None

    def save(self, tenant: str, question: str, answer: str) -> None:
        if not personal(question):
            self.saved.setdefault(tenant, {})[question] = answer


def main() -> None:
    pairs = [("Do we insure bakeries with wooden floors?", "Do we insure bakeries with wooden floors, please?"),
             ("Does policy P-100 cover flood damage?", "Does policy P-200 cover flood damage?"),
             ("Is water damage from old pipes covered?", "Is water damage from old pipes not covered?")]
    print(f"{'alike':>6}  {'only alike':14}{'with our rules':16}second question")
    for first, second in pairs:
        ours = Answers()
        ours.save("north", first, "yes")
        score = alike(first, second)
        print(f"{score:>6.2f}  {'reuse' if score >= 0.7 else 'ask again':14}{'reuse' if ours.find('north', second) else 'ask again':16}{second}")


if __name__ == "__main__":
    main()
