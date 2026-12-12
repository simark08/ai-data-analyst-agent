# IPL Data Analyst Agent

Ask a question about IPL cricket in plain English. An AI agent writes the SQL, runs it safely on a MySQL database, checks the result, and answers with a table and a chart.

![Top teams demo](docs/demo_top_teams.png)

[Optional: link to demo video]

## What it does

- Turns a plain-English question into a MySQL query using Google Gemini.
- Runs the query only if it passes a safety check, then shows the table and a bar chart.
- Retries up to 3 times if the query fails, sending the error back to the model.
- Exposes the database as an **MCP server** (get schema, run read-only query), so Gemini can call these tools itself.
- Includes a Streamlit web app and an evaluation suite.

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