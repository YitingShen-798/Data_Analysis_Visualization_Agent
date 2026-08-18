from agents import Runner

from access_control import check_database_access
from database_registry import get_database_path
from analysis_agent import create_analysis_agent
from visualization_agent import visualization_agent
from visualization_renderer import render_visualization


async def run_analysis(
    user_name: str,
    database_name: str,
    question: str,
    analysis_type: str = "Auto",
    time_granularity: str = "Auto",
    visualization_type: str = "Auto",
) -> dict:

    # 1. Check whether this user may access this database
    check_database_access(
        user_name,
        database_name,
    )

    # 2. Resolve logical database name to physical path
    db_path = get_database_path(
        database_name
    )

    # 3. Create an analysis agent scoped to this database
    analysis_agent, analysis_state = create_analysis_agent(
        db_path
    )

    # 4. Build explicit analysis constraints
    analysis_constraints = []

    if analysis_type != "Auto":
        analysis_constraints.append(
            f"Analysis type: {analysis_type}"
        )

    if time_granularity != "Auto":
        analysis_constraints.append(
            f"Time granularity: {time_granularity}"
        )

    if (
        analysis_type == "Trend"
        and time_granularity != "Auto"
    ):
        analysis_constraints.append(
            f"Return one result row for each "
            f"{time_granularity.lower()} in chronological order. "
            "Do not replace the time series with summary statistics."
        )

    if analysis_constraints:
        controls_text = "\n".join(
            f"- {item}"
            for item in analysis_constraints
        )
    else:
        controls_text = "- No explicit analysis controls."

    analysis_prompt = f"""
User question:
{question}

Analysis controls:
{controls_text}

Follow explicit analysis controls exactly when provided.
"""

    # 5. Run the Analysis Agent
    analysis_result = await Runner.run(
        analysis_agent,
        analysis_prompt,
    )

    structured_data = analysis_state["data"]

    # 6. Prepare visualization
    visualization_plan = None
    figure = None

    if structured_data:

        # Visualization Agent does not need the entire dataset.
        # Give it columns, row count, and a small sample.
        columns = list(
            structured_data[0].keys()
        )

        sample_data = structured_data[:10]

        visualization_prompt = f"""
Original user request:
{question}

Explicit visualization preference:
{visualization_type}

Available columns:
{columns}

Number of rows:
{len(structured_data)}

Sample rows:
{sample_data}

Use the structured analyzed data as the source of truth.

Only use the original user request to identify explicit visualization
preferences.

If the explicit visualization preference is not Auto, follow it when
the available data can support it.
"""

        # 7. Run Visualization Agent
        visualization_result = await Runner.run(
            visualization_agent,
            visualization_prompt,
        )

        visualization_plan = (
            visualization_result.final_output
        )

        # 8. Render the full dataset with deterministic Python
        figure = render_visualization(
            structured_data,
            visualization_plan,
        )

    # 9. Return everything needed by the UI
    return {
        "answer": analysis_result.final_output,
        "sql": analysis_state["sql"],
        "data": structured_data,
        "visualization_plan": visualization_plan,
        "figure": figure,
    }