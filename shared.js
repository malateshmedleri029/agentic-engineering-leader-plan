// Who is responsible for what in the finished system: the person, the AI agent, code and rules, or AWS.
// lead = who leads that step: P person, A agent, C code, W AWS.
const STEPS=[
{t:"Set the purpose and the limits",lead:"P",at:"w10d1",P:"Names one owner. Decides what the system is for, and what it must never do.",A:"Nothing. An agent never sets its own goal or limits.",C:"Holds the limits as rules that can be tested.",W:""},
{t:"Receive the request",lead:"C",at:"w04d3",P:"Can always send a case by phone or on paper.",A:"",C:"Saves every message once, even if it arrives twice.",W:"Keeps storage and events running."},
{t:"Read and understand",lead:"A",at:"w05d3",P:"Corrects what was read wrongly.",A:"Turns emails and PDFs into facts, and says when it isn't sure.",C:"Checks each value, and refuses what can't be true.",W:"Runs the model, and keeps the data in the chosen region."},
{t:"Look up facts",lead:"C",at:"w07d4",P:"Decides who may see which data.",A:"Asks for the facts that it needs.",C:"Checks identity and rights on every request, and gives only what is allowed.",W:"Stores keys, and checks signatures."},
{t:"Suggest an answer",lead:"A",at:"w06d4",P:"Reads the sources, and asks why.",A:"Drafts a note or a route, with a source for each statement.",C:"Applies the fixed rules, such as limits and appetite.",W:"Runs the agent apart from other sessions."},
{t:"Check the suggestion",lead:"C",at:"w31d3",P:"Owns the rules, and approves each change to them.",A:"A second agent compares the draft with the documents. It can object, and it can't approve.",C:"Blocks anything outside the rules. A missing fact means no.",W:"Can enforce the policy outside the agent."},
{t:"Decide",lead:"P",at:"w11d4",P:"Decides on cover, a decline, a price and every unclear case. Gives a reason.",A:"Prepares both sides. It never denies, and it never promises.",C:"Won't continue without the right person's yes for this exact action.",W:""},
{t:"Act",lead:"C",at:"w14d3",P:"Can stop it before it happens.",A:"Asks for the action. It holds no keys and no money.",C:"Pays or sends once, and can undo each step.",W:"Lets each role do only its own small task."},
{t:"Explain and record",lead:"C",at:"w11d5",P:"Talks to the customer, and answers an appeal.",A:"Drafts the letter in plain words.",C:"Writes who decided, what, when and why, in a log that shows any change.",W:"Keeps the logs safe for as long as you set."},
{t:"Watch the quality",lead:"P",at:"w08d1",P:"Reads real cases every week, and looks for unfair patterns.",A:"A judge model marks many cases, after people have checked the judge.",C:"Measures quality, cost and delay, and raises an alarm.",W:"Collects traces and numbers."},
{t:"Change and release",lead:"P",at:"w08d6",P:"Approves the release, and accepts the risk that remains.",A:"May write code and tests. It can't release its own work.",C:"Blocks a version that scores worse than the last one.",W:"Runs old and new versions side by side."},
{t:"Stop and recover",lead:"P",at:"w15d6",P:"Presses stop, tells those affected, and leads the review.",A:"Nothing. It can't refuse to stop, or start itself again.",C:"Stops every agent within seconds, and moves work to people.",W:"Repairs its own services. It doesn't repair your design."}
];
const LANES={P:["Person","Y"],A:["AI agent","C"],C:["Code and rules","file"],W:["AWS","cloud"]};
// How much may an agent do alone? Two questions decide: how bad is a mistake, and can we undo it?
const LEVELS=[
["Do it alone","A mistake is small, and easy to undo.","Sort an email. Search a guideline. Draft a note.","A person reads a sample each week."],
["Do it, then tell","A mistake is annoying, but we can repair it.","Ask a broker for a missing fact. Book a visit that can be moved.","A person sees the list each day, and can undo it."],
["Ask first","A mistake costs money, or reaches a customer.","Pay a claim. Send a quote. Award a repair job.","A named person says yes to the exact action."],
["Never","A mistake could harm someone, or break the law.","Deny a claim. Decline a risk for good. Change its own rules or rights.","Code makes it impossible, and a person decides."]
];
const FAULTS=[
["The agent reads a fact wrongly","The product owner","Repair the case, add it to the tests, and check similar cases."],
["A rule was wrong","The person who approved the rule","Correct the rule, and look at every past case that it touched."],
["Someone tricks the agent with hidden text","The security owner","Stop the action path, close the hole, and add the attack to the tests."],
["A person approves without reading","The team leader","Fewer and clearer approvals. Too many requests are a design fault."],
["AWS has an outage","AWS repairs it. You own the plan for your customers","Move to the simple answer or to people, and say so openly."],
["A partner's agent fails","You answer to your customer. The partner answers to you","Undo the step, use another partner, and check the contract."]
];
// For each project: what the system does, what people decide, what no agent may do.
const SPLIT=[
["Saves each message, pulls out the facts, asks for what is missing.","Which facts are needed, and what happens to unclear cases.","Decide on cover or payment."],
["Reads the submission, applies the appetite rules, quotes the guideline.","Accept, decline or price the risk.","Send a quote or a decline without an underwriter's yes."],
["Answers four kinds of questions, and checks rights on each one.","Who may see which data, and when a tool may change.","Show one team another team's data."],
["Sorts by need, prepares each file, drafts the messages.","Cover, payment, and every unclear or negative case.","Deny a claim."],
["Collects bids, picks by the published rule, undoes failed work.","The rule itself, awards above the limit, and which firms may join.","Force a customer to use one repairer."],
["Shows every agent with its cost and quality, and warns.","What to stop, what to fund, and who owns each agent.","Start an agent that has no owner."],
["Drafts each hidden rule, with proof from the old system.","If the rule is right, and when the old system goes.","Mark its own rule as approved."],
["Runs the tests many times, and counts.","The question, the plan before the results, and what to claim.","Change the plan after it has seen the results."],
["Matches offers with needs, and watches the sensors.","The town's priorities, the cover that each family buys, and the auditor.","Sell cover that a family doesn't need."],
["Searches earlier work, and drafts text and drawings.","The invention itself. A lawyer decides on the claims.","Be named as the inventor."],
["Checks every input, action and output, and keeps the keys.","The rules, who may change them, and when to press stop.","Reach a tool or the internet without the guard."]
];
const SHEET=`# Who is responsible: SYSTEM NAME
Owner (one person):
Purpose, in one sentence:
It must never:

| Step | Person | AI agent | Code and rules | Final say |
|---|---|---|---|---|
| Read the request | | | | |
| Suggest an answer | | | | |
| Decide | | | | |
| Act | | | | |
| Record and explain | | | | |

| Action | Alone, tell after, ask first or never | Who says yes | How to undo it |
|---|---|---|---|
| | | | |

Stop switch, who may press it, last tested on:
Next review on:`;
IC.cloud='<path d="M17.5 19H9a7 7 0 1 1 6.71-9h1.79a4.5 4.5 0 1 1 0 9Z"/>';
