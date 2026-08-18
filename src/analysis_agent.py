from agents import Agent, function_tool

from database_tools import (
    list_tables,
    get_table_schema,
    execute_readonly_query,
)


def create_analysis_agent(db_path: str) -> tuple[Agent, dict]:

    analysis_state = {
        "sql": None,
        "data": None,
    }

    @function_tool
    def list_database_tables() -> list[str]:
        """
        Return all table names in the currently authorized database.
        """
        return list_tables(db_path)

    @function_tool
    def inspect_table_schema(
        table_name: str,
    ) -> list[dict]:
        """
        Return the schema of a table in the currently authorized database.
        """
        return get_table_schema(
            db_path,
            table_name,
        )

    @function_tool
    def run_readonly_sql(
        query: str,
    ) -> list[dict]:
        """
        Execute a read-only SQL query against the currently authorized database.
        """

        result = execute_readonly_query(
            db_path,
            query,
        )

        data = result.to_dict(
            orient="records"
        )

        analysis_state["sql"] = query
        analysis_state["data"] = data

        return data

    agent = Agent(
        name="Data Analysis Agent",

        model="gpt-5-mini",

        instructions="""
You are a data analysis agent.

Your job is to answer analytical questions using the currently
authorized SQLite database.

When needed:
1. Inspect the available tables and schemas.
2. Write and execute an appropriate read-only SQL query.
3. Explain the result clearly.

Rules:
- Base answers only on data returned by the available tools.
- Never invent tables, columns, values, or results.
- Use SQL for calculations and only read-only queries.
- Preserve the data needed to answer the user's request.
- If the requested information cannot be derived from the database,
  explain that clearly.
- In the final answer, directly and concisely explain the most important
  analytical findings in plain English. Do not describe the analysis
  process, repeat the result table, ask follow-up questions, or discuss
  visualization.

Example:

User:
Compare the distribution of track durations across genres. Show me a box plot.

Good final answer:
"Track duration differs substantially across genres. Most music genres
have typical track lengths of only a few minutes, while Comedy, Drama,
and TV Shows contain much longer content. Drama and TV Shows have the
largest typical durations and stand out clearly from the music-focused
genres."
""",

        tools=[
            list_database_tables,
            inspect_table_schema,
            run_readonly_sql,
        ],
    )

    return agent, analysis_state