# Data Analysis & Visualization Agent

A multi-agent data analysis system that allows users to query relational databases using natural language, automatically perform SQL-based analysis, and generate appropriate interactive visualizations.

The system coordinates specialized LLM agents for data analysis and visualization while providing database access control and a Streamlit-based user interface.

## Overview

Instead of requiring users to write SQL manually, the application accepts natural-language questions such as:

> Which five artists generated the highest revenue?

The system then:

1. Interprets the user's analytical request.
2. Inspects the available database schema.
3. Generates and executes read-only SQL.
4. Returns structured analysis results.
5. Determines whether a visualization is appropriate.
6. Generates and renders an interactive Plotly chart.
7. Presents the analysis, visualization, and SQL through the Streamlit interface.

## Architecture

```text
                    ┌──────────────────┐
                    │       User       │
                    └────────┬─────────┘
                             │
                             ▼
                    ┌──────────────────┐
                    │   Orchestrator   │
                    └───────┬──────────┘
                            │
              ┌─────────────┴─────────────┐
              ▼                           ▼
     ┌─────────────────┐        ┌─────────────────────┐
     │ Analysis Agent  │        │ Visualization Agent │
     └────────┬────────┘        └──────────┬──────────┘
              │                            │
              ▼                            ▼
        ┌──────────┐                ┌──────────────┐
        │ Database │                │   Renderer   │
        └──────────┘                └──────┬───────┘
                                          │
                                          ▼
                                  ┌────────────────┐
                                  │  Final Result  │
                                  └────────────────┘
```

The **Orchestrator** coordinates the workflow between the specialized agents and combines their outputs into the final response.

## Main Components

### Analysis Agent

The Analysis Agent is responsible for understanding the analytical question and interacting with the database.

It can:

* Discover available database tables
* Inspect table schemas
* Generate SQL from natural-language questions
* Execute read-only queries
* Return structured analysis results
* Provide textual interpretation of query results

Database execution is restricted to read-only `SELECT` and `WITH` queries.

### Visualization Agent

The Visualization Agent receives the analytical results and determines how they should be visualized.

It is responsible for:

* Understanding the semantic meaning of the analysis
* Selecting an appropriate visualization
* Producing a structured visualization specification
* Passing the specification to the renderer

### Visualization Renderer

The renderer converts the visualization specification into an interactive Plotly figure.

Separating visualization planning from rendering keeps the LLM responsible for analytical decisions while deterministic code handles chart construction.

### Orchestrator

The Orchestrator manages the end-to-end workflow.

It coordinates:

```text
User Question
     ↓
Analysis Agent
     ↓
Structured Analysis Result
     ↓
Visualization Agent
     ↓
Visualization Specification
     ↓
Plotly Renderer
     ↓
Final Result
```

### Access Control

The application includes database-level access control.

Users can only access databases assigned to them, while administrators can manage database permissions.

The system supports:

* User-specific database access
* Admin roles
* Granting and revoking database permissions
* Multiple registered databases
* User-uploaded databases

## User Interface

The project includes a Streamlit interface where users can:

* Select an available database
* Ask natural-language analytical questions
* View generated analysis
* Inspect generated SQL
* View interactive visualizations
* Upload additional SQLite databases

Administrators can additionally manage database access permissions.

## Project Structure

```text
Data_Analysis_Agent/
│
├── data/
│   ├── chinook.db
│   ├── northwind_small.sqlite
│   └── sakila.db
│
├── src/
│   ├── access_control.py
│   ├── analysis_agent.py
│   ├── app.py
│   ├── company_style.py
│   ├── database_registry.py
│   ├── database_tools.py
│   ├── model_list.py
│   ├── orchestrator.py
│   ├── visualization_agent.py
│   └── visualization_renderer.py
│
├── tests/
│   ├── conftest.py
│   ├── test_analysis_agent.py
│   ├── test_orchestrator.py
│   └── test_visualization_agent.py
│
├── .gitignore
├── requirements.txt
└── README.md
```

## Example Questions

The included databases can be explored using questions such as:

```text
Which five artists generated the highest revenue?
```

```text
Who are the top three customers by total spending?
```

```text
How has monthly revenue changed over time?
```

```text
Which product categories contribute the most to total sales?
```

The agents automatically determine the required tables, joins, aggregations, and visualization strategy.

## Installation

Clone the repository:

```bash
git clone https://github.com/YitingShen-798/Data_Analysis_Visualization_Agent.git
cd Data_Analysis_Visualization_Agent
```

Create and activate a virtual environment:

```bash
python -m venv .venv
```

Windows:

```bash
.venv\Scripts\activate
```

Install the dependencies:

```bash
pip install -r requirements.txt
```

## Environment Variables

Create a `.env` file in the project root:

```text
OPENAI_API_KEY=your_openai_api_key
```

The `.env` file is excluded from version control through `.gitignore`.

Do not commit API keys or other credentials to the repository.

## Running the Application

Start the Streamlit application with:

```bash
streamlit run src/app.py
```

Then open the local Streamlit URL displayed in the terminal.

## Testing

Run the test suite using:

```bash
pytest
```

The tests cover core components including:

* Analysis Agent
* Visualization Agent
* Orchestrator

## Technologies

* Python
* OpenAI API
* SQLite
* Streamlit
* Plotly
* Pytest

## Current Limitations

### Handoff Compatibility

Agent outputs must remain compatible with downstream components. Changes in output structure or analytical semantics can affect subsequent agents.

A more strictly normalized intermediate schema could make agent-to-agent communication more robust.

### LLM Output Variability

LLM-based components may make different analytical or visualization decisions across runs, even when receiving similar inputs.

Stricter structured outputs, validation, and fallback rules could improve consistency.

### Observability

The current system provides limited visibility into why an agent made a particular decision.

For production use, more detailed tracing and logging would help diagnose questions such as why the same request succeeds in one run but behaves differently in another.

## Future Improvements

Future development could focus on:

* Stronger schema validation between agents
* More deterministic agent handoffs
* Improved tracing and observability
* Better handling of large datasets
* More advanced database permission management
* Expanded automated testing
* Performance and latency optimization

## License

This project was developed as a data analysis agent assignment and demonstration project.
