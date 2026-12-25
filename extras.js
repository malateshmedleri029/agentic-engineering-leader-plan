// Set-up steps, common fixes, weekly pictures and key words. START: [title, why, mac [text, code], windows [text, code], you should see, if it fails].
const START=[
["Open a terminal","A terminal is a window where you type commands instead of clicking. Every lab uses one.",["Press Command and Space together. Type Terminal, then press Enter.",""],["Open the Start menu and type PowerShell. Right-click it and choose Run as administrator. Paste the command below and press Enter. Restart your computer when it finishes. Then open Ubuntu from the Start menu. It asks you to choose a username and a password. Nothing shows while you type the password, which is normal.","wsl --install"],"A window with a blinking cursor after your name.",["Open Finder, then Applications, then Utilities, and double-click Terminal.","If nothing opens after the restart, search for Ubuntu in the Start menu. Use the Ubuntu window for every lab, not PowerShell."]],
["Install VS Code","This is the editor where you create and change files.",["Download it from code.visualstudio.com, and drag it to Applications. Open it. Press Command, Shift and P together, type shell command, and choose Install 'code' command in PATH.",""],["Download it from code.visualstudio.com and install it on Windows. Open it, click the Extensions icon on the left, search for WSL, and install the one by Microsoft.",""],"VS Code opens to a Welcome page.","If the code command isn't found later, close the terminal and open a new one."],
["Install Git, and tell it who you are","Git saves versions of your work, so that you can always go back. Put your own name and email in the last two lines.",["If a window asks to install developer tools, say yes and wait until it finishes. Then run the lines again.",`git --version
git config --global user.name "Your Name"
git config --global user.email "you@example.com"`],["Run these in the Ubuntu window. The first line asks for the password you chose.",`sudo apt update && sudo apt install -y git curl unzip
git config --global user.name "Your Name"
git config --global user.email "you@example.com"`],"A version number, and no errors from the other lines.","Check that both quote marks are there around your name."],
["Install uv","uv installs Python and every Python package for you.",["Paste it, press Enter, and wait. Then close the terminal and open a new one.","curl -LsSf https://astral.sh/uv/install.sh | sh"],["Run it in Ubuntu. Then close the window and open a new one.","curl -LsSf https://astral.sh/uv/install.sh | sh"],"In the new window, uv --version prints a number.","If it says command not found, you are probably still in the old window."],
["Install Claude Code","This is the assistant for tasks marked Claude or Together. It needs a paid Claude plan, a Console account or an AWS account. The free plan does not include it. You can add it later, because the first lessons are mostly your own typing.",["Run the first line. Open a new terminal, then run the second one.",`curl -fsSL https://claude.ai/install.sh | bash
claude --version`],["Run the first line in Ubuntu. Open a new Ubuntu window, then run the second one.",`curl -fsSL https://claude.ai/install.sh | bash
claude --version`],"A version number.","Run claude doctor. It checks the installation and suggests fixes."],
["Make your learning folder","Everything you build goes here. The last line opens the folder in VS Code.",["",`mkdir -p ~/learn
cd ~/learn
code .`],["Run these in Ubuntu.",`mkdir -p ~/learn
cd ~/learn
code .`],"VS Code opens and shows LEARN at the top left. If it asks whether you trust the authors, choose yes, because the author is you.",["If the code command isn't found, repeat the last part of step 2, then open a new terminal.","The bottom left corner should say WSL: Ubuntu. If it doesn't, close VS Code and run code . from Ubuntu again."]],
["Practice: create a file","You will do this in almost every lab. In VS Code, move your mouse over LEARN and click the New File icon. Type hello.py and press Enter. Copy the code below, paste it into the empty file, and save it.",["Save with Command and S.",`# file: hello.py
name = "engineer"
print(f"Hello, {name}. Your tools work.")`],["Save with Control and S.",`# file: hello.py
name = "engineer"
print(f"Hello, {name}. Your tools work.")`],"The dot beside the file name disappears when it is saved.","A file name such as src/tools/a.py makes the folders too. Type the whole path as the name."],
["Practice: run a command","In VS Code, open the Terminal menu and choose New Terminal. It opens at the bottom, already in the right folder. From now on, run your commands there.",["Copy the command, click in the terminal, press Command and V, then Enter.","uv run hello.py"],["Copy the command, click in the terminal, press Control and V, then Enter.","uv run hello.py"],"Hello, engineer. Your tools work.","If it says no such file, run ls. If hello.py isn't listed, you're in the wrong folder. Run cd ~/learn."],
["Practice: break it, and read the error","Errors are instructions. In hello.py, delete the last bracket, save the file, and run it again. Read the last line first, because it says what is wrong. The line above it says where. Then put the bracket back.",["","uv run hello.py"],["","uv run hello.py"],"First a SyntaxError with a line number. After your fix, the greeting again.",["Undo in the editor with Command and Z.","Undo in the editor with Control and Z."]],
["Create a GitHub account","GitHub keeps a safe copy of your work, and it becomes your portfolio. Sign up at github.com with a personal email. Turn on two-factor sign-in in Settings, under Password and authentication. After Day 1, open the Source Control icon in VS Code and choose Publish Branch. Pick the private option.",["",""],["",""],"Your profile page.","Never publish passwords, keys or anything from your employer."]];
const LATER=[["Ship: claims API v0","Docker Desktop","Runs your app in a sealed box.","https://docs.docker.com/get-started/get-docker/",""],["First calls on two models","AWS command line","Lets the terminal talk to AWS.","https://docs.aws.amazon.com/cli/latest/userguide/getting-started-install.html","curl -fsSL https://awscli.amazonaws.com/v2/install.sh | bash"],["Terraform","Terraform command line","Creates cloud resources from code.","https://developer.hashicorp.com/terraform/install",""],["Set up the AgentCore CLI","Node.js, version 20.12 or newer","Needed for the AgentCore command line.","https://nodejs.org/en/download",""]];
const FIXES=[
["command not found","The tool isn't installed, or this terminal opened before you installed it.","Close the terminal, open a new one and try again. If it still fails, go back to the install step for that tool.",""],
["No such file or directory","You are in a different folder from the file.","See where you are and what is there. Then go to your project folder.",`pwd
ls
cd ~/learn/fde-lab`],
["ModuleNotFoundError: No module named ...","The package isn't in this project, or you ran python without uv.","Start every Python command with uv run. If a package is missing, add it.",`uv sync
uv add NAME`],
["IndentationError or SyntaxError","A space, a bracket or a quote is missing, often from an incomplete paste.","Go to the line number in the message. Compare that line, and the one above it, with the lab. If you can't see it, copy the whole file again.",""],
["A test says FAILED","The code gave a different result from the one expected.","Find the line that starts with E. It shows both values. Fix the code first. Change a test only when the test itself is wrong.","uv run pytest -x -q"],
["ExpiredToken, or Unable to locate credentials","Your AWS sign-in has ended, or never started in this terminal.","Sign in again. Then check who you are.",`aws login
aws sts get-caller-identity`],
["AccessDenied from AWS","You are signed in, but not allowed to do this one thing.","Read the message, because it names the exact action. Check that you are the learner user and in us-east-1. Add only the permission that is missing.","aws sts get-caller-identity"],
["A Bedrock model is refused","The model isn't open to your account in that region, or its ID changed.","In the Bedrock console, open Model catalog in us-east-1. Check the model's access and its current ID.",""],
["ThrottlingException, or Too Many Requests","You sent requests too fast, or your new account has a low limit.","Wait a minute, and run fewer at a time.",""],
["Address already in use, or port is already allocated","An older copy of the program is still running.","Find its terminal, and press Control and C. For Docker, list what is running and stop it.",`docker ps
docker stop NAME`],
["Cannot connect to the Docker daemon","Docker Desktop isn't open.","Open it, and wait until it says that it is running. On Windows, turn on WSL integration for Ubuntu in its settings.",""],
["The terminal shows > and waits","A quote or bracket is still open, so it expects more text.","Press Control and C, then copy the whole command again.",""],
["I made a mess and want to start again","Git can return you to your last commit.","Look at what changed first. The second command throws away unsaved work in tracked files for good.",`git status
git restore .`],
["My AWS cost is higher than I expected","Something is still running.","Run your stock-take script from the lesson Account, budget, alerts. Delete what you don't need, then look at Cost Explorer tomorrow.","bash scripts/whats_running.sh"]];
// One picture per week: [label, kind]. h = person, a = AI, c = code, d = data or service.
const FLOWS=[
[["Messy claim data","d"],["Your cleaning functions","c"],["Checked claim","d"],["Small API","c"],["Tests prove it","c"]],
[["Question","h"],["Model thinks","a"],["Asks for a tool","a"],["Your code runs it","c"],["Answer","a"]],
[["User","h"],["Load balancer","d"],["Private container","c"],["Secrets and database","d"],["Logs and alarms","d"]],
[["Claim email","h"],["Storage","d"],["Queue","d"],["Lambda calls a model","a"],["Claims table","d"]],
[["Broker's email","h"],["AI reads facts","a"],["Rules check them","c"],["Suggested route","c"],["Underwriter decides","h"]],
[["PDFs","d"],["Chunks with headings","c"],["Word and meaning search","d"],["Answer with sources","a"],["Underwriter checks","h"]],
[["Any AI app","a"],["MCP server","c"],["Sign-in and limits","c"],["Policy and claims data","d"]],
[["Real failures","h"],["Test set","d"],["Graders","c"],["Score","d"],["Release or stop","h"]],
[["New version","c"],["Small share of traffic","d"],["Compare scores","c"],["Release or roll back","h"]],
[["Claim","d"],["Supervisor","a"],["Coverage agent","a"],["Damage agent","a"],["Adjuster decides","h"]],
[["Untrusted text","d"],["Input checks","c"],["Agent with few rights","a"],["Human approval","h"],["Audit record","d"]],
[["Storm alert","d"],["Supervisor","a"],["Intake, coverage, damage","a"],["Repair offers","a"],["People approve","h"]],
[["Tasks","d"],["Agents bid","a"],["Fair rule picks","c"],["Score each agent","c"]],
[["Your agent","a"],["A2A message","d"],["Vendor's agent","a"],["Saved progress","d"],["Person approves","h"]],
[["Agent","a"],["Gateway","d"],["Policy check","c"],["Tool","c"],["Trace and score","d"]],
[["Requests","h"],["Agents","a"],["Traces and cost","d"],["Service level","c"],["Release decision","h"]],
[["Old system","d"],["AI drafts the rules","a"],["Source beside each rule","d"],["Expert approves","h"]],
[["Issue","h"],["Agent plans","a"],["Change and tests","a"],["Automatic checks","c"],["You review","h"]],
[["Text","d"],["Tokens","d"],["Attention layers","a"],["Next-word odds","a"],["Loss teaches it","c"]],
[["Good examples","d"],["LoRA adapter","a"],["Tuned model","a"],["Compare with a prompt","c"],["Model card","h"]],
[["Gap","h"],["Hypothesis","h"],["Bench","c"],["Fixed analysis plan","h"]],
[["Runs","a"],["Results","d"],["Failures read by you","h"],["Report","h"]],
[["Vague problem","h"],["Discovery call","h"],["Thin slice","h"],["Value estimate","d"],["Signed scope","h"]],
[["Town at risk","h"],["Risk adviser","a"],["Broker agent","a"],["Insurer agents","a"],["Independent auditor","a"]],
[["Working exchange","a"],["Attack and surge tests","c"],["Runbook","d"],["Another team runs it","h"]],
[["Nine projects","d"],["Three stories","h"],["Mock interviews","h"],["Applications","h"]],
[["Invention log","d"],["Four tests","h"],["Who owns it","h"],["Disclosure form","h"]],
[["Your idea","h"],["Search terms","d"],["Earlier work","d"],["Element chart","h"],["Go or stop","h"]],
[["Improvement","h"],["Broad claim","h"],["Narrow claims","h"],["Evidence","d"]],
[["Description","h"],["Drawings","h"],["Lawyer's review","h"],["File, keep or publish","h"]]];
// Key words, four per week.
const WORDS=[
[["Type hint","A note in code that says what kind of value is expected. Tools use it to find mistakes early."],["Unit test","A small program that checks one piece of your code."],["API","An agreed way for one program to ask another for something."],["Async","Doing other work while you wait for a slow reply."]],
[["Token","A piece of text, often part of a word. Models read, write and charge by tokens."],["Agent loop","The model picks a step, your code runs it, and the result goes back. It repeats until the work is finished."],["Tool call","The model's request for your code to run a function."],["Context window","The most text a model can consider at one time."]],
[["IAM role","A set of permissions that a person or program can borrow for a while."],["Container","Your app packed with everything it needs to run."],["Fargate","An AWS service that runs containers, with no servers for you to manage."],["Least privilege","Giving only the access that a job needs, and no more."]],
[["Event-driven","Work starts when something happens, such as a new file."],["Queue","A waiting line for work. Nothing is lost when a worker is busy."],["Idempotent","Safe to run twice. The second run changes nothing."],["Infrastructure as code","Cloud set-up written in files, so that you can review and repeat it."]],
[["Agent framework","A library that writes the agent loop for you."],["AgentCore","AWS services for running agents: hosting, memory, tools and monitoring."],["Appetite","The kinds of risk that an insurer wants to take."],["Referral","Sending a risk to someone with more authority."]],
[["Embedding","A list of numbers that stands for meaning. Similar texts get similar numbers."],["RAG","Finding relevant text first, then asking the model to answer from it."],["Recall","The share of right items that your search found."],["Reranking","A second, slower pass that puts the best results first."]],
[["MCP","An open standard for connecting AI apps to tools and data."],["MCP server","A program that offers tools to any app that speaks MCP."],["OAuth","A way to give an app limited access without sharing your password."],["Schema","The exact shape that data must have."]],
[["Eval","A repeatable test of an AI system's quality."],["Golden set","Examples with answers that experts agree on."],["Model as judge","One model grades another. Always check it against people first."],["Regression","Something that used to work, and now doesn't."]],
[["Rollback","Returning to the last good version."],["Canary release","Giving a new version to a few users first."],["Lock-in","The cost of moving away from a supplier."],["Session","One user's separate conversation with an agent."]],
[["Supervisor","An agent that gives work to other agents and checks it."],["Topology","How agents are connected: a line, a star or a network."],["Handoff","Passing work and its context to another agent."],["FNOL","First notice of loss: the first report of a claim."]],
[["Prompt injection","Hidden instructions in content that try to control an agent."],["Threat model","A list of what could go wrong, who could cause it, and how you stop it."],["Red team","People who attack a system to make it safer."],["Audit trail","A record of who did what, when and why."]],
[["Catastrophe event","One disaster that causes many claims at once."],["Surge","A sudden jump in work."],["Reinsurance","Insurance for insurers."],["Baseline","The result today, before your change."]],
[["Nash equilibrium","A point where nobody gains by changing only their own choice."],["Auction","Giving out work or goods by bids."],["Credit assignment","Working out which agent helped or hurt the result."],["Shared state","Facts that several agents can read and change."]],
[["A2A","An open protocol for agents from different makers to work together."],["Durable execution","Work that continues from its last saved step after a crash."],["Saga","A set of steps where each one has an undo action."],["Eventual consistency","Copies of data that match after a short delay, not at once."]],
[["Gateway","One door in front of many tools, with sign-in and limits."],["Policy engine","Code that allows or refuses each action by a written rule."],["Trace","A record of every step in one request."],["Sandbox","A closed space where code can run without causing harm."]],
[["Service level objective","A target for quality or speed that you promise to meet."],["Error budget","How much failure is allowed before you stop releasing."],["Percentile","P95 is the time that 95 percent of requests beat."],["Prompt caching","Reusing repeated input to save time and money."]],
[["Legacy system","Old software that the business still depends on."],["System of record","The one place where the official data lives."],["Streaming","Showing an answer as it is written."],["Provenance","Where a fact came from."]],
[["Coding agent","An agent that reads, changes and tests code."],["Pull request","A proposed change that others review before it joins."],["Harness","The code around a model: tools, limits, memory and checks."],["Technical debt","Shortcuts that make later changes slower."]],
[["Backpropagation","How a network learns which weights caused its error."],["Attention","How a model decides which earlier words matter now."],["KV cache","Saved work that makes each new token faster."],["Temperature","How much chance there is in the choice of the next word."]],
[["Fine-tuning","Training a finished model a little more on your examples."],["LoRA","Training a small add-on, and leaving the model itself unchanged."],["Overfitting","Learning the examples by heart, and failing on new ones."],["Verifier","Code that can check whether an answer is right."]],
[["Hypothesis","A claim that a test could prove wrong."],["Control","The version without your change, for comparison."],["Pre-registration","Writing your plan before you see results."],["Statistical power","The chance that your test finds a real effect."]],
[["Ablation","Removing one part to see how much it mattered."],["Confidence interval","A range that shows how sure you can be."],["Reproducible","Another person can run it and get the same result."],["Limitation","An honest note on where your result may not hold."]],
[["Discovery","Learning the real problem before you suggest a solution."],["Decomposition","Splitting a big problem into parts that you can test."],["Statement of work","A document that says what you will deliver, and what you won't."],["Stakeholder","Anyone who is affected, or who can say yes or no."]],
[["Protection gap","The share of losses that no insurance covers."],["Parametric cover","Insurance that pays when a measured event happens, such as a wind speed."],["Thin slice","The smallest version that works from end to end."],["Sealed bid","An offer that rivals can't see."]],
[["Runbook","Step-by-step instructions for running or fixing a system."],["Residual risk","The risk that is left after your controls."],["Unit cost","The cost of one finished case."],["Handover","Giving a system to the people who will run it."]],
[["Portfolio","Public proof of what you can do."],["System design interview","You design a large system aloud, and explain your trade-offs."],["Deep dive","Detailed questions about one project that you led."],["STAR","A way to tell a story: situation, task, action, result."]],
[["Eligibility","Whether the law lets this kind of idea be patented."],["Inventor","A person who conceived the idea. A tool can't be one."],["Assignment","A contract that gives an invention to someone else, often an employer."],["Public disclosure","Sharing an idea openly, which can start or end your right to file."]],
[["Prior art","Everything public before your filing date."],["Novelty","No single earlier source shows the whole idea."],["Obviousness","A skilled person would have found it without real invention."],["CPC code","A category number that helps you search patents."]],
[["Claim","The sentence that sets the legal edge of an invention."],["Independent claim","A claim that stands alone, and is usually the broadest."],["Dependent claim","A claim that adds a detail to an earlier one."],["Design-around","Getting the same result without using your claim."]],
[["Provisional application","A lower-cost first filing that holds your date for 12 months."],["Specification","The written part that teaches others to build it."],["Trade secret","Knowledge that is protected because it stays private."],["Freedom to operate","Whether you can sell something without using another person's patent."]]];

// Set-up steps for people who work only in Claude Code. Same order as START; a missing number means that the normal step fits.
const ALONE={1:["Skip the editor","You don't need one. Claude Code creates and changes files for you, and it can show and explain each of them.",["Nothing to install. You can add VS Code later if you'd like to see many files at once.",""],["Nothing to install. You can add VS Code later if you'd like to see many files at once.",""],"One step less.","You can change this choice at the top of the page at any time."],
5:["Make your learning folder","Everything you build goes here. The last line starts Claude Code inside the folder.",["",`mkdir -p ~/learn
cd ~/learn
claude`],["Run these in Ubuntu.",`mkdir -p ~/learn
cd ~/learn
claude`],"Claude Code asks if you trust this folder, because it can work in it. It is your own new folder, so say yes. Then it asks you to sign in.",["If claude isn't found, close the terminal, and open a new one.","If claude isn't found, close the Ubuntu window, and open a new one."]],
6:["Practice: create a file","You will do this in almost every lab. In Claude Code, type: Create hello.py with exactly the code that I give you, and change nothing. Then paste the code below, and press Enter.",["It shows you the file first. Read it, and say yes.",`# file: hello.py
name = "engineer"
print(f"Hello, {name}. Your tools work.")`],["It shows you the file first. Read it, and say yes.",`# file: hello.py
name = "engineer"
print(f"Hello, {name}. Your tools work.")`],"Claude Code says that it created hello.py.","If it changed something, tell it to use your exact code."],
7:["Practice: run a command","Inside Claude Code, a line that starts with ! runs in the terminal. You can also leave Claude Code with /exit, and type the command without the !.",["Type ! first, and then the command below.","uv run hello.py"],["Type ! first, and then the command below.","uv run hello.py"],"Hello, engineer. Your tools work.","If it says no such file, ask Claude Code: which folder am I in, and what is here?"],
8:["Practice: break it, and read the error","Errors are instructions. Ask Claude Code: delete the last bracket in hello.py, and don't fix it. Then run it again. Read the last line first, because it says what is wrong. The line above it says where. Then ask for the bracket back.",["","uv run hello.py"],["","uv run hello.py"],"First a SyntaxError with a line number. After the fix, the greeting again.","Before you ask for a fix, say aloud what you think is wrong. That habit is worth more than the fix."]};
