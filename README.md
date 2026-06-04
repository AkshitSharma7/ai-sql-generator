# AI SQL Generator

An AI-powered SQL Query Generator built using Streamlit, Ollama (Llama 3), and MySQL.

## Features

- Convert English questions into SQL queries
- Automatic SQL generation using Llama 3
- Query explanation
- Execute queries on MySQL database
- Display results in tabular format
- Database schema viewer

## Tech Stack

- Python
- Streamlit
- Ollama (Llama 3)
- MySQL
- Pandas

## Example Queries

- Show all employees
- Count total employees
- Show employees with salary greater than 50000
- Show average salary by department

## Run Locally

Install dependencies:

```bash
## Configuration

Before running the project, update the MySQL credentials in the code according to your local setup.

Example:

```python
host="localhost"
user="root"
password="YOUR_PASSWORD"
database="ai_sql_db"
```

pip install -r requirements.txt
