# NL→SQL Data Analysis Bot

**GitHub:** [github.com/brianalpaca/nl-sql-bot](https://github.com/brianalpaca/nl-sql-bot)

Ask a business question in plain English, get a SQL query + interactive chart. Powered by Claude for translation, DuckDB for fast local analytics, and Streamlit for the UI.

## Demo

```
You:   "What is total revenue by product category?"

Bot:   SELECT category, SUM(revenue) AS total_revenue
       FROM sales
       GROUP BY category
       ORDER BY total_revenue DESC

       → Bar chart rendered automatically
```

## Architecture

```
User question (English)
        │
        ▼
Claude (claude-sonnet-4-6)
  - Receives DB schema
  - Returns { sql, explanation }
  - Safety: only SELECT allowed
        │
        ▼
DuckDB (local, in-process)
  - Executes SQL
  - Returns Pandas DataFrame
        │
        ▼
Streamlit + Plotly
  - Displays results table
  - Auto-selects chart type (bar/line/scatter)
```

## Dataset (included — no setup needed)

| Table | Rows | Description |
|---|---|---|
| `sales` | 20 | Sales transactions by date, product, region |
| `customers` | 5 | Customer profiles with tier and region |
| `products` | 8 | Product catalog with cost and price |

## Setup

```bash
pip install -r requirements.txt
export ANTHROPIC_API_KEY=your_key_here
```

## Run

```bash
streamlit run src/app.py
# Opens at http://localhost:8501
```

## Sample Questions to Try

- What is total revenue by category?
- Show me monthly revenue trends in 2024
- Which region has the highest average order value?
- Top 3 products by total units sold
- What percentage of revenue comes from Electronics?
- Compare revenue in Q1 vs Q2 2024

## Key Design Choices

| Choice | Why |
|---|---|
| DuckDB (not SQLite) | Columnar, fast for analytics, excellent Pandas integration, no server needed |
| Schema in system prompt | Model needs exact column names — grounding prevents hallucinated columns |
| SELECT-only enforcement | Safety gate before any user-supplied SQL touches the DB |
| JSON output format | Structured extraction — parse SQL and explanation separately without regex hacks |
| Auto chart selection | ≤10 rows → bar chart; >10 rows → line chart; shows awareness of data shape |

## Interview Talking Points

- How NL→SQL works: schema context + structured output → validated execution
- Why DuckDB beats SQLite for analytics: columnar storage, vectorized execution, 10-100x faster on aggregations
- Safety model: why you never exec raw LLM output — always validate (SELECT-only gate, parameterized where possible)
- How you'd scale: swap DuckDB for BigQuery/Snowflake, add caching layer for repeated queries, add query history, add RBAC so users can only query their own data
- Extension: add chart-type selection, export to CSV, natural language follow-up ("now filter by West region")
