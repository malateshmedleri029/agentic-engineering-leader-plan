import math

Q = [1.0, 0.0]
K = [[1.0, 0.0], [0.0, 1.0]]
V = [[10.0, 0.0], [0.0, 10.0]]

scores = [sum(q * k for q, k in zip(Q, key)) / math.sqrt(len(Q)) for key in K]
total = sum(math.exp(s) for s in scores)
weights = [math.exp(s) / total for s in scores]
output = [sum(w * v[i] for w, v in zip(weights, V)) for i in range(2)]
print("scores ", [round(s, 3) for s in scores])
print("weights", [round(w, 3) for w in weights])
print("output ", [round(o, 3) for o in output])
