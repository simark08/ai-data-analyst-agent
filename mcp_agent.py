import asyncio
import os
import sys

from dotenv import load_dotenv
from google import genai
from google.genai import types
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

load_dotenv()

client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))

INSTRUCTIONS = """You are an IPL data analyst.
First look at the database schema using the tools, then run one read-only
SQL query to answer the question. Include numbers next to names.
Reply with a short answer in plain English."""


async def ask_with_mcp(question):
    params = StdioServerParameters(command=sys.executable, args=["mcp_server.py"])
    async with stdio_client(params) as (read, write):
        async with ClientSession(read, write) as session:
            await session.initialize()
            response = await client.aio.models.generate_content(
                model=os.getenv("GEMINI_MODEL"),
                contents=question,
                config=types.GenerateContentConfig(
                    system_instruction=INSTRUCTIONS,
                    tools=[session],
                ),
            )
            return response.text


if __name__ == "__main__":
    for q in [
        "Which team has won the most IPL matches?",
        "Who has scored the most runs in IPL history?",
    ]:
        print("\nQuestion:", q)
        print("Answer:", asyncio.run(ask_with_mcp(q)))