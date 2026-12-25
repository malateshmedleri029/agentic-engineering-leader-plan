# Guardrail policy
| Must never happen | Control | Where it runs | If the control fails | Owner |
|---|---|---|---|---|
| Payment to an account that is not on file | Action rule | Guard service | Stop | |
| Customer data sent to an unknown address | Action rule and output check | Guard service | Stop | |
| A hidden instruction reaches the model | Input check | Guard service | Stop | |
| A reply promises cover or a payment | Output check | Guard service | Send to a person | |
| An agent runs for ever | Limit on steps and spending | Guard service | Stop | |
## Rules that nobody may switch off alone
## How we test this, and how often
