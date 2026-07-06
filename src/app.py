"""
Streamlit UI: type a question, get a chart.
"""
import streamlit as st
import pandas as pd
import plotly.express as px

from .database import seed_sample_data, run_query, get_schema
from .nl_to_sql import natural_language_to_sql


@st.cache_resource
def _init_db():
    seed_sample_data()

_init_db()

st.set_page_config(page_title="NL→SQL Data Bot", page_icon="🔍", layout="wide")
st.title("NL→SQL Data Analysis Bot")
st.caption("Ask a question in plain English. Get SQL + a chart.")

# Sidebar: schema viewer
with st.sidebar:
    st.header("Database Schema")
    st.code(get_schema(), language="sql")
    st.markdown("---")
    st.markdown("**Sample questions:**")
    st.markdown("- What is total revenue by category?")
    st.markdown("- Show me monthly revenue trends")
    st.markdown("- Which region has the most sales?")
    st.markdown("- Top 3 products by revenue")
    st.markdown("- Average order value by region")

# Main input
question = st.text_input(
    "Your question:",
    placeholder="e.g. What is total revenue by product category?",
)

if question:
    with st.spinner("Translating to SQL..."):
        try:
            result = natural_language_to_sql(question)
        except Exception as e:
            st.error(f"SQL generation failed: {e}")
            st.stop()

    st.subheader("Generated SQL")
    st.code(result["sql"], language="sql")
    st.caption(f"Explanation: {result['explanation']}")
    st.caption(f"Tokens used: {result['tokens_used']}")

    with st.spinner("Running query..."):
        try:
            df = run_query(result["sql"])
        except Exception as e:
            st.error(f"Query execution failed: {e}")
            st.stop()

    if df.empty:
        st.info("Query returned no results.")
    else:
        col1, col2 = st.columns([1, 1])

        with col1:
            st.subheader("Results")
            st.dataframe(df, use_container_width=True)

        with col2:
            st.subheader("Chart")
            numeric_cols = df.select_dtypes(include="number").columns.tolist()
            non_numeric_cols = df.select_dtypes(exclude="number").columns.tolist()

            if numeric_cols and non_numeric_cols:
                x_col = non_numeric_cols[0]
                y_col = numeric_cols[0]
                # Pick chart type based on data shape
                if len(df) <= 10:
                    fig = px.bar(df, x=x_col, y=y_col, title=f"{y_col} by {x_col}")
                else:
                    fig = px.line(df, x=x_col, y=y_col, title=f"{y_col} over {x_col}")
                st.plotly_chart(fig, use_container_width=True)
            elif len(numeric_cols) >= 2:
                fig = px.scatter(df, x=numeric_cols[0], y=numeric_cols[1])
                st.plotly_chart(fig, use_container_width=True)
            else:
                st.info("Auto-chart not available for this result shape. See table.")
