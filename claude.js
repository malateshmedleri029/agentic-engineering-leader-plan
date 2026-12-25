// Working with Claude Code. One row per week: [modes Monday to Saturday, by hand you finish, with Claude Code you can also finish, keep for yourself].
// Modes: H = by hand first, P = pair with Claude Code, D = delegate and review. Sundays are always by hand.
const TOOLING=[
["HHHHHP","Three cleaning functions, a claim model, a loader, tests and a small API that you typed yourself.","A second set of edge-case tests, a review of your API, and a README checked by a fresh reader.","Typing the code. Your hands need this week more than any other."],
["PHHHPP","One working agent loop, with tools, retries and a step limit.","Extra test questions, a comparison across more models, and a table of failures.","The loop itself. Every later framework makes sense only if you have written one."],
["HHPPPD","One private service on AWS, with a role that you can explain line by line.","Scripts for set-up and clean-up, dashboards, and a second policy review for excess access.","Clicking through billing, MFA and IAM once. Approving anything that costs money."],
["HPPPPD","One event-driven intake, rebuilt from code, with a pipeline.","Terraform modules, pipeline fixes, and tests for repeated and broken files.","Reading each Terraform plan before you apply it."],
["HHPPPD","One Strands agent on AgentCore Runtime, with a fixed route.","Ten synthetic submissions, a test harness and a first decision record to correct.","Choosing which steps may use a model, and where an underwriter decides."],
["PHPHPD","Search with filters and citations over 15 documents.","Three parsing methods compared, 30 more test questions and a scorecard page.","Judging whether a citation really supports a sentence."],
["HPPHPD","One secure MCP server with four tools.","Clients in two languages, permission tests and full docs.","The permission model. Say who may see what, and why."],
["HHPHPP","A failure list, 60 cases and calibrated graders.","Variations of each case, grader code and a nightly job.","Reading traces and labelling. This is where judgement grows."],
["HPPPDD","Two versions of one agent, compared fairly.","The second framework's version, load scripts and a draft of the build-or-buy brief.","The recommendation, and the numbers you'd defend."],
["HHPPHP","One supervisor team, with typed hand-offs.","The peer version, 30 labelled traces and a chart of failures.","Deciding if you need more than one agent at all."],
["HPHHPP","Ten attacks tried and three fixed.","Fifty more attack variations against your own system, and regression tests for each.","Accepting the leftover risk. A tool can't own that."],
["HPPDPH","Four agents that take one flood claim to a decision memo.","The vendor and reinsurance agents, 1,000 test claims and a demo script.","The rule for who is helped first, and the talk itself."],
["HHPPPD","A pricing game and an auction, worked out on paper and in code.","A simulator with sliders, and runs across hundreds of rule settings.","Explaining why the rule is fair."],
["HPPPPD","A task sent safely between two accounts, with undo steps.","Failure injection at each step, and status pages for both sides.","The agreement between the two companies."],
["PHPPPD","One gateway with rules that hold against clever prompts.","A register of every agent, policy tests and clean-up automation.","Writing the limits, and naming an owner for each agent."],
["PHPPPD","Service levels, one alert and one tested fallback.","Tracing in every service, load tests and cost charts.","How much failure is acceptable, and what you'd stop first."],
["PPHPPD","Fifteen hidden rules recovered, with evidence.","A review screen, 1,000-case comparisons and accessibility fixes.","Confirming a rule with an expert who knows the business."],
["HHPHHP","One open-source fix that you understand fully.","A map of an unfamiliar repo to check against yours, and a stronger test.","The practice interviews. Do one with help and one without."],
["HHHPPP","Attention and a small GPT, from an empty file.","Shape checks, training plots and a comparison with PyTorch.","The maths. If you can't derive it, delegation only hides the gap."],
["HPPPHD","One honest fine-tuning result.","Data cleaning, overlap checks, training scripts and a model card draft.","Reading the data yourself, and deciding if tuning was worth it."],
["HHPPHP","A question, a baseline and a plan fixed in advance.","A wider literature grid, 50 task drafts and analysis code tested on fake data.","The question. Check every paper it cites, because it can get sources wrong."],
["DHPHPD","A four-page study with your name on it.","All runs managed, figures built, and a clean repo that others can run.","The argument, the limits and each claim in the text."],
["HHPHHH","One discovery call and five cases, solved aloud.","A tough practice customer, value model checks and five more cases.","Listening to people. This week is mostly human on purpose."],
["HPDPHD","A household helped from address to three offers.","Two more carriers, the claims agent and 80 test scenarios.","The fairness rules, and how you explain them."],
["PHDPHP","A system that someone else can run and repair.","Attack and load runs, a runbook draft and a control map.","The hand-over. Trust passes between people."],
["PHHHHP","A portfolio, three stories and five applications.","A portfolio site, mock interview questions and tailored first drafts.","Your stories. They must be true, and sound like you."],
["HHHHPP","Three ideas scored and written up.","Clearer diagrams, and a check for vague words.","The invention. Only a person can be an inventor, so record what you conceived."],
["HPPHHP","Ten close references and an honest chart.","More search terms, summaries to verify, and a first element chart.","Reading each reference yourself. Ask your attorney before you put a secret idea into any online tool."],
["HHPPHP","One broad claim and six fallback claims.","Ablation runs, consistency checks and design-around suggestions.","What the claim covers. Your attorney has the final word."],
["HPPHHP","A complete description with five figures.","Figure clean-up, cross-reference checks and a cost table.","The decision to file, keep secret, publish or let go."]];
const MODES={H:["By hand","Write it yourself. Claude Code may question you, but not type for you.","hand"],P:["Pair","Agree a plan, then build in small steps. You read every change.","pair"],D:["Delegate","Give the goal and the test. Claude Code builds, and you review.","dele"]};
const modeOf=(w,d)=>d==6?"H":TOOLING[w][0][d];
const promptFor=(m,t,focus,build,proof)=>m=="H"?`I'm learning "${t}" and I want to do this myself.
Don't write or edit any code.
Ask me one question at a time about: ${focus}
When I show you my work, name the most serious problem first and give me a hint, not the fix.`:m=="P"?`I'm working on "${t}" in this project.
Goal: ${build}
Done when: ${proof}
First show me a plan of no more than five steps, and wait for my OK.
Then do one step at a time, run the tests after each, and explain anything I may not know.`:`Goal: ${build}
Done when: ${proof}
Rules: use synthetic data only, keep secrets out of the code, and ask me before anything that costs money or deletes data.
Write tests and run them.
Finish with three lists: what you changed, what you checked, and what you're unsure about.`;
