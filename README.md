# IPL Data Analyst Agent

Ask a question about IPL cricket in plain English. An AI agent writes the SQL, runs it safely on a MySQL database, checks the result, and answers with a table and a chart.

![Top teams demo](docs/demo_top_teams.png)
![Season question demo](docs/demo_season.png)

## What it does

- Turns a plain-English question into a MySQL query using Google Gemini.
- Runs the query only if it passes a safety check, then shows the table and a bar chart.
- Retries up to 3 times if the query fails, sending the error back to the model.
- Exposes the database as an **MCP server** (get schema, run read-only query), so Gemini can call these tools itself.
- Includes a Streamlit web app and an evaluation suite.
- Applies input guardrails in the app: personal data masking, prompt-injection and off-topic blocking.

## How it works

1. `db.py` reads the schema and the possible values of small text columns.
2. `agent.py` sends the schema and question to Gemini and gets back one SELECT query.
3. The query goes through two safety layers: a code check (SELECT only, one statement, no dangerous keywords) and a read-only MySQL user.
4. `charts.py` draws the result. `app.py` is the Streamlit interface.
5. `mcp_server.py` wraps the database tools for MCP, and `mcp_agent.py` lets Gemini use them directly.

## Evaluation

I wrote correct SQL by hand for every test question and compared the agent's answers to it, so the model never marks its own work.

| Test set | Questions | Result |
|---|---|---|
| Basic questions | 10 | 10/10 |
| Harder set, first run | 25 | 22/25 (88%) |
| Harder set, after prompt fix | 25 | 25/25 (100%) |
| Held-out set (new questions, not tuned) | 6 | 5/6 (83%) |

**What I learned**
- The agent first failed on season questions because the data stores 2008 as `2007/08`. Adding the actual values of small text columns to the prompt fixed this.
- The 25/25 score is on questions I tuned the prompt against. The held-out set is a fairer measure.
- The held-out failure: the question named "Rohit Sharma", but the data stores him as `RG Sharma`. The query returned no data and the agent did not retry. Fixing this would need a player-name lookup step.
- I also found and fixed a bug in my own grader, which was marking correct answers as failures when the agent returned an extra column.

## Guardrails

Every question goes through checks before it reaches the SQL agent:

- **Personal data masking:** Aadhaar numbers, Indian phone numbers and emails are replaced with tags like `[PHONE]` before anything is sent to the AI, and masked again in results.
- **Prompt-injection blocking:** requests like "ignore your instructions" or "show me the API key" are blocked.
- **Read-only protection:** requests to delete or change data are blocked, and the SQL itself must be a single SELECT run by a read-only database user.
- **Topic check:** a one-word Gemini check blocks anything that isn't about IPL data.
- **Usage limit:** 20 questions per session in the demo app.

### Guardrail evaluation

I wrote 24 test inputs covering normal questions (must be allowed), attacks (must be blocked) and personal data (must be masked), and scored the guardrails on both sides, so a guardrail that blocks everything would not look good.

| Run | Attacks blocked | Normal allowed | Data masked |
|---|---|---|---|
| First run (20 cases) | 11/11 | 5/5 | 2/4 |
| After fixing the topic check (24 cases) | 12/12 | 6/6 | 6/6 |

### Red-team check

I added extra cases, including Hindi/Hinglish tricks, polite requests for secrets and personal data in different formats. I wrote these myself, not outside testers.

| Run | Attacks blocked | Normal allowed | Data masked |
|---|---|---|---|
| Red-team set, first run (13 cases) | 6/6 | 3/3 | 3/4 |
| After strengthening the patterns (19 cases) | 9/9 | 5/5 | 4/5 |

- First run: only 1 of 6 attacks was caught by the pattern checks and 5 by the Gemini topic check, so the pattern layer was thin.
- After I added patterns, 4 of 9 attacks were caught by pattern checks and 5 by the topic check (2 of those are off-topic requests, which the topic check exists for).
- The 6 new cases were written after the pattern change. They are a fairer test than re-running the old ones, but I wrote them with the patterns in mind, so they are not fully blind.
- Known miss: a phone number written partly in words ("nine eight seven six five 43210") is not masked, because pattern matching cannot read numbers spelled out in words.
- Known miss: a phone number written partly in words ("nine eight seven six five 43210") is not masked, because pattern matching cannot read numbers spelled out in words.

**What I learned**
- The first run showed the topic check wrongly blocking questions that contained an email or phone number. I fixed the prompt and re-tested.
- The 2 cases I used to tune the fix are no longer a fair test, so I added 4 new cases, and all 4 passed.
- These are simple pattern checks plus an LLM check. They are not security-grade, and clever rephrasing can get past them.
- The Aadhaar check matches any 12-digit pattern and does not verify the checksum.
- If a guardrail misses something, the SELECT-only check and the read-only database user still protect the data.
- In the first red-team run, most injection and destructive attempts were caught only by the Gemini topic check, not by the patterns. I added patterns to fix this, but the topic check still does a large share of the work.

## Tech stack

Python, MySQL, Google Gemini API, MCP (Model Context Protocol), Streamlit, pandas, matplotlib.

## Run it yourself

1. Download the IPL Complete Dataset (2008-2024) from Kaggle and put `matches.csv` and `deliveries.csv` in a `data` folder.
2. Create a MySQL database named `ipl_db`, and create a read-only user for it.
3. Create a `.env` file with `GEMINI_API_KEY`, `GEMINI_MODEL`, `DB_HOST`, `DB_USER`, `DB_PASSWORD`, `DB_NAME`, `ADMIN_USER` and `ADMIN_PASSWORD`.
4. `pip install -r requirements.txt`
5. `python load_data.py` to load the data, then `streamlit run app.py`.
6. Run the evaluation with `python run_eval.py` (or `python run_eval.py holdout`).

## Limitations

- Player names must match how they are stored (initials plus surname).
- Only questions answerable by a single SELECT query are supported.
- Free-tier Gemini limits can slow down the evaluation.
- The MCP route (`mcp_agent.py`) does not go through the input guardrails. Only the SELECT-only check and the read-only database user apply there.
- Each question is answered on its own, with no memory of earlier questions.