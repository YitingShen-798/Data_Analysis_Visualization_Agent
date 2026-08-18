import pytest

from agents import Runner

from analysis_agent import create_analysis_agent
from database_registry import get_database_path


@pytest.mark.asyncio
async def test_top_artists_analysis():

    db_path = get_database_path("chinook")

    agent, analysis_state = create_analysis_agent(
        db_path
    )

    await Runner.run(
        agent,
        "Which five artists generated the most revenue?"
    )

    data = analysis_state["data"]

    assert data is not None
    assert len(data) == 5

    artist_column = next(
        (
            key
            for key in data[0]
            if key.lower().replace("_", "") in {
                "artist",
                "artistname",
                "name",
            }
        ),
        None,
    )

    revenue_column = next(
        (
            key
            for key in data[0]
            if key.lower().replace("_", "") in {
                "revenue",
                "totalrevenue",
                "sales",
                "totalsales",
            }
        ),
        None,
    )

    assert artist_column is not None
    assert revenue_column is not None

    actual_artists = [
        row[artist_column]
        for row in data
    ]

    actual_revenue = [
        row[revenue_column]
        for row in data
    ]

    expected_artists = [
        "Iron Maiden",
        "U2",
        "Metallica",
        "Led Zeppelin",
        "Lost",
    ]

    expected_revenue = [
        138.60,
        105.93,
        90.09,
        86.13,
        81.59,
    ]

    assert actual_artists == expected_artists

    assert actual_revenue == pytest.approx(
        expected_revenue,
        abs=0.01,
    )