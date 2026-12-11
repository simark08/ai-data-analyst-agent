import os

from dotenv import load_dotenv
from google import genai

from db import get_schema

load_dotenv()

client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))


def question_to_sql(question):
    schema = get_schema()
    prompt = f"""You are an expert MySQL analyst.
Here is the database schema:
{schema}

Write ONE MySQL SELECT query that answers the question below.
Return only the SQL. No explanation and no markdown.

Question: {question}"""

    response = client.models.generate_content(
        model=os.getenv("GEMINI_MODEL"),
        contents=prompt,
    )
    sql = response.text.replace("```sql", "").replace("```", "").strip()
    return sql


if __name__ == "__main__":
    questions = [
        "Which team has won the most matches?",
        "Who has scored the most runs in total?",
    ]
    for q in questions:
        print("\nQuestion:", q)
        print(question_to_sql(q))