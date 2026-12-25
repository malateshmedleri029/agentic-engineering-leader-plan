from collections import Counter

from fde_lab.intake import handle

EMAIL = """Hi, please quote Oak Mill Storage at 14 River Road, Dayton. It is a 30,000 square foot
steel warehouse worth 1.8 million dollars. No sprinklers. One loss in the last five years."""

routes = Counter(handle(EMAIL).route for _ in range(10))
print(dict(routes))
