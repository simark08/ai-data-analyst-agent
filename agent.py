import os

from dotenv import load_dotenv
from google import genai

from db import get_schema, run_query

load_dotenv()

client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))


def question_to_sql(question):
    schema = get_schema()
    prompt = f"""You are an expert MySQL analyst.
Here is the database schema:
{schema}

Rules:
- Write ONE MySQL SELECT query that answers the question.
- Use only the table and column names shown in the schema.
- When ranking or counting, include the number (count, sum) as a column
  next to the name, so the answer is clear.
- Return only the SQL. No explanation and no markdown.

Question: {question}"""

    response = client.models.generate_content(
        model=os.getenv("GEMINI_MODEL"),
        contents=prompt,
    )
    return response.text.replace("```sql", "").replace("```", "").strip()


def ask(question):
    print("\nQuestion:", question)
    sql = question_to_sql(question)
    print("SQL:", sql)
    try:
        result = run_query(sql)
        print(result.to_string(index=False))
    except Exception as error:
        print("Could not run this query:", error)


if __name__ == "__main__":
    ask("Which team has won the most matches?")
    ask("Who has scored the most runs in total?")
    ask("Which venue has hosted the most matches?")