import sqlite3
import pandas as pd

# List all tables in the database
def list_tables(db_path: str) -> list[str]:
    connection = sqlite3.connect(db_path)
    cursor = connection.cursor()

    cursor.execute("""
        SELECT name
        FROM sqlite_master
        WHERE type = 'table'
        ORDER BY name
    """)

    tables = [row[0] for row in cursor.fetchall()]

    connection.close()

    return tables

# Get the schema of a specific table
def get_table_schema(db_path: str, table_name: str) -> list[dict]:
    connection = sqlite3.connect(db_path)
    cursor = connection.cursor()

    cursor.execute(f"PRAGMA table_info({table_name})")

    columns = cursor.fetchall()

    connection.close()

    return [
        {
            "name": column[1],
            "type": column[2],
            "nullable": not bool(column[3]),
            "primary_key": bool(column[5]),
        }
        for column in columns
    ]

# Execute a read-only SQL query and return the result as a pandas DataFrame
def execute_readonly_query(db_path: str, query: str) -> pd.DataFrame:
    cleaned_query = query.strip()

    if not cleaned_query:
        raise ValueError("Query cannot be empty.")

    first_keyword = cleaned_query.split()[0].upper()
    # Ensure that the query is read-only (SELECT or WITH)
    if first_keyword not in {"SELECT", "WITH"}:
        raise PermissionError(
            "Only read-only SELECT or WITH queries are allowed."
        )
    # Connect to the SQLite database in read-only mode
    connection = sqlite3.connect(
        f"file:{db_path}?mode=ro",
        uri=True
    )

    try:
        result = pd.read_sql_query(cleaned_query, connection)
        return result
    finally:
        connection.close()