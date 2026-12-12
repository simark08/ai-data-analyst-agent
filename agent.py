import os
from guardrails import check_question, mask_dataframe

from dotenv import load_dotenv
from google import genai

from db import get_schema_with_values, run_query
from charts import make_chart

load_dotenv()

client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))
SCHEMA = get_schema_with_values()


def clean_sql(text):
    return text.replace("```sql", "").replace("```", "").strip()


def question_to_sql(question, failed_sql=None, error=None):
    prompt = f"""You are an expert MySQL analyst.
Here is the database schema:
{SCHEMA}

Rules:
- Write ONE MySQL SELECT query that answers the question.
- Use only the table and column names shown in the schema.
- Text columns list their possible values. Use those values exactly as written. If the question uses a different format (for example a year), map it to the closest listed value.
- In the deliveries table, over_number starts at 0 (the first over is 0).
- When ranking or counting, include the number (count, sum) as a column
  next to the name, so the answer is clear.
- Return only the SQL. No explanation and no markdown.

Question: {question}"""

    if failed_sql:
        prompt += f"""

Your previous query failed.
Previous query: {failed_sql}
Error: {error}
Write a corrected query."""

    response = client.models.generate_content(
        model=os.getenv("GEMINI_MODEL"),
        contents=prompt,
    )
    return clean_sql(response.text)


def ask(question, max_tries=3):
    print("\nQuestion:", question)
    failed_sql, error = None, None
    for attempt in range(1, max_tries + 1):
        sql = question_to_sql(question, failed_sql, error)
        print(f"SQL (attempt {attempt}):", sql)
        try:
            result = run_query(sql)
            print(result.to_string(index=False))
            return sql, result
        except Exception as e:
            failed_sql, error = sql, str(e)
            print("Failed:", error)
    print(f"Could not answer after {max_tries} tries.")
    return None, None

def ask_safe(question):
    check = check_question(question)
    response = {
        "status": "ok",
        "reason": check["reason"],
        "question": check["clean_question"],
        "pii_found": check["pii_found"],
        "sql": None,
        "result": None,
    }
    if not check["allowed"]:
        response["status"] = "blocked"
        return response

    sql, result = ask(check["clean_question"])
    if result is None:
        response["status"] = "failed"
        return response

    response["sql"] = sql
    response["result"] = mask_dataframe(result)
    return response

if __name__ == "__main__":
    questions = [
        "Which are the top 5 teams by number of matches won?",
        "Who are the top 10 run scorers of all time?",
        "How many matches were played in each season?",
    ]
    for i, q in enumerate(questions, start=1):
        sql, result = ask(q)
        path = make_chart(result, q, f"chart_{i}.png")
        if path:
            print("Chart saved:", path)