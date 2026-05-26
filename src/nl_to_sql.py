"""
Natural language → SQL via Claude. Returns validated SQL + explanation.
"""
import re
import anthropic
from .database import get_schema

client = anthropic.Anthropic()
MODEL = "claude-sonnet-4-6"

SYSTEM_PROMPT = """You are a SQL expert. Convert natural language questions to DuckDB SQL.

Rules:
- Return ONLY a JSON object with exactly two keys: "sql" and "explanation"
- "sql": valid DuckDB SQL query (SELECT only — no INSERT/UPDATE/DELETE/DROP)
- "explanation": one sentence describing what the query does
- Use the exact table/column names from the schema
- Prefer readable column aliases
- For date math use DuckDB syntax: DATE_TRUNC, DATEDIFF, interval '1 month'

Example output:
{"sql": "SELECT region, SUM(revenue) AS total_revenue FROM sales GROUP BY region ORDER BY total_revenue DESC", "explanation": "Total revenue by region, highest first."}"""


def natural_language_to_sql(question: str) -> dict:
    schema = get_schema()
    user_prompt = f"Schema:\n{schema}\n\nQuestion: {question}"

    response = client.messages.create(
        model=MODEL,
        max_tokens=1024,
        system=SYSTEM_PROMPT,
        messages=[{"role": "user", "content": user_prompt}],
    )

    raw = response.content[0].text.strip()

    # Parse JSON — Claude reliably returns it but strip markdown fences if present
    json_match = re.search(r"\{.*\}", raw, re.DOTALL)
    if not json_match:
        raise ValueError(f"Model did not return JSON. Raw output:\n{raw}")

    import json
    parsed = json.loads(json_match.group())

    # Safety: reject non-SELECT queries
    sql = parsed.get("sql", "").strip()
    first_word = sql.split()[0].upper() if sql else ""
    if first_word != "SELECT":
        raise ValueError(f"Only SELECT queries allowed. Got: {first_word}")

    return {
        "sql": sql,
        "explanation": parsed.get("explanation", ""),
        "tokens_used": response.usage.input_tokens + response.usage.output_tokens,
    }
