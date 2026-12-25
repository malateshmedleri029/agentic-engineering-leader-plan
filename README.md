# Agentic engineering leader plan

## [Open the live plan](https://malateshmedleri029.github.io/agentic-engineering-leader-plan/)

https://malateshmedleri029.github.io/agentic-engineering-leader-plan/

A 3-month daily planner for engineering directors who want to lead agentic AI work and still build it. Each day covers one enterprise problem four ways: the problem, the theory, a guided AWS lab and a leadership point.

The 3-month path has 91 lessons. The full course has 219, with nine projects across insurance underwriting and claims, and four weeks on software patents. A separate one-week security track builds guardrails outside the agent.

## Files

- `index.html`: the page
- `style.css`, `fonts/`: the design. Fonts are Figtree and JetBrains Mono (SIL Open Font License)
- `art.js`: cover art, drawn in code
- `app.js`: menu, screens and progress
- `claude.js`: what you finish, what Claude Code can add and what to keep, for each week
- `who.js`: the owner of every lab task: you, Claude Code or together
- `plan.js`: weeks, labs and links
- `lectures.js`: theory notes, exam questions and weekly leadership themes
- `daily.js`: projects, daily problems and leadership points
- `labs1.js`: guided labs with code and commands for weeks 1 to 4
- `labs2.js`: guided labs with code and commands for weeks 5 and 6
- `labs3.js`: guided labs with code and commands for weeks 7 to 9
- `labs4.js`: guided labs with code and commands for weeks 10 to 12
- `why.js`: why each tool and pattern was chosen, and when to switch
- `labs5.js`: guided labs with code for weeks 13 to 18, and for the last lessons of the 3-month path
- `path.js`: the order of the 3-month path
- `fetch_news.py`: reads public feeds once a day and writes `news.json` (run by GitHub Actions)
- `security.js`: the security track, with guided labs
- `covers.js`: the picture and colour of each lesson
- `icons.js`: interface icons (Lucide, ISC license)
- `guides.js`: step-by-step guides for weeks 13 to 30
- `try.js`: the first agent
- `fair.js`: the lesson on fair treatment
- `finished-code/`: the code of the labs, for comparison
- `shared.js`: who is responsible for what: the person, the AI agent, code or AWS
- `newsmap.js`: which news belongs to the course, and to which lesson
- `stamp.py`: run it before each push, so that browsers load the new files
- `overview.js`: for each project, the problem across companies, our goal and how we solve it, with sources
- `extras.js`: computer set-up, common fixes, weekly pictures and key words
- `updates.json`: field updates and corrections to single days

There is no build step. To run it locally, use `python3 -m http.server` and open `http://localhost:8000`.

Progress and notes stay in your browser. They are not sent anywhere. The patent material is education, not legal advice.
