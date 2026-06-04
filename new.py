import streamlit as st
import ollama
import mysql.connector
import pandas as pd

# ---------------- DATABASE CONNECTION ----------------
def get_connection():
    return mysql.connector.connect(
        host="localhost",
        user="root",
        password="YOUR_PASSWORD",
        database="ai_sql_db"
    )

# ---------------- FETCH SCHEMA ----------------
def get_tables(cursor):
    cursor.execute("SHOW TABLES;")
    return [table[0] for table in cursor.fetchall()]

def get_columns(cursor, table_name):
    cursor.execute(f"DESCRIBE {table_name};")
    return [col[0] for col in cursor.fetchall()]

# ---------------- INIT DB ----------------
def init_db():
    conn = get_connection()
    cursor = conn.cursor()
    return conn, cursor

# ---------------- PAGE CONFIG ----------------
st.set_page_config(
    page_title="AI SQL Generator",
    page_icon="🤖",
    layout="wide"
)

# ---------------- TITLE ----------------
st.title("🤖 AI SQL Generator")
st.markdown("Convert natural language into SQL queries and execute them instantly.")

# ---------------- LOAD SCHEMA ----------------
try:
    conn, cursor = init_db()

    tables = get_tables(cursor)

    schema_text = ""

    for table in tables:
        columns = get_columns(cursor, table)

        schema_text += f"\n📁 {table}\n"
        for col in columns:
            schema_text += f"   ├─ {col}\n"

    st.sidebar.header("📊 Database Schema")

    if schema_text:
        st.sidebar.code(schema_text)
    else:
        st.sidebar.info("No tables found.")

except Exception as e:
    st.sidebar.error(f"Database Error: {e}")

# ---------------- USER INPUT ----------------
st.subheader("💬 Ask Your Question")

user_input = st.text_input(
    "",
    placeholder="Example: Show employees with salary greater than 50000"
)

run = st.button("🚀 Generate & Run SQL")

# ---------------- SQL GENERATOR ----------------
def generate_sql(prompt, schema):

    response = ollama.chat(
        model="llama3",
        messages=[
            {
                "role": "system",
                "content": f"""
You are an expert MySQL SQL Generator.

Database Schema:
{schema}

Rules:
1. Use only tables and columns from schema.
2. Never invent table names.
3. Never invent column names.
4. Return ONLY SQL query.
5. No markdown.
6. No explanation.
7. Only SELECT queries.
8. Never generate DROP, DELETE, UPDATE, ALTER, TRUNCATE.
9. Always end query with semicolon.
"""
            },
            {
                "role": "user",
                "content": prompt
            }
        ]
    )

    return response["message"]["content"]

# ---------------- SQL EXPLANATION ----------------
def explain_query(sql_query):

    response = ollama.chat(
        model="llama3",
        messages=[
            {
                "role": "system",
                "content": """
Explain SQL queries in very simple English.

Rules:
1. Maximum 2-3 lines.
2. Easy language.
3. Do not explain SQL keywords individually.
"""
            },
            {
                "role": "user",
                "content": sql_query
            }
        ]
    )

    return response["message"]["content"]

# ---------------- MAIN LOGIC ----------------
if run:

    if not user_input:
        st.warning("Please enter a question.")
    else:

        try:

            conn, cursor = init_db()

            tables = get_tables(cursor)

            schema_for_ai = ""

            for table in tables:
                cols = get_columns(cursor, table)

                schema_for_ai += (
                    f"\nTable: {table}\n"
                    f"Columns: {', '.join(cols)}\n"
                )

            # Generate SQL
            with st.spinner("Generating SQL..."):
                sql_query = generate_sql(
                    user_input,
                    schema_for_ai
                )

            st.subheader("🧠 Generated SQL")
            st.code(sql_query, language="sql")

            # Generate Explanation
            with st.spinner("Generating Explanation..."):
                explanation = explain_query(sql_query)

            st.subheader("📖 Query Explanation")
            st.info(explanation)

            query_lower = sql_query.lower()

            blocked = [
                "drop",
                "delete",
                "truncate",
                "alter",
                "update"
            ]

            if any(word in query_lower for word in blocked):
                st.error("❌ Dangerous query blocked!")

            else:

                with st.spinner("Executing Query..."):

                    cursor.execute(sql_query)

                    if query_lower.strip().startswith("select"):

                        result = cursor.fetchall()

                        if cursor.description:

                            columns = [
                                desc[0]
                                for desc in cursor.description
                            ]

                            df = pd.DataFrame(
                                result,
                                columns=columns
                            )

                            st.subheader("📊 Query Results")

                            st.success(
                                f"✅ Query executed successfully! ({len(df)} rows returned)"
                            )

                            st.dataframe(
                                df,
                                use_container_width=True
                            )

                        else:
                            st.warning("No data found.")

            cursor.close()
            conn.close()

        except Exception as e:
            st.error(f"❌ Error: {e}")
