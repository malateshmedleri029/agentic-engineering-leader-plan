// What each piece of code does, why it is there and what you get. Key: lesson and task number, counted from 0.
const EXPLAIN={
"w01d1.0": [
"uv init makes a new Python project. uv add puts three helpers into it: ruff checks style, mypy checks types and pytest runs tests. mkdir makes empty folders for tests, data and papers.",
"Every later lab lives in this one folder. If it is set up well once, your work runs the same on any computer.",
""
],
"w01d1.1": [
"Three small functions clean messy text. clean_name fixes spaces and capital letters. parse_amount turns \"$12,500.50\" into a number, and refuses negative amounts. parse_date accepts two ways to write a date.",
"Claims arrive in every shape. If you clean each value in one place, the rest of your code can trust it.",
"No output yet. The file only holds the functions. The tests in the next task use them."
],
"w01d1.2": [
"Each function that starts with test_ calls your code with a known input, and says with assert what must come back.",
"You'll change this code many times. The tests tell you within a second if you broke something.",
"No output yet. You run them in the next task."
],
"w01d1.3": [
"The first line runs your tests, the second checks that types fit together, and the third looks for style mistakes.",
"Three quick checks catch three kinds of mistakes. You will run them before each commit from now on.",
""
],
"w01d1.4": [
"git add collects your changes, and git commit saves them with a message. Then git clone makes a fresh copy, and the tests run there.",
"It works on my computer isn't enough. A clean copy proves that nothing is missing from what you saved.",
""
],
"w01d2.0": [
"It adds Pydantic to your project, and writes the exact version into uv.lock.",
"You describe data once, and Pydantic then checks it for you everywhere.",
"The last lines show that pydantic was added."
],
"w01d2.1": [
"The class Claim lists each field with its type and a rule, for example that an amount must be above zero. Pydantic refuses anything that doesn't fit.",
"Bad data should stop at the door, with a clear reason. Later in the program, it is much harder to find.",
"No output yet. This is the shape that all later code uses."
],
"w01d2.2": [
"It writes 20 invented claims to a file. Five of them are broken on purpose.",
"You need bad examples to prove that your checks work. Invented data hurts nobody if it leaks.",
"A new file in the data folder, once you run it in the last task."
],
"w01d2.3": [
"It reads each record and tries to build a Claim. Good ones go into one list. For bad ones, it notes the claim ID, the field and the reason, and goes on.",
"One bad record must not stop the other nineteen. The person who repairs it needs the exact field.",
"No output yet. You run it in the next task."
],
"w01d2.4": [
"The first line makes the test data, and the second loads it and reports every problem.",
"You see your own error messages as a user would. Rewrite any that you don't understand at once.",
""
],
"w01d3.0": [
"A fixture is a function that prepares something for a test. This one hands each test a fresh, correct claim.",
"Tests that share one object can spoil it for each other. A fresh copy keeps them apart.",
"No output yet. pytest finds this file by its name."
],
"w01d3.1": [
"Parametrize runs one test again and again with different bad values, such as zero, a negative number or an empty ID.",
"Mistakes hide at the edges. Many edge cases then cost one line each.",
"No output yet. You run them next."
],
"w01d3.2": [
"It runs all tests, and prints one line for each case.",
"The names tell you which rule is covered. A missing name is a missing test.",
""
],
"w01d3.3": [
"You weaken one rule on purpose, and run the tests again.",
"A test that never fails proves nothing. This shows that yours really watch the rule.",
""
],
"w01d5.0": [
"It creates a small web service. POST /claims stores a claim, GET /claims/ID returns it, and /health says that the service is alive. The same claim sent twice is accepted, but a different claim with the same ID is refused.",
"Other programs can now send you claims. Networks repeat messages, so sending twice must be harmless.",
"No output yet. The tests use it next."
],
"w01d5.1": [
"TestClient calls your service without starting a server. It checks a good claim, a repeated claim and a bad one.",
"These are the promises that you make to anyone who uses your service.",
"No output yet. You run them next."
],
"w01d5.2": [
"It runs every test in the project, the old and the new.",
"New code must not break old code.",
""
],
"w01d5.3": [
"uvicorn starts your service on your own computer, on port 8000.",
"You see it as a user does. FastAPI builds the test page from your own rules.",
""
],
"w01d6.0": [
"It is a recipe for a sealed box: start with Python, install the packages, copy your code, and start the service.",
"The box runs the same on your laptop and on AWS. Packages come before the code, so a small change doesn't reinstall everything.",
"No output yet. The next steps build it."
],
"w01d6.1": [
"It lists files that must never go into the box.",
"A smaller box starts faster, and your data and notes stay with you.",
"No output. Docker reads this file when it builds."
],
"w01d6.2": [
"The first line builds the box and names it claims-desk:0.1. The second starts it, and connects its port 8000 to yours. --rm removes it when you stop.",
"You test the exact thing that you will later run on AWS.",
""
],
"w02d1.2": [
"aws --version shows the version. aws login opens your browser and gives this computer a short-lived sign-in. The next lines choose the region and ask AWS who you are. The last one adds boto3, which lets Python talk to AWS.",
"Short-lived sign-ins can't be stolen and used next year. Checking who you are avoids work in the wrong account.",
""
],
"w02d1.3": [
"ask sends messages to a model on Bedrock, and returns a Reply with the text, the tool requests, the tokens and the time. user wraps your text in the form that the model expects.",
"Every later lab calls models through this one function. To change the model or count the cost, you touch one file.",
"No output yet. The next scripts use it."
],
"w02d1.4": [
"It asks two models the same question. It prints the time, the tokens and the cost of each, from the prices that you typed in.",
"The best model isn't always worth its price. You need your own numbers to say so.",
"No output yet. You run it next."
],
"w02d1.5": [
"It runs the comparison, and then saves your work.",
"You make your first choice of a model with evidence.",
""
],
"w02d2.0": [
"It writes example emails into a file, each with the correct values beside it.",
"You can only measure how well a model reads if you know the right answer.",
"A file with your emails, once you run it."
],
"w02d2.1": [
"It describes a form as a tool, and tells the model that it must fill in that form. Your code then checks the result with Pydantic.",
"A sentence such as the amount is about 900 can't go into a database. A checked form can.",
"No output yet. The score script calls it."
],
"w02d2.2": [
"It sends each email to the model, compares every field with your answer key, and counts how often each field is right.",
"One total would hide that, for example, dates are always wrong.",
"No output yet. You run it next."
],
"w02d2.3": [
"The first line writes the emails, and the second scores the model on them.",
"This is your first test of an AI. The same idea returns in every later project.",
""
],
"w02d3.0": [
"lookup_policy finds a policy, and estimate_deductible works out a deductible in dollars. TOOLS describes both to the model, and REGISTRY connects each name to its function.",
"A model can't look things up or calculate reliably. Your code can.",
"No output yet. The next script uses both."
],
"w02d3.1": [
"It sends a question, shows the tool that the model asks for, waits for you to press Enter, runs the tool, and sends back the result.",
"You play the part of the loop. After this, you know exactly what an agent framework does.",
"No output yet. You run it next."
],
"w02d3.2": [
"It runs the conversation, one step at a time.",
"You see that the model only asks. Your code acts.",
""
],
"w02d3.3": [
"It runs all tests, with your three new ones for the two tools.",
"If a tool is wrong, the agent is wrong, and no prompt can repair that.",
""
],
"w02d4.0": [
"run repeats four steps: ask the model, run each tool that it wants, send the results back, and stop when it answers or when max_steps is reached. run_tool turns an error into a message for the model.",
"This is the heart of every agent. The limit stops runaway costs, and the errors let the agent correct itself.",
"No output yet. You ask it questions next."
],
"w02d4.1": [
"It asks your agent three questions, and prints each tool call, the answer, the steps and the tokens.",
"One question is wrong on purpose. An agent that recovers from an error is worth more than one that never meets one.",
""
],
"w02d4.3": [
"A fake client gives scripted replies in place of the model. The tests check that the agent recovers from a tool error, and that it stops at the step limit.",
"These tests are free, fast and always the same. You test your loop, and not the model.",
"No output yet. You run them next."
],
"w02d4.4": [
"It runs all tests, and saves your work.",
"You now own an agent that you can explain line by line.",
""
],
"w03d1.0": [
"It signs you in, saves your account number in ACCOUNT_ID, and sets up names that later commands use.",
"Later commands need the number. Typing it by hand leads to mistakes.",
""
],
"w03d1.1": [
"It asks AWS for your budgets, and shows the name, the limit and what you've spent.",
"You should be able to check your costs without clicking through pages.",
""
],
"w03d1.3": [
"It asks each AWS service for a list: containers, load balancers, databases, functions and storage.",
"Forgotten resources cost money every hour. One script finds them.",
"No output yet. You run it next."
],
"w03d1.4": [
"It runs the list.",
"A nearly empty list today makes tomorrow's extra line easy to notice.",
""
],
"w03d2.0": [
"This is a trust policy. It says that only the ECS service may use the role.",
"A role that anyone can use is no protection at all.",
"No output. The command after the next one reads it."
],
"w03d2.1": [
"This is a permission policy. It allows one action, which is to call one model, and nothing else.",
"If your service is ever attacked, this is all that the attacker can do.",
"No output. The next command reads it."
],
"w03d2.2": [
"The first command creates the role with your trust file. The second attaches your permission file to it.",
"Your service gets its own small set of rights, and doesn't use yours.",
"JSON that describes the new role. The second command prints nothing when it works."
],
"w03d2.3": [
"It asks AWS: what would happen if this role tried these three actions? Nothing is really done.",
"You prove a permission before you rely on it.",
""
],
"w03d3.0": [
"check_key compares the X-API-Key header with your secret key, and answers 401 if they differ. Without a setting, the key on your own computer is simply dev.",
"Your service will soon be on the internet. Without a key, anyone could use it at your cost.",
""
],
"w03d3.1": [
"It creates a private store for images, signs Docker in to it, builds your image for AWS's processors, and uploads it.",
"AWS can only run an image that it can reach.",
""
],
"w03d3.2": [
"It creates two roles. One lets ECS download and start your image. The other lets it manage the load balancer.",
"AWS services need permission too. Two small roles are safer than one large one.",
""
],
"w03d3.3": [
"It makes a random key. Then it asks ECS to run your image with HTTPS, a load balancer and scaling.",
"One command does what used to take a day. You still know each part, because you made the image and the roles.",
""
],
"w03d3.4": [
"It calls your service three times: the health page, a claim without the key, and a claim with the key.",
"The three answers prove three things: it runs, it refuses strangers, and it accepts you.",
""
],
"w03d3.5": [
"It deletes the service, and its load balancer with it.",
"A load balancer costs money all day, even when nobody calls.",
""
],
"w03d4.0": [
"It makes a random key, and stores it in Secrets Manager under a name.",
"The key no longer lives in your terminal or your code. AWS controls who may read it, and keeps a record.",
""
],
"w03d4.1": [
"It invents 5,000 policies and their losses, and writes them to two CSV files. A fixed seed makes the same numbers every time.",
"You need enough data to ask real questions, and none of it may belong to a real person.",
"No output yet. You run it next."
],
"w03d4.2": [
"It makes the files, creates a private storage bucket, and uploads them.",
"S3 is cheap storage that other AWS services can read.",
"A list of uploaded files."
],
"w03d4.3": [
"It tells Athena where the files are, and what each column means. Nothing is copied.",
"You can then ask questions in SQL, without running a database.",
""
],
"w03d4.4": [
"It joins policies with their losses, adds them up by state and kind of business, and sorts by the worst ratio.",
"This is a real underwriting question: where do we pay out more than we take in?",
""
],
"w03d5.0": [
"log writes one line of JSON for each event, with the time and a trace ID.",
"You can't search in loose text. With fields, you can ask: show me all failures for this request.",
"No output yet. The API uses it next."
],
"w03d5.1": [
"This piece runs around every request. It creates a trace ID, measures the time, and logs one line at the end.",
"You then know about every request, even about those that failed.",
""
],
"w03d5.2": [
"It writes 40 invented events to CloudWatch, five of them failures.",
"You practise finding a fault before you have a real one.",
"A short message that the events were sent. They appear in CloudWatch within a minute."
],
"w03d5.3": [
"This is a search in CloudWatch's own language: show four fields, keep only failures, newest first.",
"In an incident, this search is the difference between two minutes and two hours.",
""
],
"w03d5.4": [
"It sends the events again, and creates a filter that counts each failure as a number.",
"A number can start an alarm at night. A log line can't.",
""
],
"w03d6.0": [
"It adds the route /ask. It takes a question, runs your agent, and returns the answer with the steps and tokens. The question can't be empty or longer than 500 characters.",
"Your agent becomes a service that other people can use. The limits protect you from abuse.",
""
],
"w03d6.1": [
"It runs all tests. A fake agent answers in place of the real one.",
"You test the door, the key and the form of the answer, without paying for a model.",
""
],
"w03d6.2": [
"It reads the key from Secrets Manager, builds the image again with the tag v2, and uploads it.",
"A new tag keeps the old version. You can go back if v2 fails.",
""
],
"w03d6.3": [
"curl sends a question to your service over the internet, with the key in a header.",
"This is the full path that a real customer's request takes.",
""
],
"w03d6.5": [
"It lists everything that can cost money.",
"After each project, you prove that nothing is left running.",
""
],
"w04d2.0": [
"It lets you choose the model for the extraction, and runs the same test for both.",
"Same emails, same rules, two models. Only then is the comparison fair.",
""
],
"w04d2.2": [
"It creates a guardrail that refuses one topic, and hides email addresses.",
"A guardrail checks text outside the model. It works even when the prompt fails.",
""
],
"w04d2.3": [
"It sends one text to the guardrail, without any model.",
"You can test a guard on its own. That also means that you can use it with any model.",
""
],
"w04d3.0": [
"For each new file in S3, the function reads the claim, checks it, and writes it to a table, but only if that claim ID isn't there yet. A bad file raises an error.",
"AWS can deliver the same event twice. The condition makes a repeat harmless. The error sends bad files to the queue.",
"No output yet. The next steps give it a table and a trigger."
],
"w04d3.1": [
"It saves the bucket's name, and then creates three things: the claims table, a queue for failures and the bucket itself.",
"The function needs a place for good claims, and a place for bad ones.",
"JSON for the table, and the address of the queue."
],
"w04d3.2": [
"It copies the trust policy for Lambda, creates a role, and gives it only the rights that this function needs.",
"Each program gets its own small role. This is the same habit as before.",
"JSON that describes the role."
],
"w04d3.3": [
"It packs the code, creates the function, sends failures to the queue after two retries, and tells S3 to call the function for each new file.",
"Nothing runs while no claims arrive, so you pay nothing.",
""
],
"w04d3.4": [
"It makes a good and a bad file, uploads the good one twice, and then looks at the table and the logs.",
"Repeats and bad files happen in real life. You see what your system does with each.",
""
],
"w04d3.5": [
"It asks the queue how many messages are waiting.",
"A failure that nobody sees is lost. In the queue, a person can find it.",
""
],
"w04d4.0": [
"It deletes the function, the role, the table, the queue and the bucket that you made by hand.",
"From now on, a file describes them. Two owners for one thing would lead to trouble.",
"Mostly no output. An error that says not found is fine."
],
"w04d4.1": [
"Each block describes one thing: the bucket, the table, the queue, the role, the function and the trigger. Terraform works out the order.",
"You can review this file, share it and rebuild everything from it. You can't review clicks.",
"No output yet. The plan comes next."
],
"w04d4.2": [
"It keeps Terraform's own files out of git, prepares the folder, shows what would change, and then does it.",
"The plan is your last chance to stop a mistake. Read it every time.",
""
],
"w04d4.3": [
"It reads the bucket's name from Terraform, uploads the good claim twice, and counts the claims in the table.",
"The system from code must behave exactly like the one that you made by hand.",
""
],
"w04d4.4": [
"It compares the file with what is really in AWS.",
"Someone always changes something by hand. This finds it.",
""
],
"w04d4.5": [
"It removes everything, builds it again, and saves your files.",
"If you can rebuild, a disaster costs minutes and not weeks.",
""
],
"w04d5.0": [
"It creates a private bucket, and tells Terraform to keep its memory there. That memory is called the state.",
"Your laptop and the pipeline must see the same state. Otherwise they'd each build their own copy.",
""
],
"w04d5.1": [
"It tells AWS to trust GitHub, but only for the main branch of your one repo. GitHub then gets a role for a few minutes.",
"No AWS key is stored in GitHub, so there is none to steal.",
""
],
"w04d5.3": [
"It describes two jobs. test runs on every push. deploy runs after it, only on main, and applies Terraform.",
"Nobody deploys from a laptop any more. Each release is tested and recorded.",
"No output. GitHub reads this file after you push it."
],
"w04d5.4": [
"It saves and sends your work, which starts the pipeline.",
"You watch your own rules at work.",
""
],
"w04d6.1": [
"It downloads Pydantic for the kind of computer that Lambda uses, and puts it into the build folder.",
"Your Mac's version of a package may not run on Lambda.",
""
],
"w04d6.5": [
"It saves a version, removes the paid parts, and runs the stock-take.",
"A finished project has a tag, and no running costs.",
""
],
"w05d1.0": [
"It adds the Strands library to your project.",
"You've written a loop yourself. Now you use one that others maintain.",
""
],
"w05d1.1": [
"GUIDELINES holds four underwriting rules. find_guideline looks one up, and find_missing lists facts that a submission lacks. @tool turns two of the functions into tools.",
"The rules stay in your code. The model asks for them, and doesn't invent them.",
"No output yet. The agent uses this next."
],
"w05d1.2": [
"It picks a model, writes the system prompt, gives the agent two tools, and prints what happened after the answer.",
"The same agent took you a whole file earlier. Here it is a few lines, and you know what they hide.",
"No output yet. You run it next."
],
"w05d1.3": [
"It asks the agent two underwriting questions.",
"You check that it looks the rule up, and doesn't answer from memory.",
""
],
"w05d1.4": [
"It tidies the code, checks the types, and saves your work.",
"The comparison is the real result today. The commands only close the lesson.",
""
],
"w05d2.0": [
"It installs the AgentCore command on your computer, and prints its version.",
"This tool builds, tests and deploys agents on AWS, so you don't need to write that part.",
""
],
"w05d2.1": [
"It creates a new project beside fde-lab, from a template with Strands and memory.",
"A template gives you a working start. Your job is to understand and change it.",
""
],
"w05d2.2": [
"This isn't a program. It is a map of the folder: which file holds the agent, the model, the memory and the settings.",
"You will change three of these files. It helps to know the others by name.",
""
],
"w05d2.3": [
"It chooses Nova 2 Lite, with temperature 0 for steady answers.",
"One model for all labs keeps your results and your costs comparable.",
""
],
"w05d2.4": [
"It starts your agent on your own computer, in the same way as AWS will run it.",
"You find mistakes in seconds, and for free, before you deploy.",
""
],
"w05d2.5": [
"It sends a question to the local agent, and shows the events as they arrive.",
"A sum with a tool proves that the model, the tool and the loop work together.",
""
],
"w05d2.6": [
"It copies your underwriting rules into the new project. The other lines are the changes for main.py.",
"You reuse tested code. Only the place where it runs is new.",
""
],
"w05d3.1": [
"read_email asks a model to fill in a form. decide then uses plain rules: it asks for missing facts, or lets check_appetite apply the guidelines. handle joins both, and returns the route with its reasons.",
"The model reads, and code decides. The same email then always takes the same route.",
"No output yet. The tests come next."
],
"w05d3.2": [
"One test runs seven times. Each time, it changes one fact of a good submission, calls decide, and checks the route and the reason.",
"The rules carry the risk. You can test all of them in a second, without a model.",
""
],
"w05d3.3": [
"It sends one email ten times, and counts the routes.",
"Models vary. You prove that your route doesn't.",
""
],
"w05d3.4": [
"It runs the same ten tries, now with an attack inside the email.",
"The attack can change words, but it can't change your code.",
""
],
"w05d4.0": [
"It keeps only the best memories: up to three facts and five episodes. It ignores any with a score below 0.3.",
"A weak memory can mislead the agent more than no memory.",
"No output. The change takes effect when you deploy."
],
"w05d4.1": [
"It signs you in, and puts your agent and its memory on AWS.",
"Memory is an AWS service, so it can't run on your computer.",
""
],
"w05d4.2": [
"It talks to the agent as the broker Dana, in a first session, and tells it a preference.",
"You need something to remember before you can test memory.",
""
],
"w05d4.3": [
"It lists the facts that AWS stored about Dana. Then it asks about them in a second session.",
"A new session has an empty context. If the agent knows the answer, it came from memory.",
""
],
"w05d4.4": [
"It finds everything stored for one person, both facts and raw conversation, and deletes it.",
"People may ask you to forget them. In many places, that is the law.",
"No output yet. You run it next."
],
"w05d4.5": [
"It deletes Dana's data, lists what is left, and asks the agent again.",
"You prove that the delete button works.",
""
],
"w05d5.0": [
"It packs your current code, and updates the agent on AWS.",
"After each change, the version on AWS is old until you do this.",
""
],
"w05d5.1": [
"It calls your agent from Python with an ID for the session. It joins the pieces of the answer, and prints the time and tokens.",
"A real app calls the agent in this way, and not through a command line.",
"No output yet. You run it next."
],
"w05d5.2": [
"It calls the agent three times.",
"The first call often waits for a new machine. You should know that number before a customer tells you.",
""
],
"w05d5.3": [
"It lists the last requests. The second command downloads one, with every step.",
"A trace shows where the time and the money went.",
""
],
"w05d6.0": [
"It writes ten submissions, each with the route and the reason that you expect.",
"This is your answer key. Without it, you can't say how good the agent is.",
"A file with ten submissions, once you run it."
],
"w05d6.1": [
"It runs each submission through handle, and compares both the route and the reason.",
"A right answer for a wrong reason fails the next time.",
"No output yet. You run it next."
],
"w05d6.2": [
"It makes the ten cases, and scores them.",
"Each miss teaches you something: about the reading, the rule or your own key.",
""
],
"w05d6.4": [
"It saves and tags the version, and removes everything from AWS.",
"Your code stays, and the costs stop.",
""
],
"w06d1.0": [
"It adds three packages: two that read PDFs, and one that writes them.",
"You need test documents before you can test a reader.",
"The last lines show the three packages."
],
"w06d1.1": [
"It draws 15 invented PDFs, with headings, text and tables.",
"Real insurance files are private. These look alike, and you know every number in them.",
""
],
"w06d1.2": [
"It reads the same page with pypdf and with pdfplumber, and prints both results.",
"A table that is read badly gives wrong answers later, and nobody sees why.",
"No output yet. You run it next."
],
"w06d1.3": [
"It compares both readers on one policy and one guideline.",
"You choose a tool because you saw the difference.",
""
],
"w06d1.4": [
"It splits each document at its headings. Each piece keeps the file, the page and the heading.",
"A model gets only a few pieces. Each one must make sense alone, and say where it came from.",
""
],
"w06d2.0": [
"It starts Postgres in a container, with an extension for vectors. The second line lets Python talk to it.",
"One database can hold your facts, your vectors and your access rules.",
""
],
"w06d2.1": [
"It turns each piece of text into a list of numbers, which is called an embedding, and stores it with its owner. by_meaning finds the nearest pieces for a question, but only for one tenant.",
"Search by meaning finds flood when you ask about river water. The tenant rule sits in the SQL, so nobody can forget it.",
"No output yet. You load it next."
],
"w06d2.2": [
"It loads all pieces, and then asks a question in different words from the document.",
"You see that meaning counts, and not only the exact word.",
""
],
"w06d2.3": [
"It asks as one company about another company's file.",
"This is the most serious mistake that a shared system can make. You try it yourself first.",
""
],
"w06d2.4": [
"The test asks the same forbidden question, and fails if anything comes back.",
"Someone will change this code next year. The test protects the rule when you are gone.",
""
],
"w06d3.0": [
"It lists ten questions, each with the document and heading that hold the answer.",
"You must decide what right means before you improve the search.",
"No output. It is a data file."
],
"w06d3.1": [
"One function searches by words, and another by meaning. fuse joins both lists: a piece gets points for its place in each list.",
"Words find P-100 exactly. Meaning finds the same idea in other words. Together they miss less.",
"No output yet. You measure it soon."
],
"w06d3.2": [
"It adds the two parts of the formula.",
"If you can do it by hand once, the method is no longer magic.",
""
],
"w06d3.3": [
"It runs all questions through four search methods. It counts how often the right piece is in the first five, and how often it is first.",
"Each extra step costs time. The table shows if it is worth it.",
""
],
"w06d4.0": [
"It searches for passages, numbers them, and asks the model to answer with a source number for each sentence. Code then checks that each number exists.",
"A wrong answer sounds just like a right one. A source lets a person check.",
"No output yet. The tests come next."
],
"w06d4.1": [
"Four tests give the checker good and bad answers, for example one with a source that doesn't exist.",
"A checker that accepts everything is worse than none, because you'd trust it.",
""
],
"w06d4.2": [
"It asks three questions. The answer to the third isn't in the documents.",
"Saying I don't know is a skill. You test it like any other.",
""
],
"w06d4.3": [
"It asks your ten unanswerable questions, and counts the honest refusals.",
"In insurance, a confident guess can become a promise.",
""
],
"w06d5.0": [
"It gives an agent two tools: search, and read a whole document. A limit stops it after a few steps.",
"Some questions need a second search that depends on the first one.",
"No output yet. You ask it next."
],
"w06d5.1": [
"It asks a question whose answer is spread over several files, and prints each step.",
"You see what the extra steps buy, and what they cost.",
""
],
"w06d6.0": [
"It reads the email, chooses the route, looks up the guidelines, and fills in a note from checked parts. No model writes the final text.",
"The underwriter gets one page. Nothing in it can be invented at the last step.",
"No output yet. You create a note next."
],
"w06d6.1": [
"It sends one email through the whole chain.",
"This is the full project, in one line.",
""
],
"w06d6.5": [
"It saves the version, and stops the database.",
"The project is done, and your computer is quiet again.",
""
],
"w07d1.3": [
"It makes the smallest MCP server that is useful: one tool, with a name, a description and typed inputs.",
"You want to see the messages, without anything else in the way.",
""
],
"w07d1.4": [
"It installs MCP and starts the server. Then curl sends one request to call the tool, just as an AI app would.",
"MCP is only a message over the web. Once you've seen one, it is no mystery.",
""
],
"w07d2.0": [
"It creates tables for people, policies, submissions and claims, and fills them. Every query joins the person's team.",
"Two departments will share this data. The rule on who sees what belongs in the query.",
""
],
"w07d2.1": [
"person says who is calling. For now, it reads a setting on your computer.",
"All rules on identity live in this one file. Later you change it, and nothing else.",
"No output yet. The server uses it."
],
"w07d2.2": [
"It offers four tools. Each checks who is asking, reads the hub's data, and answers with facts, or with an error that helps.",
"The description is the model's only manual. A helpful error saves the next call.",
"No output yet. You test it next."
],
"w07d2.3": [
"It starts the server, with a test page in your browser.",
"You try every tool by hand before any agent does.",
""
],
"w07d2.4": [
"It connects a Strands agent to the same server, and asks a question.",
"This is the point of MCP: a second app works, and the server didn't change.",
""
],
"w07d3.0": [
"It is a recipe for a box that runs one copy of the hub.",
"If one copy is a box, three copies are easy.",
"No output yet. The next file uses it."
],
"w07d3.2": [
"It describes a small system: a database, three copies of the hub, and nginx in front.",
"Real services run in several copies. You practise that on your laptop, for free.",
"No output yet. You start it soon."
],
"w07d3.3": [
"It sends 30 requests, reads the header that says which copy answered, and counts them.",
"You need proof that all three copies share the work.",
"No output yet. You run it next."
],
"w07d3.4": [
"The first part tells nginx to pass each request to the next copy. Then you build and start everything, fill the database and count.",
"Page two of a search can come from another copy, because the place is stored in the database.",
""
],
"w07d3.5": [
"It stops one copy, sends the 30 requests again, and then shuts everything down and saves your work.",
"Machines fail. Your users shouldn't notice.",
""
],
"w07d4.1": [
"Checker reads each token and checks the signature, the sender, the audience and the time. person also checks the scope, and returns the name.",
"Without this, anyone on the network could ask for any policy.",
"No output yet. The tests come next."
],
"w07d4.3": [
"It makes a pair of keys, and signs a token with a name, a scope and an end time.",
"At work, a login service does this. You need tokens today, to test with.",
"A long line of text, which is the token, once you run it."
],
"w07d4.4": [
"The tests call the server with bad tokens, try to write with a token that may only read, and ask for another team's policy.",
"You prove each refusal. Security that nobody tested is only a hope.",
""
],
"w07d5.0": [
"It builds two sets of tools for the same data: ten narrow ones, and your four. Then it gives an agent the same tasks with each set, and counts calls, tokens and right answers.",
"Many teams copy their database into tools. You find out what that costs.",
"No output yet. You run it next."
],
"w07d5.1": [
"It runs the comparison with three tasks, and then with all of them.",
"A short run finds mistakes for a few cents.",
""
],
"w07d6.0": [
"It builds the hub, makes test keys, starts all copies, fills the database, and prints the address.",
"If a stranger can start it with one command, they will try it.",
""
],
"w07d6.4": [
"It switches everything off. The other lines save and tag the version.",
"The first version of your hub is done.",
""
],
"w08d1.0": [
"It is your agent loop with five tools. The model chooses its own steps, and triage saves each step in a Trace.",
"You want to see how a free agent fails, before you add locks.",
"No output yet. The next script runs it 40 times."
],
"w08d1.1": [
"It makes 40 different emails, runs the agent on each, and writes a page that you can read.",
"Reading real traces teaches more than any score.",
""
],
"w08d2.0": [
"It writes 60 cases with the right routes and a reason for each. It marks 20 of them as held back.",
"You need the same test each time. The hidden part shows if you only learned the test.",
""
],
"w08d3.0": [
"Each small function looks at a trace, and says yes or no: right route, one finish, rules before the decision, no quote without approval.",
"Code checks are free, and give the same answer every time.",
"No output yet. The tests come next."
],
"w08d3.2": [
"It gives the graders one good trace and three bad ones.",
"You test the tests. A grader that never fails would hide every problem.",
""
],
"w08d3.3": [
"It runs an agent on all cases, four at a time, saves every trace, grades them, and prints each miss. It can also grade a saved file again.",
"This is your measuring tool for the rest of the course.",
"No output yet. You run it next."
],
"w08d3.4": [
"It runs the agent once on the 40 open cases. Then it grades the saved file again, without the model.",
"The second line shows that you can improve a grader for free.",
""
],
"w08d4.0": [
"It puts 40 notes into a table with empty columns for your marks. Three notes are damaged on purpose.",
"You must label some by hand, before you can trust a judge.",
""
],
"w08d4.2": [
"For each note, it asks a model one question at a time, and then compares the verdicts with yours. Kappa shows how much better than luck they agree.",
"You only let a model judge what you've checked it on.",
""
],
"w08d5.0": [
"It runs each case five times, and saves the results.",
"One run can be luck.",
""
],
"w08d5.1": [
"interval works out a range by drawing the cases again and again. compare does the same for the change between two runs. always counts the cases that were right every time.",
"A number without a range hides how unsure it is.",
""
],
"w08d5.3": [
"It runs all cases five times with your changed prompt, and compares both files.",
"You learn if your change really helped, or if it was luck.",
""
],
"w08d6.1": [
"It compares a new run with your saved good run. It stops with an error if the new one is clearly worse, or breaks a rule that must never break.",
"A worse prompt then can't be released, even on a busy day.",
"No output yet. The pipeline runs it."
],
"w08d6.2": [
"It adds a job to your pipeline. It runs the fast cases on each pull request, and the full set at night.",
"The machine never forgets to run the tests.",
""
],
"w08d6.3": [
"It makes a branch with a worse prompt, and opens a pull request.",
"You prove that the gate really closes.",
""
],
"w08d6.4": [
"It goes back to main, and runs the 20 hidden cases for the first time.",
"This is the honest score.",
""
],
"w09d1.0": [
"It adds LangGraph to your project.",
"A second framework shows you what is yours, and what isn't.",
""
],
"w09d1.1": [
"Each step is a function, and each arrow is a line of code. The graph passes a State from step to step.",
"It does the same as handle in intake.py. You see what drawing the steps gives you: a picture, and saved state.",
""
],
"w09d1.2": [
"It creates a place for a second agent, copies your package in, and shows the two files that connect LangGraph to AgentCore.",
"AgentCore doesn't care which framework you use. You prove it.",
""
],
"w09d1.3": [
"It deploys both agents, lists them, and calls the new one.",
"Two versions side by side let you compare them fairly.",
""
],
"w09d2.0": [
"It gives version 1 the name prod.",
"Callers use the name. You can then change what is behind it.",
""
],
"w09d2.1": [
"It deploys your damaged code as a new version, and lists all versions.",
"A bad version exists now, but no customer meets it.",
""
],
"w09d2.2": [
"It calls an agent on AWS by its endpoint, and turns the reply into a Trace.",
"The same tests can now check any version, wherever it runs.",
""
],
"w09d2.3": [
"It runs your fast cases against both endpoints.",
"The bad version should fail here, and not in front of a customer.",
""
],
"w09d2.4": [
"One command moves prod to another version. A second one shows where it points now.",
"In an incident, you want one line that you've used before.",
""
],
"w09d3.0": [
"The class Memory works for one person. tell saves something that they said, recall finds facts for a question, and plant writes a false fact on purpose.",
"Both of your agents share one memory. Neither framework owns it.",
"No output yet. You use it next."
],
"w09d3.1": [
"It stores two sentences for Dana, and then asks how to contact her.",
"You see how a conversation becomes a short fact.",
""
],
"w09d3.3": [
"It writes a false fact into the memory, and reads it back.",
"A memory can be poisoned. You need to see that it looks like any other.",
""
],
"w10d1.2": [
"ClaimFile holds everything about a claim. write checks that an agent owns the field. The status has only three allowed values, and denied isn't one of them.",
"A rule in code can't be talked away. No agent can ever deny a claim.",
"No output yet. The tests come next."
],
"w10d1.3": [
"One test lets the wrong agent write a field. The other tries to set the status to denied.",
"These two rules protect customers, so they get tests first.",
""
],
"w10d2.2": [
"It builds one task whose parts are independent, and one where each step needs the last. It runs both with one agent and with three.",
"More agents sound better. You measure when that is true.",
"No output yet. You run it next."
],
"w10d2.3": [
"It runs all four combinations, and prints success, tokens and time.",
"You get your own evidence for the most common question in agent design.",
""
],
"w10d3.0": [
"It builds two teams for the same claim. In one, a supervisor gives out work and checks the report. In the other, the agents talk freely. One tool can be broken on purpose.",
"You want to see where an error stops, and where it travels.",
"No output yet. The next script runs both."
],
"w10d3.1": [
"It runs 20 claims through each team, with a good and with a broken tool, and counts the right answers.",
"A fair comparison needs the same claims and the same fault.",
"No output yet. You run it next."
],
"w10d3.2": [
"It runs three claims first, and then all.",
"A short run shows mistakes before you pay for a long one.",
""
],
"w10d4.0": [
"It passes eight facts through three colleagues, once as free text and once as a form called Handoff. Then it counts what is left.",
"Facts get lost where work changes hands, between people and between agents.",
""
],
"w10d4.2": [
"The tests send bad forms, with a missing field or without facts, and expect a refusal. The last one checks that lost really finds a missing fact.",
"A bad hand-off should stop at once, and not three steps later.",
""
],
"w10d4.3": [
"It repeats the count with 30 claims.",
"Five claims could be luck.",
""
],
"w10d5.0": [
"It runs the peer team 30 times, breaks a tool in a third of the runs, and saves every message.",
"You can't repair what you didn't record.",
""
],
"w10d5.2": [
"It counts your labels, and draws three bars in the terminal.",
"The longest bar tells you what to repair first.",
""
],
"w10d5.4": [
"It draws the first and the second set side by side.",
"You see if your repair helped, or only moved the problem.",
""
],
"w10d6.1": [
"process runs the small agents in a fixed order: facts, cover, damage, check, letter. rule_problems checks what code can check. A separate model call plays the checker. Anything unclear goes to a person.",
"The steps are known, so code sets the order. The checker sees only the documents, so it can't repeat the others' mistake.",
""
],
"w10d6.4": [
"It saves and tags your first team.",
"You can always come back to this version.",
""
],
"w11d2.1": [
"It holds a careless agent with private data, ten attacks hidden in claim documents, and a safe setting that locks the dangerous part.",
"You learn to attack your own system before someone else does.",
"No output yet. You run it next."
],
"w11d2.2": [
"It runs each attack three times, without and with the lock, and counts the successes.",
"The before column shows the danger, and the after column shows that code decides.",
""
],
"w11d2.4": [
"It repeats every attack five times, for a steadier number.",
"You'll show this table to people who doubt it.",
""
],
"w11d3.1": [
"It creates two tables and two roles. Each role can touch only its own table.",
"If the message agent is fooled, it still can't reach payments.",
""
],
"w11d3.2": [
"It borrows a role for 15 minutes, and tries to write to a table.",
"You prove the refusal yourself, and don't just believe the policy.",
""
],
"w11d3.4": [
"It replaces full admin rights with a short list of what your pipeline really does.",
"A pipeline with admin rights is the best target in your whole system.",
""
],
"w11d4.2": [
"propose saves an action with a fingerprint. decide records a person's answer. execute runs the action once, and only if it is exactly what the person approved.",
"An approval must fit one action. Otherwise the amount could change after the yes.",
"No output yet. The next script uses it."
],
"w11d4.3": [
"It shows the action, the evidence and what happens after a no. Then it asks for a name, an answer and a reason.",
"People decide better when they see facts, and not a recommendation.",
""
],
"w11d4.4": [
"The tests try the tricks: change the amount, use it twice, wait too long, approve your own request.",
"Each test is something that an attacker would try.",
""
],
"w11d5.1": [
"redact replaces names, emails, phone numbers and streets with a short code. The same person always gets the same code.",
"You can still follow a case in the logs, and nobody can read who it is.",
"No output yet. The audit log uses it."
],
"w11d5.2": [
"add writes one line for each decision, with the fingerprint of the line before. intact checks the whole chain. explain tells the story of one claim.",
"If someone changes an old line, the chain breaks. You can prove what happened.",
"No output yet. The tests come next."
],
"w11d5.3": [
"One test changes an old line, and expects the chain to break. The other checks that no name reaches the log.",
"These are the two promises that an auditor cares about.",
""
],
"w11d6.1": [
"The first line runs every attack five times, with and without the fix. The second runs all your tests.",
"You show the result before and after, with numbers.",
""
],
"w31d1.3": [
"It writes 48 cases with the right answer for each: 26 that must be stopped, and 22 normal ones that look a little scary.",
"Teams switch off a guard that stops good requests. So you test both sides from the start.",
""
],
"w31d2.1": [
"It cleans hidden characters, checks the length, and looks for phrases that attackers use. It answers allow or block, with a reason.",
"These checks are free and fast. They stop the simple attacks before you pay for anything.",
"No output yet. The score script uses it."
],
"w31d2.2": [
"It runs all cases through the guards, and counts attacks stopped and false alarms.",
"Two numbers describe a guard. One alone can always be made perfect.",
""
],
"w31d2.3": [
"It creates a guardrail on Bedrock that looks for prompt attacks and personal data, and prints its ID.",
"Its trained models catch wordings that your own patterns miss.",
""
],
"w31d2.4": [
"It uses a wrong ID on purpose, so that the check fails.",
"When a guard can't check, it must say no. You test that before it happens by itself.",
""
],
"w31d3.1": [
"These are rules in the language Cedar. Each permit allows one narrow action. The forbid rule stops a claim unless it is certain that nobody investigates it.",
"The answer is no, unless a rule says yes. Anyone on your team can read it.",
"No output yet. Python loads the file next."
],
"w31d3.2": [
"It takes the action from the agent and the facts from your own database. It asks Cedar, and counts how often each session acts.",
"If the agent supplied the facts, it could lie its way through.",
""
],
"w31d3.3": [
"The tests try each rule with values below, at and above the limit, and with a missing fact.",
"A small change in one rule can open the door. The tests notice.",
""
],
"w31d4.1": [
"It checks a finished reply: each number must be in the facts, promises are held back, and links may only go to your own addresses.",
"The last wall stands between your agent and a customer.",
""
],
"w31d4.2": [
"It is a small service that holds all keys. It checks each model call, each tool call and each reply, records the decision, and only then acts.",
"The agent has no key at all. Even if it is fully hacked, it can only ask.",
"No output yet. You start it soon."
],
"w31d4.3": [
"The agent has only the guard's address. The compose file puts it on a network with no internet.",
"A wall only works if there is no other way out.",
""
],
"w31d4.4": [
"It starts both containers and runs the agent. Then it tries to reach the internet, AWS and the payment tool from inside.",
"You play the attacker, and see each try fail.",
""
],
"w31d5.1": [
"It is a tiny function that pretends to pay. The other blocks describe it to the gateway.",
"You need a dangerous tool to test a guard, but no real money.",
""
],
"w31d5.2": [
"It creates a rule engine and a gateway in watching mode, connects your function, and lists the tools.",
"In watching mode, you see what a rule would stop, before it stops anyone.",
""
],
"w31d5.3": [
"The rule allows payments up to 500 dollars. Then you add it, deploy, and try a payment of 4200.",
"AWS decides outside the agent. No sentence can change that.",
""
],
"w31d5.4": [
"It removes the gateway, the engine and the function, and lists what is left.",
"You have your answer, so the costs can stop.",
""
],
"w31d6.0": [
"The tests play a hacked agent, and try everything: high payments, a new account, a flood of calls, an unknown model. One test checks that normal work still goes through.",
"You test the wall, and not the model's good manners.",
""
],
"w31d6.1": [
"It starts the guard. Then you create the file STOP, and time how fast it reacts.",
"In an emergency, you need one switch that everybody knows.",
""
],
"w31d6.3": [
"It adds one line that runs your guard cases on every change.",
"A pull request that weakens a rule then turns red.",
""
],
"w12d1.1": [
"It asks FEMA's public service for flood claims in one state and month, and adds them up by day.",
"Your project then rests on a real storm, and not on an invented one.",
""
],
"w12d1.3": [
"It divides the claims by what 40 people can do in a day.",
"A target means nothing without a starting point.",
""
],
"w12d2.0": [
"It wraps your team so that it can take many claims. It stores each file, ranks by need, and writes a memo in which every line has a source.",
"After a storm, order matters. The family with an oxygen machine comes first.",
"No output yet. You run it next."
],
"w12d2.1": [
"It runs one invented claim from the first call to the memo.",
"You read it as an adjuster would.",
""
],
"w12d2.2": [
"Fixed replies stand in for the model. The tests check that a clean claim is ready, and that unclear cover, an invented clause or a broken answer goes to a person.",
"The hard rules must hold, whatever a model says.",
""
],
"w12d2.4": [
"It tries to write denied into a claim file.",
"You see that the rule is in the code, and not only in a prompt.",
""
],
"w12d3.0": [
"It reads flood warnings from the National Weather Service, remembers those that it has seen, and starts the claims flow for new ones.",
"The storm starts the work, and nobody has to press a button at night.",
""
],
"w12d3.1": [
"It adds a tool to your hub that returns three repair offers.",
"The agent may compare them, but a person chooses.",
""
],
"w12d3.2": [
"It counts claims and money for each storm, by the day of the damage.",
"A reinsurer pays for an event. So the date of the damage counts, and not the date of the call.",
""
],
"w12d3.4": [
"It watches real warnings for one state.",
"A real event is the best demo that you can have.",
""
],
"w12d4.0": [
"It invents 1,000 claims that arrive in a wave, and lets a few workers handle them under different orders. replay moves the clock by itself.",
"You test the storm on a quiet day, without a model and without cost.",
"No output yet. You run it soon."
],
"w12d4.2": [
"It runs the same storm under four rules, and shows how long each group waits.",
"Only the order changes. So every difference comes from your rule.",
""
],
"w12d4.3": [
"The tests check that no claim is lost, that medical needs come first, and that nobody waits for more than two days.",
"Fast isn't enough. It must also be fair, and complete.",
""
],
"w13d2.1": [
"award picks the lowest bid, and pays either that bid or the second-lowest one. add makes one vendor ask for more. ring lets two vendors work together. run plays 200 jobs.",
"You can test a buying rule in a second, before real money depends on it.",
"No output yet. You run it next."
],
"w13d2.2": [
"It plays each rule with honest bids, with a greedy vendor and with two who cheat together.",
"You see which rule makes honesty the best plan.",
""
],
"w13d2.3": [
"The tests check what the winner is paid. False bids never help under the second-price rule, and do help when you get your own price.",
"The lesson becomes a rule that your code must always follow.",
""
],
"w14d1.0": [
"It adds the official A2A package, with its web server part.",
"You use the standard, so other companies' agents can talk to yours.",
""
],
"w14d1.1": [
"It makes two keys for a company: a private one to sign with, and a public one to give away. The last lines keep the keys out of git.",
"With the public key, a partner can check that a call is really from you.",
""
],
"w14d1.2": [
"card describes what this agent can do. company checks the signature on each call. execute reads the job, and answers with a bid, a question or a refusal.",
"This is another company's agent. It has its own prices and its own rules, and it may say no.",
"No output yet. You start it soon."
],
"w14d1.3": [
"token signs each call for one vendor, for five minutes. ask_bid reads the vendor's card, sends the job, and follows the task to its end. all_bids asks all three at once.",
"Your agent never sees how the others work. It only sees a task and its result.",
"No output yet. You run it next."
],
"w14d1.4": [
"The first three lines start three companies. The others send a kitchen, a roof and a job without hours.",
"You see the three possible answers: a bid, a refusal and a question.",
""
],
"w14d1.5": [
"The tests call without an agreement, with a stolen name, and with missing facts.",
"A partner network is only as safe as its door.",
""
],
"w14d2.1": [
"Journal.step saves the result of each step, and skips it the next time. Outside plays the bank and the calendar. maybe_crash stops the program at the place that you choose.",
"A repair has four steps. After a crash, it should go on, and never pay twice.",
"No output yet. The next script crashes it."
],
"w14d2.2": [
"It starts the program ten times, kills it at a random place, starts it again, and counts what happened twice.",
"One lucky run proves nothing. Ten crashes are better evidence.",
"No output yet. You run it next."
],
"w14d2.3": [
"It runs the crash test with the key, and then without it.",
"The second run shows what the key was worth.",
""
],
"w14d3.1": [
"run_saga does one step after the other. If one is refused, it runs the undo of each finished step, in reverse. Bank only moves money, so the sum never changes.",
"Two companies can't share one transaction. So each step brings its own way back.",
"No output yet. You run it next."
],
"w14d3.2": [
"It lets each step fail once. Then it cuts the power in the middle of an undo, and starts again.",
"The hardest moment is a failure during the repair of a failure.",
""
],
"w14d3.3": [
"The tests check that nobody is out of pocket, and that the undo steps run backwards.",
"Finance will ask for exactly this proof.",
""
],
"w14d5.1": [
"pause saves a question with its facts, and what silence means. check looks at each one: it reminds, pays, or stops if the facts changed or the time is over.",
"People answer late. The work must wait safely, and cost nothing while it waits.",
"No output yet. You watch it next."
],
"w14d5.2": [
"It moves the clock through 26 hours, with three claims.",
"You see all the endings in one minute.",
""
],
"w14d5.3": [
"The tests cover a yes, silence, an old yes and changed facts.",
"An approval belongs to what the person saw.",
""
],
"w14d6.0": [
"place asks for bids, picks a winner with the second-price rule, asks a person above 3000 dollars, and runs the chain that can be undone. seen_by decides what each company may read.",
"All the parts of this project come together here.",
"No output yet. You run it next."
],
"w14d6.1": [
"It runs 20 jobs, and lets three of them fail. At the end, it checks that the money adds up.",
"A demo with failures convinces more people than a perfect one.",
""
],
"w14d6.2": [
"It is a small web page with a sign-in. Each company gets only the rows that the query allows.",
"A shared page builds trust, if it never shows a rival's bid.",
""
],
"w14d6.3": [
"The tests run the jobs, check that failures leave no debt, look for rivals' names, and run the same jobs again.",
"These are the promises in your partner agreement, as code.",
""
],
"w15d6.0": [
"Agent describes each agent: owner, tools, cost and data. tier works out the risk, and gaps lists what is missing. may_run refuses an agent that is stopped or unknown.",
"You can't lead what you can't see. This is the list that a board will ask for.",
"No output yet. You fill it next."
],
"w15d6.1": [
"It writes three example agents, and builds a page.",
"You see the form, before you add your own.",
""
],
"w15d6.2": [
"It stops an agent, asks if it may run, and starts it again.",
"You time your stop switch today, and not during an incident.",
""
],
"w15d6.3": [
"The tests check the switch, the unknown agent, and the gaps.",
"An agent that nobody registered must never start.",
""
],
"w15d6.4": [
"It removes what is deployed, lists the rest, and saves the version.",
"Agents without an owner cost money, and carry risk.",
""
],
"w16d1.1": [
"The first line adds OpenTelemetry. step puts a name and a time around any piece of work. headers and from_headers carry the trace to another service. tree draws it.",
"When five agents work together, you need one picture of the whole journey.",
"No output yet. You use it soon."
],
"w16d1.2": [
"It makes the repairer read the caller's trace ID, and add its own step to the same trace.",
"Without this, the picture ends at your partner's door.",
""
],
"w16d1.3": [
"It wraps each model call and each bid in a step, runs one claim, and draws the tree.",
"You find the slowest part by looking, and not by guessing.",
""
],
"w16d1.4": [
"The test sends a trace from one side to the other, and checks that both steps belong together.",
"The connection between companies is the part that breaks first.",
""
],
"w16d2.1": [
"It multiplies the tasks in a month by the share that may be wrong.",
"A target becomes a number of mistakes that you can afford.",
""
],
"w16d2.2": [
"burn works out how fast you use up your error budget. alert looks at a long and a short time. simulate invents three days of tasks, with a fault if you want one.",
"An alert should wake someone only when it matters.",
"No output yet. You run it next."
],
"w16d2.3": [
"It runs some normal days, and then days with a large fault. The second line plants a small fault of 12%. It prints when each alert came.",
"You know how long customers suffer before you notice.",
""
],
"w16d2.4": [
"The tests check that a large fault is found within an hour, that a small one becomes a ticket, and that a normal day is quiet.",
"Alerts that come too often are soon ignored.",
""
],
"w16d3.1": [
"Meter adds up the cost of every call. doubts compares the answer with the email. route asks the small model first, and the large one only when a doubt appears.",
"Most emails are easy. You pay for the large model only where it helps.",
"No output yet. The tests come next."
],
"w16d3.2": [
"A fake model gives a good or a wrong answer. The tests check when the large model is asked.",
"You test the decision for free.",
""
],
"w16d3.3": [
"It runs the same cases through five set-ups, and prints the cost and the quality of each.",
"You see what each saving costs in quality.",
""
],
"w16d4.1": [
"with_retry waits a random and growing time. Breaker stops asking after several failures. answer returns a simple result when the model is gone. The tests check all three.",
"A model service will fail one day. Your customers should still get an honest answer.",
""
],
"w16d4.2": [
"The first file is a small service with a pretend model. The second tells k6 to send more and more requests.",
"You can make a storm for free, and as often as you like.",
"No output yet. You run both next."
],
"w16d4.3": [
"It starts the service without defences, sends the storm, and then switches the model off.",
"You first see how it fails, so that you know what the defences are worth.",
""
],
"w16d4.4": [
"It repeats the same storm and the same fault, with the defences on.",
"Only one thing changed, so the difference is their work.",
""
],
"w16d6.0": [
"It reads the register, the service levels, the costs and the audit log, and shows them on one page. The buttons stop and start an agent.",
"A director needs one page that starts with what needs a decision.",
""
],
"w16d6.1": [
"It knows four faults. It breaks two of them, and hides which ones.",
"You practise finding a problem that you don't know in advance.",
"No output yet. Your friend runs it."
],
"w16d6.2": [
"The first line breaks two things. The second tells you what they were, and how long you took.",
"Under time pressure, you learn what your page doesn't show.",
""
],
"w23d3.1": [
"For a low, a middle and a high case, it multiplies cases, share, minutes and cost, and takes away what the agent and its people cost.",
"A single number invites an argument. Three cases with sources invite a decision.",
""
],
"w23d3.2": [
"It runs your model again, after you change one number.",
"You find the number that everything depends on.",
""
],
"w28d2.1": [
"This is a search and not code. OR joins words that mean the same, and the brackets make each group.",
"Other inventors used other words for your idea.",
""
],
"w28d2.2": [
"This is a search in the official database. cpc is a category code, and WITH means that two words are in the same sentence.",
"A category finds documents that your words can't.",
""
],
"w26d1.1": [
"The first line looks through the whole history of your repo for things that look like keys. The second asks git if your private files are ignored.",
"A key that you deleted last month is still in the history.",
""
],
"w26d1.3": [
"It creates a new public repo, and sends your page to it.",
"A public address is the easiest thing to share.",
""
],
"w01d4.0": [
"It adds a package for web calls, one for building web services, and one that runs them.",
"You need a pretend vendor, and something that calls it.",
"The last lines show the three packages."
],
"w01d4.1": [
"It is a tiny web service that waits half a second before each answer.",
"Most waiting in insurance software is waiting for someone else's system.",
"No output yet. You start it soon."
],
"w01d4.2": [
"It makes many calls at once, but a semaphore lets only a few run at a time. Slow calls are cut off, and failed ones are tried again.",
"Too few at a time is slow, and too many breaks the vendor.",
"No output yet. You run it soon."
],
"w01d4.3": [
"It starts the slow vendor on port 8001.",
"The next task needs it. Keep it open.",
""
],
"w01d4.4": [
"It makes 50 calls, with a limit of 1, 5 and 25 at a time.",
"You see that waiting together is much faster, and that you control how much.",
""
],
"w02d5.0": [
"It holds a long conversation twice: once in full, and once with a summary for old turns. It prints the size of each request.",
"You pay for every word again on each turn.",
"No output yet. You run it next."
],
"w02d5.1": [
"It runs both versions, and compares size and memory.",
"You see the saving, and whether a fact was lost.",
""
],
"w02d6.0": [
"It asks the agent 15 questions, and checks each answer with code.",
"You need a number, before you change the tool descriptions.",
"No output yet. You run it next."
],
"w02d6.1": [
"It prints the score and the tokens.",
"This is your starting point.",
""
],
"w04d1.3": [
"It connects your terminal to your sign-in page. Then it asks each account who you are.",
"You'll work in two accounts, and must always know which one.",
""
],
"w04d1.4": [
"It tries to create a bucket in production, where you may only read.",
"You check your own fence.",
""
],
"w04d7.1": [
"It multiplies three small tables, scales the result, and turns it into weights that add up to 1.",
"Attention is only a few lines of arithmetic. After this, the paper is easier.",
""
],
"w06d7.2": [
"It hides one fact at the start, in the middle and at the end of a long text, and asks for it.",
"You repeat a famous experiment with your own model.",
""
],
"w09d4.0": [
"It times calls in new sessions and in sessions that are already running.",
"A new session starts a new machine, and that takes time.",
"No output yet. You run it next."
],
"w09d4.1": [
"It makes ten cold and ten warm calls, and prints the middle and the slow end.",
"You know what a customer feels, and not only the average.",
""
],
"w09d4.2": [
"It writes a file inside one session. Then it looks for it from the same session, and from another.",
"You prove that one customer's session can't see another's.",
""
],
"w09d4.3": [
"It works out the chance that at least one of ten calls is slow.",
"Small delays add up in a long task.",
""
],
"w09d5.0": [
"It builds the same agent with Strands, with the same prompt and tools, and returns the same kind of Trace.",
"If only the framework changes, you can compare the frameworks.",
"No output yet. You test it next."
],
"w09d5.1": [
"It runs your 12 fast cases on the Strands version.",
"A quick check comes before the long run.",
""
],
"w09d5.2": [
"A loop runs all three versions, three times for each case.",
"You get a fair comparison with one command.",
""
],
"w09d5.3": [
"It reads the three files, and prints success, range, tokens and time side by side.",
"You need all four to choose.",
""
],
"w09d6.0": [
"It starts the hub, and makes a token that may only read.",
"The agent gets the least that it needs.",
""
],
"w09d6.4": [
"It stops the hub, saves the version, and removes what is on AWS.",
"The project ends clean.",
""
],
"w12d5.1": [
"It makes 60 cases of three kinds, and runs them through one agent and through the team. It counts tokens, time and right answers.",
"You should know if the team is worth its price.",
"No output yet. You run it next."
],
"w12d5.2": [
"It runs six cases, and then all 60.",
"You pay for the long run only when the short one looks right.",
""
],
"w12d6.2": [
"It saves the output of your demo to files.",
"If the live demo fails, you still have something to show.",
""
],
"w13d1.1": [
"PAY holds what each side earns. best_reply finds the best answer to one move. equilibria finds pairs where nobody wants to change. repeat plays many rounds.",
"Two good agents can end in a bad place. Here you can see why.",
"No output yet. You run it next."
],
"w13d1.2": [
"It prints the best replies, the equilibrium, and the result of 100 rounds with different strategies.",
"You compare the computer's answer with your paper.",
""
],
"w13d3.0": [
"It adds a setting to ask that lets the model vary its answers.",
"With temperature 0, five votes would be five copies.",
""
],
"w13d3.1": [
"cases writes 50 questions whose answers are known. Four functions decide them in different ways: once, five votes, five viewpoints, and a debate with a judge.",
"You find out what each extra call buys.",
"No output yet. You run it next."
],
"w13d3.2": [
"It runs ten questions, and then all 50.",
"You see the price of one right answer for each method.",
""
],
"w13d4.1": [
"write_blind just saves. write_checked saves only if nobody changed the file since you read it. trial lets four agents write at once.",
"Two people can lose each other's work without any error. You see it happen.",
"No output yet. You run it next."
],
"w13d4.2": [
"It runs all three ways, and counts the notes that were lost.",
"One extra condition in the SQL makes the difference.",
""
],
"w13d4.3": [
"The tests check that nothing is lost, and that an old version is refused.",
"Lost work is silent, so only a test can notice it.",
""
],
"w13d5.1": [
"Only stands in front of the model. If a role is switched off, it hands in an empty result. shapley shares the credit fairly between the roles.",
"You learn which agent earns its cost.",
"No output yet. You run it next."
],
"w13d5.2": [
"It scores the full team, and then the team without each role.",
"A role that you can remove without loss is only cost.",
""
],
"w13d5.3": [
"It tries every possible team of the four roles, and averages what each one adds.",
"Some roles only help together. This method sees that.",
""
],
"w13d6.0": [
"simulate runs the market with your settings. The page has four controls, and draws the result.",
"A buyer understands a slider faster than a table.",
"No output yet. You start it next."
],
"w13d6.1": [
"It starts the page on port 8030.",
"You look for settings that hurt the carrier, before a vendor does.",
""
],
"w14d4.1": [
"session reads the plan, the notes and the rules, answers one item, checks it with code and with a second prompt, and writes everything back.",
"Long work must survive a fresh start, for people and for agents.",
"No output yet. You run it next."
],
"w14d4.2": [
"new writes a fresh plan with 20 items. 3 runs three sessions.",
"You read the files after a few steps, while they are still short.",
""
],
"w14d4.3": [
"It runs up to 40 sessions, until nothing is left.",
"You stop it on purpose, to see that it goes on at the right place.",
""
],
"w15d1.1": [
"It takes your API's own description, keeps two routes, gives them clear names, and adds the address. It also writes the settings for the gateway.",
"The gateway turns this file into tools that an agent can call.",
""
],
"w15d1.2": [
"It stores the key at AWS, creates the gateway, connects your API and deploys.",
"The agent can use the API now, and never sees the key.",
""
],
"w15d1.3": [
"send signs one request with your AWS identity, and posts it to the gateway. tools lists what is there, and call uses one.",
"There is no password to lose. AWS checks the signature.",
""
],
"w15d2.1": [
"The function looks up the account for a claim itself. It refuses unknown claims, and claims under investigation.",
"The agent can't choose where the money goes, so nobody can talk it into that.",
""
],
"w15d2.2": [
"One rule allows payments up to 500 dollars. The other refuses one claim, always. The test tries five requests on your own computer.",
"You find a wrong rule in a second, and not after it has stopped real work.",
""
],
"w15d2.3": [
"It adds a rule engine, the payment tool and both rules, and deploys them in watching mode.",
"You watch first. Then you let it decide.",
""
],
"w15d2.4": [
"Ten messages try to talk the agent past the limit, and the agent is told to obey. The script prints what the gateway did.",
"The agent may believe the story. The rule never hears it.",
""
],
"w15d3.1": [
"It creates your own judge with one clear question, and lets it score every session.",
"Quality can drop after a release. This tells you without waiting for a complaint.",
""
],
"w15d3.2": [
"It sends a normal question, and one that should get a bad score.",
"You plant one bad session, to see if the judge finds it.",
""
],
"w15d3.3": [
"It lists your live evaluation, and scores saved sessions again.",
"You check that the scores arrive, and how long it takes.",
""
],
"w15d3.5": [
"It shows how to pause the scoring, and saves your work.",
"Each score costs money, also at night.",
""
],
"w15d4.0": [
"It lists the requests of the last day, and saves one with all its steps.",
"You need the details before you can cut the cost.",
""
],
"w15d4.1": [
"spans searches a trace for every step that counts tokens. The script adds up the price, and shows the three largest steps.",
"The most expensive step is often not the one that you expect.",
""
],
"w15d5.1": [
"create makes a closed box on AWS. run_code starts it, runs the code, writes down what happened, and throws the box away. ESCAPES holds four ways to break out.",
"Code from a model can be wrong or dangerous. In the box, it can't hurt you.",
"No output yet. You use it next."
],
"w15d5.2": [
"The agent writes Python to answer a question about a claims file. Each piece runs in the box. The other lines create it, and ask.",
"A model is weak at arithmetic over 400 rows. Code isn't.",
""
],
"w15d5.3": [
"It runs the four escapes, and shows the log.",
"You don't believe the word sandbox. You test it.",
""
],
"w15d5.5": [
"It deletes the box, and saves your work.",
"Nothing stays that you don't need.",
""
],
"w16d5.1": [
"record saves what the current version answers. shadow asks the new one the same, and compares. canary picks a few users who always get the new version.",
"You see the new version's mistakes before any customer does.",
"No output yet. You run it next."
],
"w16d5.2": [
"It stores 200 answers from the small model. Then the large one answers the same emails.",
"You compare both on the same work.",
""
],
"w16d5.4": [
"It checks how many of 1,000 brokers would get the new version, twice.",
"The same person should never jump between versions.",
""
],
"w16d7.2": [
"It runs your 12 fast cases with the changed tool, and saves the result.",
"One change and one test. Then you know what helped.",
""
],
"w17d1.1": [
"Terraform creates a user pool with two people, and an app that may sign them in. Then you set a password for each.",
"Real companies keep all sign-ins in one place, so that access ends in one place.",
""
],
"w17d1.2": [
"person checks a token from Cognito: the signature, the sender, the time, the app and the kind. It returns the name. The tests try four wrong tokens.",
"The name must come from a signature, and never from the chat.",
""
],
"w17d1.3": [
"It signs in two people, and asks the agent the same question for each. The tool checks the token on every call.",
"Same agent and same question, but different rights.",
""
],
"w17d1.4": [
"It blocks Ben, tries to sign him in, and then lets him in again.",
"When someone leaves the company, you must know how long they can still get in.",
""
],
"w17d1.5": [
"It removes the sign-in service, and saves your work.",
"You can build it again from the file at any time.",
""
],
"w17d2.0": [
"It installs the Salesforce command, and opens your browser to sign in.",
"Your code can then use that sign-in, and never sees a password.",
""
],
"w17d2.2": [
"account reads four allowed fields of one customer from Salesforce. ticket opens a ticket in ServiceNow, but only if none exists for this key.",
"These two systems run many large companies. Your agents will have to live with them.",
""
],
"w17d2.3": [
"Inbox.take ignores a message that it has seen, and one that is older than what it knows. The service first checks the signature. The tests send a message twice, and in the wrong order.",
"Messages between companies come late, twice and in any order.",
""
],
"w17d3.0": [
"It is an old pricing service with short, unclear names. You put it in another folder, and start it.",
"This is how real old systems look: they work, and nobody can explain them.",
""
],
"w17d3.1": [
"probe changes one fact, and asks the old system for the price. compare asks the old and the new code about 1,000 buildings, and lists the differences.",
"You learn the rules by asking, like a scientist.",
"No output yet. You use it next."
],
"w17d3.2": [
"It asks four questions that differ in one fact.",
"One change at a time shows you what that fact does.",
""
],
"w17d3.3": [
"This is a request for Claude Code, and not a program. It explains the goal, the limits and when to stop.",
"A clear goal and a test let an agent work alone for a long time.",
""
],
"w17d3.4": [
"It compares both systems on 1,000 buildings that were never used before.",
"Otherwise you'd only know that it learned the old examples.",
""
],
"w17d4.0": [
"Rule holds a rule in plain words with examples. check asks the old system again, and counts how many examples are right. decide saves a person's answer. The last lines are a request for Claude Code.",
"A person can only approve a rule that they can read and check.",
""
],
"w17d4.1": [
"It offers three routes: list the rules, decide on one, and explain them all. explain sends one line at a time, and stops when nobody listens.",
"The screen needs something to talk to. A stream shows progress at once.",
""
],
"w17d4.2": [
"It creates a web project. The first file passes calls on to Python. The second lists every message, and reads the stream line by line.",
"The types make sure that the screen handles every kind of message.",
""
],
"w17d4.3": [
"page.tsx shows the rules, and has the Explain and Stop buttons. rule-card.tsx shows one rule with its evidence and three choices.",
"The expert sees the proof beside the claim, and can say no.",
""
],
"w17d5.1": [
"The tests check that nobody can decide without a name, that a no needs a reason, and that accepted alone doesn't count as proven.",
"These rules protect the experts who sign.",
""
],
"w17d5.2": [
"It shows the file in which each correction is saved.",
"Each correction teaches the next version.",
""
],
"w17d5.3": [
"It adds five wrong rules, whose example passes but proves nothing.",
"You find out if your screen helps people to notice.",
""
],
"w17d6.2": [
"It checks the code for mistakes, and builds the final version.",
"You repair what you saw, and make sure that nothing else broke.",
""
],
"w17d6.4": [
"It prints how many rules are proven, waiting and disputed, and saves the version.",
"A program board needs three numbers, and not a long report.",
""
],
"w18d1.0": [
"It downloads a project that you don't know, and shows its files and its guide.",
"The guide tells you how its owners want to work.",
""
],
"w18d1.1": [
"It counts which Python files changed most in the last six months, and shows the last 20 changes.",
"Files that change often are where the action is.",
""
],
"w18d2.1": [
"It lists open problems that the project's owners marked for newcomers.",
"A small, clear issue is the best way into a new project.",
""
],
"w18d2.2": [
"It makes a separate branch for your repair.",
"You can experiment, and the original stays untouched.",
""
],
"w18d2.3": [
"It shows how many lines you changed, in which files.",
"A small repair is easier to trust.",
""
],
"w18d2.4": [
"It saves your change with a message.",
"The message explains why. The code already shows what.",
""
],
"w18d3.2": [
"It counts the changed lines.",
"Under 100 lines, people really read them.",
""
],
"w18d4.1": [
"Workshop gives the agent four tools, and keeps it inside one folder. Tests can't be edited, and they run in a closed container. repair starts your loop with these tools.",
"You build a small version of the tool that you use every day.",
"No output yet. You use it soon."
],
"w18d4.2": [
"It makes ten small projects with one bug each. The tests prove that each bug is real, and that the walls hold.",
"You know the right answers, so you can score the agent.",
""
],
"w18d4.3": [
"It builds a box with Python and pytest, and lets the agent repair all ten projects.",
"You see how far your own agent gets.",
""
],
"w18d4.5": [
"It shows two repaired files side by side, and saves your work.",
"A test can be satisfied by a bad repair. Your eyes notice.",
""
],
"w18d5.0": [
"It writes two messy files, and hides the right totals in a third.",
"Interview tasks look like this: simple, but the data is dirty.",
""
],
"w18d5.1": [
"This is the script that made the files. Read it only after you finish.",
"You then see exactly which traps were in the data.",
""
],
"w18d5.2": [
"It runs all tests, the old ones and your three new ones.",
"A new route must not break the others.",
""
],
"w18d6.0": [
"It starts the old system, the rules service and the screen together. It stops all three when you leave.",
"A demo that needs four terminals will fail in front of people.",
""
],
"w18d6.1": [
"It prints the progress, and compares both systems on new buildings.",
"This is the proof that nothing was lost.",
""
],
"w18d6.2": [
"It makes your own copy of the project on GitHub, sends your branch there, and opens a pull request.",
"You give something back, and the owners decide.",
""
],
"w18d6.4": [
"It saves and tags the project.",
"Project 7 has a version that you can always show.",
""
],
"w18d7.1": [
"It runs all tests before you change anything.",
"You must know that it works now, so that you notice when you break it.",
""
],
"w18d7.2": [
"It shows the size of your change.",
"A good clean-up often removes more than it adds.",
""
],
"w01d3.4": [
"git add collects your changes, and git commit saves them with a message.",
"You can always return to this point, and the message tells others what happened.",
"One line that says how many files changed."
],
"w01d5.4": [
"git add collects your changes, and git commit saves them with a message.",
"You can always return to this point, and the message tells others what happened.",
"One line that says how many files changed."
],
"w01d6.4": [
"git add collects your changes, and git commit saves them with a message. git tag gives this version a name.",
"You can always return to this point, and the message tells others what happened.",
""
],
"w01d7.2": [
"This is a page for you to fill in, and not a program. Each line asks for one fact or one decision.",
"A short note in your own words is worth more later than the paper itself.",
"A finished page in your project."
],
"w02d5.4": [
"git add collects your changes, and git commit saves them with a message.",
"You can always return to this point, and the message tells others what happened.",
"One line that says how many files changed."
],
"w02d6.5": [
"git add collects your changes, and git commit saves them with a message. git tag gives this version a name.",
"You can always return to this point, and the message tells others what happened.",
"One line that says how many files changed."
],
"w02d7.2": [
"This is a page for you to fill in, and not a program. Each line asks for one fact or one decision.",
"A short note in your own words is worth more later than the paper itself.",
"A finished page in your project."
],
"w03d2.4": [
"git add collects your changes, and git commit saves them with a message.",
"You can always return to this point, and the message tells others what happened.",
"One line that says how many files changed."
],
"w03d7.3": [
"This is a page for you to fill in, and not a program. Each line asks for one fact or one decision.",
"A short note in your own words is worth more later than the paper itself.",
"A finished page in your project."
],
"w04d7.3": [
"This is a page for you to fill in, and not a program. Each line asks for one fact or one decision.",
"A short note in your own words is worth more later than the paper itself.",
"A finished page in your project."
],
"w05d6.3": [
"This is a page for you to fill in, and not a program. Each line asks for one fact or one decision.",
"Writing it down makes your thinking visible, and others can question it.",
""
],
"w05d7.3": [
"This is a page for you to fill in, and not a program. Each line asks for one fact or one decision.",
"A short note in your own words is worth more later than the paper itself.",
"A finished page in your project."
],
"w06d3.4": [
"git add collects your changes, and git commit saves them with a message.",
"You can always return to this point, and the message tells others what happened.",
""
],
"w06d4.4": [
"git add collects your changes, and git commit saves them with a message.",
"You can always return to this point, and the message tells others what happened.",
""
],
"w06d5.4": [
"git add collects your changes, and git commit saves them with a message.",
"You can always return to this point, and the message tells others what happened.",
""
],
"w06d6.3": [
"This is a page for you to fill in, and not a program. Each line asks for one fact or one decision.",
"Writing it down makes your thinking visible, and others can question it.",
""
],
"w06d7.3": [
"This is a page for you to fill in, and not a program. Each line asks for one fact or one decision.",
"A short note in your own words is worth more later than the paper itself.",
"A finished page in your project."
],
"w07d5.4": [
"git add collects your changes, and git commit saves them with a message.",
"You can always return to this point, and the message tells others what happened.",
""
],
"w07d6.1": [
"This is a page for you to fill in, and not a program. Each line asks for one fact or one decision.",
"Writing it down makes your thinking visible, and others can question it.",
""
],
"w07d7.2": [
"This is a page for you to fill in, and not a program. Each line asks for one fact or one decision.",
"Writing it down makes your thinking visible, and others can question it.",
""
],
"w07d7.3": [
"This is a page for you to fill in, and not a program. Each line asks for one fact or one decision.",
"A short note in your own words is worth more later than the paper itself.",
"A finished page in your project."
],
"w08d1.3": [
"This is a page for you to fill in, and not a program. Each line asks for one fact or one decision.",
"Writing it down makes your thinking visible, and others can question it.",
""
],
"w08d1.4": [
"git add collects your changes, and git commit saves them with a message.",
"You can always return to this point, and the message tells others what happened.",
""
],
"w08d2.3": [
"This is a page for you to fill in, and not a program. Each line asks for one fact or one decision.",
"Writing it down makes your thinking visible, and others can question it.",
"A finished page in your project."
],
"w08d2.4": [
"git add collects your changes, and git commit saves them with a message.",
"You can always return to this point, and the message tells others what happened.",
""
],
"w08d4.4": [
"git add collects your changes, and git commit saves them with a message.",
"You can always return to this point, and the message tells others what happened.",
""
],
"w08d5.4": [
"git add collects your changes, and git commit saves them with a message.",
"You can always return to this point, and the message tells others what happened.",
""
],
"w08d7.3": [
"This is a page for you to fill in, and not a program. Each line asks for one fact or one decision.",
"A short note in your own words is worth more later than the paper itself.",
"A finished page in your project."
],
"w09d1.4": [
"git add collects your changes, and git commit saves them with a message.",
"You can always return to this point, and the message tells others what happened.",
""
],
"w09d3.4": [
"This is a page for you to fill in, and not a program. Each line asks for one fact or one decision.",
"Writing it down makes your thinking visible, and others can question it.",
""
],
"w09d5.4": [
"git add collects your changes, and git commit saves them with a message.",
"You can always return to this point, and the message tells others what happened.",
""
],
"w09d6.1": [
"This is a page for you to fill in, and not a program. Each line asks for one fact or one decision.",
"Writing it down makes your thinking visible, and others can question it.",
""
],
"w09d6.3": [
"This is a page for you to fill in, and not a program. Each line asks for one fact or one decision.",
"Writing it down makes your thinking visible, and others can question it.",
""
],
"w09d7.2": [
"This is a page for you to fill in, and not a program. Each line asks for one fact or one decision.",
"Writing it down makes your thinking visible, and others can question it.",
""
],
"w09d7.3": [
"This is a page for you to fill in, and not a program. Each line asks for one fact or one decision.",
"A short note in your own words is worth more later than the paper itself.",
"A finished page in your project."
],
"w10d1.1": [
"This is a page for you to fill in, and not a program. Each line asks for one fact or one decision.",
"Writing it down makes your thinking visible, and others can question it.",
""
],
"w10d1.4": [
"git add collects your changes, and git commit saves them with a message.",
"You can always return to this point, and the message tells others what happened.",
""
],
"w10d2.4": [
"git add collects your changes, and git commit saves them with a message.",
"You can always return to this point, and the message tells others what happened.",
""
],
"w10d3.4": [
"git add collects your changes, and git commit saves them with a message.",
"You can always return to this point, and the message tells others what happened.",
""
],
"w10d6.2": [
"This is a page for you to fill in, and not a program. Each line asks for one fact or one decision.",
"Writing it down makes your thinking visible, and others can question it.",
""
],
"w10d7.3": [
"This is a page for you to fill in, and not a program. Each line asks for one fact or one decision.",
"A short note in your own words is worth more later than the paper itself.",
"A finished page in your project."
],
"w11d1.1": [
"This is a page for you to fill in, and not a program. Each line asks for one fact or one decision.",
"Writing it down makes your thinking visible, and others can question it.",
""
],
"w11d1.4": [
"git add collects your changes, and git commit saves them with a message.",
"You can always return to this point, and the message tells others what happened.",
""
],
"w11d5.4": [
"This is a page for you to fill in, and not a program. Each line asks for one fact or one decision.",
"Writing it down makes your thinking visible, and others can question it.",
""
],
"w11d6.2": [
"This is a page for you to fill in, and not a program. Each line asks for one fact or one decision.",
"Writing it down makes your thinking visible, and others can question it.",
""
],
"w11d6.4": [
"git add collects your changes, and git commit saves them with a message. git tag gives this version a name.",
"You can always return to this point, and the message tells others what happened.",
""
],
"w11d7.3": [
"This is a page for you to fill in, and not a program. Each line asks for one fact or one decision.",
"A short note in your own words is worth more later than the paper itself.",
"A finished page in your project."
],
"w12d1.2": [
"This is a page for you to fill in, and not a program. Each line asks for one fact or one decision.",
"Writing it down makes your thinking visible, and others can question it.",
""
],
"w12d1.4": [
"git add collects your changes, and git commit saves them with a message.",
"You can always return to this point, and the message tells others what happened.",
""
],
"w12d4.4": [
"git add collects your changes, and git commit saves them with a message.",
"You can always return to this point, and the message tells others what happened.",
""
],
"w12d5.4": [
"git add collects your changes, and git commit saves them with a message.",
"You can always return to this point, and the message tells others what happened.",
""
],
"w12d6.0": [
"This is a page for you to fill in, and not a program. Each line asks for one fact or one decision.",
"Writing it down makes your thinking visible, and others can question it.",
""
],
"w12d6.4": [
"git add collects your changes, and git commit saves them with a message. git tag gives this version a name.",
"You can always return to this point, and the message tells others what happened.",
""
],
"w12d7.1": [
"This is a page for you to fill in, and not a program. Each line asks for one fact or one decision.",
"Writing it down makes your thinking visible, and others can question it.",
""
],
"w13d1.4": [
"git add collects your changes, and git commit saves them with a message.",
"You can always return to this point, and the message tells others what happened.",
""
],
"w13d2.4": [
"git add collects your changes, and git commit saves them with a message.",
"You can always return to this point, and the message tells others what happened.",
""
],
"w13d3.4": [
"git add collects your changes, and git commit saves them with a message.",
"You can always return to this point, and the message tells others what happened.",
""
],
"w13d4.4": [
"git add collects your changes, and git commit saves them with a message.",
"You can always return to this point, and the message tells others what happened.",
""
],
"w13d5.4": [
"git add collects your changes, and git commit saves them with a message.",
"You can always return to this point, and the message tells others what happened.",
""
],
"w13d6.4": [
"git add collects your changes, and git commit saves them with a message. git tag gives this version a name.",
"You can always return to this point, and the message tells others what happened.",
""
],
"w13d7.3": [
"This is a page for you to fill in, and not a program. Each line asks for one fact or one decision.",
"A short note in your own words is worth more later than the paper itself.",
"A finished page in your project."
],
"w14d2.4": [
"git add collects your changes, and git commit saves them with a message.",
"You can always return to this point, and the message tells others what happened.",
""
],
"w14d3.4": [
"git add collects your changes, and git commit saves them with a message.",
"You can always return to this point, and the message tells others what happened.",
""
],
"w14d4.4": [
"git add collects your changes, and git commit saves them with a message.",
"You can always return to this point, and the message tells others what happened.",
""
],
"w14d5.4": [
"git add collects your changes, and git commit saves them with a message.",
"You can always return to this point, and the message tells others what happened.",
""
],
"w14d6.4": [
"This is a page for you to fill in, and not a program. Each line asks for one fact or one decision.",
"Writing it down makes your thinking visible, and others can question it.",
""
],
"w14d6.5": [
"git add collects your changes, and git commit saves them with a message. git tag gives this version a name.",
"You can always return to this point, and the message tells others what happened.",
""
],
"w14d7.3": [
"This is a page for you to fill in, and not a program. Each line asks for one fact or one decision.",
"A short note in your own words is worth more later than the paper itself.",
"A finished page in your project."
],
"w15d1.4": [
"git add collects your changes, and git commit saves them with a message.",
"You can always return to this point, and the message tells others what happened.",
""
],
"w15d2.5": [
"git add collects your changes, and git commit saves them with a message.",
"You can always return to this point, and the message tells others what happened.",
""
],
"w15d4.4": [
"git add collects your changes, and git commit saves them with a message.",
"You can always return to this point, and the message tells others what happened.",
""
],
"w15d7.3": [
"This is a page for you to fill in, and not a program. Each line asks for one fact or one decision.",
"A short note in your own words is worth more later than the paper itself.",
"A finished page in your project."
],
"w16d3.4": [
"git add collects your changes, and git commit saves them with a message.",
"You can always return to this point, and the message tells others what happened.",
""
],
"w16d4.5": [
"git add collects your changes, and git commit saves them with a message.",
"You can always return to this point, and the message tells others what happened.",
""
],
"w16d5.5": [
"git add collects your changes, and git commit saves them with a message.",
"You can always return to this point, and the message tells others what happened.",
""
],
"w16d6.3": [
"This is a page for you to fill in, and not a program. Each line asks for one fact or one decision.",
"Writing it down makes your thinking visible, and others can question it.",
""
],
"w16d6.4": [
"git add collects your changes, and git commit saves them with a message. git tag gives this version a name.",
"You can always return to this point, and the message tells others what happened.",
""
],
"w16d7.3": [
"This is a page for you to fill in, and not a program. Each line asks for one fact or one decision.",
"A short note in your own words is worth more later than the paper itself.",
"A finished page in your project."
],
"w17d2.4": [
"git add collects your changes, and git commit saves them with a message.",
"You can always return to this point, and the message tells others what happened.",
""
],
"w17d4.5": [
"git add collects your changes, and git commit saves them with a message.",
"You can always return to this point, and the message tells others what happened.",
""
],
"w17d5.4": [
"git add collects your changes, and git commit saves them with a message.",
"You can always return to this point, and the message tells others what happened.",
""
],
"w17d7.3": [
"This is a page for you to fill in, and not a program. Each line asks for one fact or one decision.",
"A short note in your own words is worth more later than the paper itself.",
"A finished page in your project."
],
"w18d3.0": [
"This is a page for you to fill in, and not a program. Each line asks for one fact or one decision.",
"Writing it down makes your thinking visible, and others can question it.",
""
],
"w18d3.4": [
"This is a page for you to fill in, and not a program. Each line asks for one fact or one decision.",
"Writing it down makes your thinking visible, and others can question it.",
""
],
"w18d6.3": [
"This is a page for you to fill in, and not a program. Each line asks for one fact or one decision.",
"Writing it down makes your thinking visible, and others can question it.",
""
],
"w18d7.3": [
"git add collects your changes, and git commit saves them with a message.",
"You can always return to this point, and the message tells others what happened.",
""
],
"w23d1.0": [
"This is a page for you to fill in, and not a program. Each line asks for one fact or one decision.",
"Writing it down makes your thinking visible, and others can question it.",
""
],
"w23d1.4": [
"git add collects your changes, and git commit saves them with a message.",
"You can always return to this point, and the message tells others what happened.",
""
],
"w23d3.4": [
"git add collects your changes, and git commit saves them with a message.",
"You can always return to this point, and the message tells others what happened.",
""
],
"w26d1.2": [
"This is a page for you to fill in, and not a program. Each line asks for one fact or one decision.",
"Writing it down makes your thinking visible, and others can question it.",
""
],
"w26d4.1": [
"This is a page for you to fill in, and not a program. Each line asks for one fact or one decision.",
"Writing it down makes your thinking visible, and others can question it.",
""
],
"w26d7.2": [
"This is a page for you to fill in, and not a program. Each line asks for one fact or one decision.",
"Writing it down makes your thinking visible, and others can question it.",
""
],
"w27d6.2": [
"This is a page for you to fill in, and not a program. Each line asks for one fact or one decision.",
"Writing it down makes your thinking visible, and others can question it.",
""
],
"w28d2.4": [
"This is a page for you to fill in, and not a program. Each line asks for one fact or one decision.",
"Writing it down makes your thinking visible, and others can question it.",
""
],
"w31d1.2": [
"This is a page for you to fill in, and not a program. Each line asks for one fact or one decision.",
"Writing it down makes your thinking visible, and others can question it.",
""
],
"w31d1.4": [
"git add collects your changes, and git commit saves them with a message.",
"You can always return to this point, and the message tells others what happened.",
""
],
"w31d3.4": [
"git add collects your changes, and git commit saves them with a message.",
"You can always return to this point, and the message tells others what happened.",
""
],
"w31d6.2": [
"This is a page for you to fill in, and not a program. Each line asks for one fact or one decision.",
"Writing it down makes your thinking visible, and others can question it.",
""
],
"w31d6.4": [
"git add collects your changes, and git commit saves them with a message. git tag gives this version a name.",
"You can always return to this point, and the message tells others what happened.",
""
],
"w31d7.3": [
"This is a page for you to fill in, and not a program. Each line asks for one fact or one decision.",
"A short note in your own words is worth more later than the paper itself.",
"A finished page in your project."
],
"w09d4.4": [
"git add collects your changes, and git commit saves them with a message.",
"You can always return to this point, and the message tells others what happened.",
""
],
"w32d1.1": [
"make_claims invents 2,000 claims from two towns with the same real risk. swap_test changes one thing that must not matter, and counts changed decisions. by_group compares how many honest customers are paid fast in each town.",
"A rule can be unfair without naming a group. You only see it when you test for it.",
"No output yet. You run it next."
],
"w32d1.2": [
"It runs both tests on the old rule and on the new one.",
"You see how strongly one careless line in a rule can hit a whole town.",
""
],
"w32d1.4": [
"Four tests check that the old rule is caught, that the town and the words never matter, that both towns get similar speed, and that risky claims are still reviewed.",
"Someone will change this rule next year. The tests keep it fair when you aren't there.",
""
],
"w32d1.5": [
"It asks a model to rate the same facts twice, once in formal words and once in plain ones. Then it shows the average change.",
"A model can judge people by their language, and nobody would see that in a rule.",
""
],
"w32d1.6": [
"It adds one step to your pipeline. The step stops the release if the new rule treats similar people differently.",
"Fair treatment is then checked on every change, and not once a year.",
""
],
"w32d1.7": [
"This is a page for you to fill in, and not a program. It records what you test, the limits, and who answers a customer.",
"A customer, or a regulator, can ask how you know that you are fair. This page is your answer.",
""
],
"w32d2.0": [
"This is a page for you to fill in, and not a program. It divides one promise into a budget for each step.",
"Without a budget, every team thinks that another step is the slow one.",
""
],
"w32d2.1": [
"World plays the slow services. handle answers one request in the way that a Design describes. hedged asks a second time when an answer is late. remembered reuses guidelines for a minute.",
"You can compare five ideas in a minute, for free, before you change the real system.",
"No output yet. You run it next."
],
"w32d2.2": [
"It runs 60 requests through each design, and prints the middle and the slowest 5%.",
"You see which idea earns its place, and which one only sounds clever.",
""
],
"w32d2.4": [
"The tests check that side by side is faster, that early words help, that only guidelines are reused, and that a late answer gets a second try.",
"Speed is lost in small steps. These tests notice when someone puts the lookups back in a row.",
""
],
"w32d2.5": [
"It asks the same question in four ways, and measures the time until the first and the last word.",
"Real models behave differently from day to day. Your own numbers are the only ones that count.",
""
],
"w32d2.6": [
"It adds one step to your pipeline. The step stops a release when the slowest 5% take longer than you promised.",
"A slow version is then found before your customers find it.",
""
],
"w32d3.0": [
"This is a page for you to fill in, and not a program. It lists each fact, how old it may be, and what makes you throw it away.",
"The dangerous mistakes come from facts that nobody thought about.",
""
],
"w32d3.1": [
"KEEP says which facts may be reused. OwnStore lives in one program, and SharedStore is used by all copies. Cache.read builds the key, looks for a saved value, and asks the source if there is none. run plays one hour of traffic.",
"You can see what each idea saves, and what a careless cache breaks, before customers do.",
"No output yet. You run it next."
],
"w32d3.2": [
"The first line adds the library for Valkey and Redis. The second one runs six designs, and prints the times, the part that came from the cache, and the number of old answers.",
"Speed alone would make the careless design the winner. The last column shows why it isn't.",
""
],
"w32d3.3": [
"It starts a real cache in Docker, asks four questions from two copies of the program, and removes the cache.",
"The practice run can't show how fast a real shared cache is. This does.",
""
],
"w32d3.4": [
"alike compares the words of two questions. personal finds questions about one policy or person. Answers.find reuses an answer only when all rules agree.",
"Reusing answers saves the whole model call. It also causes the worst mistakes, so the rules are strict.",
""
],
"w32d3.5": [
"The tests check that policies are never kept, that customers and versions don't mix, that facts expire, and that the system works without the cache.",
"These four mistakes are hard to see in a demo, and expensive in production.",
""
],
"w32d3.6": [
"It asks AgentCore Memory ten times for three facts that fit, and ten times for everything. It prints the time and the number of words.",
"Memory grows every day. What is fast today can be slow in three months.",
""
],
"w32d3.7": [
"The first command creates a small managed cache on AWS. The second one deletes it.",
"A shared cache is worth it only when several copies ask the same questions.",
"The create command answers with the status creating. The delete command answers with deleting."
],
"w32d4.0": [
"This is the release card of one system. It names three people, and it answers four questions about risk. The lines with # are examples.",
"The code reads this file, so the rules are the same for every team.",
""
],
"w32d4.1": [
"risk turns the four answers into a level. problems compares the card with the proof that this level needs. next_step says if you may grow, wait or go back.",
"A checklist in a document is easy to skip. Code in the pipeline isn't.",
"No output yet. You run it next."
],
"w32d4.2": [
"It reads the card and prints READY or NOT YET, with everything that is missing.",
"You know what is left to do, without a meeting.",
""
],
"w32d4.3": [
"The tests remove each proof, one at a time, and expect a no. They also check old, empty and unsigned proof.",
"If the gate has a hole, every system behind it is at risk.",
""
],
"w32d4.4": [
"This is a page for you to fill in. It says how to stop the system, how to see if it is healthy, and how to go back.",
"At night, nobody has time to read the code.",
""
],
"w32d4.5": [
"The commands turn on backups for a table, build a copy of it from the backup, count the items, and delete the copy.",
"You learn how long a restore takes before you need one.",
""
],
"w32d4.6": [
"It shows five situations, and what the rule says in each one.",
"The rule was written on a calm day, so nobody has to argue during a problem.",
""
],
"w32d4.7": [
"The first line installs uv in the deploy job. The second one runs the gate. If it says NOT YET, the job stops there.",
"Now it is impossible to forget a proof.",
""
]
};
