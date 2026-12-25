from fde_lab.chunks import read_chunks
from fde_lab.llm import ask, user

filler = [c.text for c in read_chunks("data/pdfs")] * 6
fact = "The access code for the Dayton site is 7351."
for name, place in [("start", 0), ("middle", len(filler) // 2), ("end", len(filler))]:
    passages = [*filler[:place], fact, *filler[place:]]
    found = sum(
        "7351" in ask([user("\n".join(passages) + f"\n\nTry {n}. What is the access code for the Dayton site?")]).text
        for n in range(5)
    )
    print(f"{name:8}{found}/5 found")
