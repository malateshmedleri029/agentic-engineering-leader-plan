from fde_lab.llm import LITE, PRO, ask, user

# Dollars per million tokens (input, output). Fill these in from the Bedrock pricing page.
PRICE = {LITE: (0.0, 0.0), PRO: (0.0, 0.0)}
QUESTION = "In two sentences, explain an insurance deductible to a teenager."

print(f"{'model':32}{'in':>6}{'out':>6}{'ms':>7}{'cost $':>12}")
for model, (price_in, price_out) in PRICE.items():
    reply = ask([user(QUESTION)], model=model)
    cost = (reply.tokens_in * price_in + reply.tokens_out * price_out) / 1_000_000
    print(f"{model:32}{reply.tokens_in:>6}{reply.tokens_out:>6}{reply.ms:>7}{cost:>12.6f}")
    print("  " + reply.text.replace("\n", " "))
