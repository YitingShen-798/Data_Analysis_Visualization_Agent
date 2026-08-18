import pytest

from agents import Runner

from visualization_agent import visualization_agent
from visualization_renderer import render_visualization

@pytest.mark.asyncio
async def test_visualization_plan_for_time_series():

    data = [
        {"month": "2024-01", "revenue": 100.0},
        {"month": "2024-02", "revenue": 120.0},
        {"month": "2024-03", "revenue": 150.0},
    ]

    prompt = f"""
Original user request:
How has revenue changed month by month over time?

Explicit visualization preference:
Auto

Analyzed structured data:
{data}
"""

    result = await Runner.run(
        visualization_agent,
        prompt,
    )

    plan = result.final_output

    # Check visualization plan
    assert plan.should_visualize is True
    assert plan.chart_type == "line"
    assert plan.x_column == "month"
    assert plan.y_column == "revenue"

    # Actually render the visualization
    figure = render_visualization(
        data=data,
        plan=plan,
    )

    assert figure is not None

    # Check that the rendered figure is actually a line chart
    assert len(figure.data) > 0
    assert figure.data[0].type == "scatter"
    assert "lines" in figure.data[0].mode

    # Optional: save for manual visual inspection
    figure.write_html(
        "tests/visualization_test_output.html"
    )
    
@pytest.mark.asyncio
async def test_visualization_rejects_invalid_scatter_request():

    data = [
        {"total_revenue": 2328.60}
    ]

    prompt = f"""
Original user request:
What is the total revenue? Show it as a scatter plot.

Explicit visualization preference:
Scatter

Analyzed structured data:
{data}
"""

    result = await Runner.run(
        visualization_agent,
        prompt,
    )

    plan = result.final_output

    assert plan.should_visualize is False
    assert plan.chart_type == "none"

    assert plan.reasoning is not None
    assert len(plan.reasoning.strip()) > 0
    
    reasoning = plan.reasoning.lower()

    assert (
        "multiple" in reasoning
        or "observation" in reasoning
        or "numeric" in reasoning
        or "dimension" in reasoning
    )