import pytest

from orchestrator import run_analysis

from unittest.mock import AsyncMock, patch
from types import SimpleNamespace

# Test for monthly revenue analysis
@pytest.mark.asyncio
async def test_monthly_revenue_end_to_end():

    result = await run_analysis(
        user_name="alice",
        database_name="chinook",
        question="How has revenue changed over time?",
        analysis_type="Trend",
        time_granularity="Month",
        visualization_type="Line",
    )

    data = result["data"]

    assert data is not None

    month_column = next(
        (
            key for key in data[0]
            if key.lower().replace("_", "") in {
                "month",
                "yearmonth",
                "invoicemonth",
            }
        ),
        None,
    )

    revenue_column = next(
        (
            key for key in data[0]
            if key.lower().replace("_", "") in {
                "revenue",
                "totalrevenue",
                "monthlyrevenue",
            }
        ),
        None,
    )

    assert month_column is not None
    assert revenue_column is not None

    months = [
        row[month_column]
        for row in data
    ]

    
    expected_months = [
        f"{year}-{month:02d}"
        for year in range(2009, 2014)
        for month in range(1, 13)
    ]

    assert months == expected_months

    plan = result["visualization_plan"]

    assert plan is not None
    assert plan.should_visualize is True
    assert plan.chart_type == "line"

    assert result["figure"] is not None

# Test for handling empty analysis data
@pytest.mark.asyncio
async def test_orchestrator_handles_empty_analysis_data():

    fake_state = {
        "sql": None,
        "data": [],
    }

    fake_agent = object()

    fake_analysis_result = SimpleNamespace(
        final_output="No matching data was found."
    )

    with patch(
        "orchestrator.create_analysis_agent",
        return_value=(fake_agent, fake_state),
    ), patch(
        "orchestrator.Runner.run",
        new=AsyncMock(
            return_value=fake_analysis_result
        ),
    ):

        result = await run_analysis(
            user_name="alice",
            database_name="chinook",
            question="Find something that does not exist.",
        )

    assert result["answer"] == "No matching data was found."
    assert result["data"] == []
    assert result["visualization_plan"] is None
    assert result["figure"] is None