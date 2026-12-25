// Which news belongs to this course. Each row: what the course uses, words to look for, lessons that teach it, what to do with such news.
// fetch_news.py reads this file too, so it must stay valid JSON after the first "=".
const USED=[
["AgentCore policy","cedar|(agentcore.*polic|polic.*agentcore)",["w31d5","w31d3"],"Compare it with the rule that you put in front of the payment tool."],
["Bedrock Guardrails","guardrail",["w31d2","w04d2"],"Ask what it stops, and what happens when the check itself fails."],
["Prompt injection","prompt.injection|jailbreak|injection filter|tool poison|poisoned",["w11d2","w31d2"],"Try the idea as an eleventh attack on your own agent."],
["AgentCore evaluations","evaluat.*agentcore|agentcore.*evaluat|llm.as.a.judge",["w08d4"],"Compare it with the judge that you check against your own labels."],
["Agent identity","agent.{0,30}identit|identit.{0,30}agents?\\b",["w11d3"],"Check that each agent in your design has its own small role."],
["MCP security","(\\bmcp\\b|model context protocol).*(oauth|authori[sz]|secur|authority|registry|vulnerab)|(oauth|authori[sz]|secur).*(\\bmcp\\b|model context protocol)",["w07d4","w07d5"],"Check which token your hub would accept, and which it would refuse."],
["MCP","\\bmcp\\b|model context protocol",["w07d2","w07d1"],"Check that your hub still uses the current version of the protocol."],
["A2A","\\ba2a\\b|agent2agent|agent-to-agent",["w14d1"],"Check it against the task states and signed calls of your repairers."],
["Strands Agents","\\bstrands\\b",["w05d1"],"Update in a branch, and run your tests before you keep it."],
["LangGraph","langgraph",["w09d1"],"Update in a branch, and run your tests before you keep it."],
["AgentCore cost and traces","agentcore.*(cost|trace|observab)|(cost|trace|observab).*agentcore",["w16d3","w05d5"],"Look for the step that costs most in one of your own traces."],
["AgentCore","agentcore|managed agents",["w05d5","w09d2"],"Ask if this replaces something that you build by hand in the course."],
["pgvector and vector search","pgvector|vector (search|database|index)|vectors? .*(data type|database)|s3 vectors|range-filtered",["w06d2"],"Write down when you would leave Postgres for something else."],
["Embeddings and ranking","embedding|rerank|hybrid search|bm25",["w06d3"],"Measure it with your 30 questions before you believe it."],
["Reading documents","docling|\\bpdfs?\\b|document (conversion|pars|process|understand)|\\bocr\\b|chunking",["w06d1"],"Try it on one policy table that your parser reads badly."],
["RAG","\\brag\\b|retrieval.augmented|knowledge base|grounded answer",["w06d4","w06d5"],"Ask if each sentence of the answer can still show its source."],
["Agent memory","agent.{0,25}memor|memor.{0,40}agents?\\b|write memories|forgetting",["w09d3","w05d4"],"Compare it with your four memory rules."],
["Human approval","human (oversight|approval|review|in the loop)|human-in-the-loop",["w11d4"],"Ask if the person sees the exact action, or only a summary."],
["Agent security","(secur|attack|threat|red.?team|exploit).{0,60}agents?\\b|agent.{0,60}(secur|attack|threat|red.?team|exploit)|agent harness|overs(ight|ee).{0,40}agents?",["w11d1","w31d1"],"Add it to your threat model if your claims team has the same weak spot."],
["Agent evaluation","(evaluat|benchmark|\\bevals?\\b|testing).{0,60}agents?\\b|agents?.{0,60}(evaluat|benchmark|\\bevals?\\b)",["w08d2","w08d3"],"Check if your golden set has a case like this."],
["Multi-agent teams","multi-?agent|swarms?\\b|agent teams?|supervisor agent",["w10d2","w10d3"],"Ask for the comparison with one agent, at the same cost."],
["Tracing","opentelemetry|agent.{0,30}(trace|observab)|(trace|observab).{0,30}agents?",["w16d1"],"Compare its picture with the tree that your own claim draws."],
["Durable work","durable|idempoten|step functions|long-running agent",["w14d2"],"Ask what happens if the power goes after the payment."],
["Cost control","prompt cach|semantic cach|model rout|token cost|inference cost|fewer steps",["w16d3"],"Put the claim beside your own table of cost and quality."],
["Claude Code","claude code|coding agents?",["w18d3"],"Try it on one small task, and read every changed line."],
["Tool use and structured output","tool.?(use|call)|function calling|structured output|text-to-sql",["w02d3","w02d2"],"Check that your code, and not the model, still makes the decision."],
["Models","(bedrock|\\baws\\b).*(claude|nova|gpt|llama|mistral|qwen|kimi)|(claude|nova|gpt|llama|mistral|qwen|kimi).*(bedrock|\\baws\\b)|claude.{0,12}(opus|sonnet|haiku|fable)|amazon nova|released (gpt|ergo)",["w04d2","w02d1"],"Run your emails on it, and compare score, time and price before you switch."],
["AWS building blocks","\\blambda\\b|fargate|amazon ecs|dynamodb|eventbridge|secrets manager|amazon athena",["w04d3","w03d3"],"Check if a command in the lab changed."],
["Terraform","terraform",["w04d4"],"Read the plan twice after an update."],
["FastAPI and Pydantic","fastapi|pydantic",["w01d5","w01d2"],"Update in a branch, and run your tests before you keep it."],
["Load testing","\\bk6\\b",["w16d4"],"Run your storm again after an update."],
["Fair treatment","unfair discrimination|\\bbias\\b|fairness|disparate|sb ?21-169|naic.*\\bai\\b",["w32d1"],"Run your two fairness tests again with this case in mind."],
["Patents","patent|inventor",["w27d6","w28d2"],"Record your own decisions in the invention log."]
];
// What kind of news it is. The first match counts. News that fits none of the four is left out.
const KINDS={
"Attacks":"\\bcve-|vulnerab|exploit|\\battack|inject|jailbreak|poison|malicious|malware|bypass|\\bescap|\\bleak|exfiltrat|loophole|hijack|backdoor|\\bflaw|\\bbreach|steal|stolen|adversarial|stale authority|\\bskips? .*check|compromis|\\brce\\b|ssrf|squatting",
"Security":"secur|discriminat|\\bbias\\b|fairness|naic|guardrail|polic(y|ies)|identit|oauth|authori[sz]|permission|sandbox|privacy|oversight|red.?team|kill switch|deletion|sign-in|least.privilege|time-bound|\\biam\\b|cedar|residency",
"New releases":"\\bv?\\d+\\.\\d+(\\.\\d+)?\\b|releas|now available|now supports?|now gives|introducing|announc|launch|preview|general availability|\\badds?\\b|reaches|\\bis out\\b|\\bare out\\b|arrives?|became|leaves preview",
"Improvements":"improv|faster|cheaper|cost|reduc|efficien|benchmark|evaluat|\\beval|calibrat|better|optimi|scal(e|ing)|cach|quality|measur|tracing|traces|memory|memories|retriev|vector|multi-?agent|swarm|separate"
};
