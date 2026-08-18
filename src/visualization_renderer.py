import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

from plotly.graph_objects import Figure

from visualization_agent import VisualizationPlan
from company_style import apply_company_style

def normalize_column_name(column: str) -> list[str]:
    return (
        column
        .lower()
        .replace("-", "_")
        .replace(" ", "_")
        .split("_")
    )


def find_stat_column(
    df: pd.DataFrame,
    accepted_tokens: set[str],
) -> str | None:

    for column in df.columns:
        tokens = normalize_column_name(column)

        if not tokens:
            continue

        # Statistical role must be the first token
        if tokens[0] in accepted_tokens:
            return column

    return None

def detect_box_summary_columns(
    df: pd.DataFrame,
) -> dict[str, str] | None:

    roles = {
        "min": {"min", "minimum"},
        "q1": {"q1", "quartile1"},
        "median": {"median"},
        "q3": {"q3", "quartile3"},
        "max": {"max", "maximum"},
    }

    result = {}

    for role, accepted_tokens in roles.items():

        column = find_stat_column(
            df,
            accepted_tokens,
        )

        if column is None:
            return None

        result[role] = column

    return result

def render_summary_box_plot(
    df: pd.DataFrame,
    summary_columns: dict[str, str],
    plan: VisualizationPlan,
) -> Figure:

    # Find categorical grouping column
    category_columns = [
        column
        for column in df.columns
        if not pd.api.types.is_numeric_dtype(
            df[column]
        )
    ]

    if not category_columns:
        raise ValueError(
            "Box plot summary data requires "
            "a categorical column."
        )

    category_column = category_columns[0]

    # Sort categories by median
    df = df.sort_values(
        summary_columns["median"]
    )

    fig = go.Figure()

    for _, row in df.iterrows():

        category = str(row[category_column])

        fig.add_trace(
            go.Box(
                q1=[
                    row[summary_columns["q1"]]
                ],
                median=[
                    row[summary_columns["median"]]
                ],
                q3=[
                    row[summary_columns["q3"]]
                ],
                lowerfence=[
                    row[summary_columns["min"]]
                ],
                upperfence=[
                    row[summary_columns["max"]]
                ],

                # IMPORTANT:
                # explicitly assign categorical y position
                y=[category],

                orientation="h",
                boxpoints=False,
                name=category,
                showlegend=False,
            )
        )

    fig.update_layout(
        title=plan.title,
        showlegend=False,
        height=max(
            500,
            len(df) * 35,
        ),
        yaxis=dict(
            title=category_column
            .replace("_", " ")
            .title(),
            type="category",
        ),
    )

    return fig

def render_visualization(
    data: list[dict],
    plan: VisualizationPlan,
) -> Figure | None:

    if not plan.should_visualize or plan.chart_type == "none":
        return None

    if not data:
        return None

    df = pd.DataFrame(data)

    # -------------------------------------------------
    # BAR CHART
    # -------------------------------------------------
    if plan.chart_type == "bar":

        if plan.y_column not in df.columns:
            raise ValueError(
                f"Column '{plan.y_column}' does not exist in the data."
            )

        # Single aggregate value
        if plan.x_column is None:

            fig = px.bar(
                x=[plan.y_column.replace("_", " ").title()],
                y=[df[plan.y_column].iloc[0]],
                labels={
                    "x": "",
                    "y": plan.y_column.replace("_", " ").title(),
                },
                title=plan.title,
            )

            fig.update_traces(
                texttemplate="%{y:.2f}",
                textposition="outside",
            )

            return apply_company_style(fig)

        if plan.x_column not in df.columns:
            raise ValueError(
                f"Column '{plan.x_column}' does not exist in the data."
            )

        num_categories = df[plan.x_column].nunique()

        # More than 5 categories → horizontal bar chart
        if num_categories > 5:

            fig = px.bar(
                df,
                x=plan.y_column,
                y=plan.x_column,
                orientation="h",
                title=plan.title,
                height=max(500, num_categories * 35),
            )

            # Show values only when there are not too many categories
            if num_categories <= 10:
                fig.update_traces(
                    texttemplate="%{x:.2f}",
                    textposition="outside",
                )

        else:

            fig = px.bar(
                df,
                x=plan.x_column,
                y=plan.y_column,
                title=plan.title,
            )

            fig.update_traces(
                texttemplate="%{y:.2f}",
                textposition="outside",
            )

        return apply_company_style(fig)

    # -------------------------------------------------
    # LINE CHART
    # -------------------------------------------------
    if plan.chart_type == "line":

        if plan.x_column is None or plan.y_column is None:
            raise ValueError(
                "Line charts require both x_column and y_column."
            )

        if plan.x_column not in df.columns:
            raise ValueError(
                f"Column '{plan.x_column}' does not exist in the data."
            )

        if plan.y_column not in df.columns:
            raise ValueError(
                f"Column '{plan.y_column}' does not exist in the data."
            )

        fig = px.line(
            df,
            x=plan.x_column,
            y=plan.y_column,
            title=plan.title,
            markers=True,
        )

        return apply_company_style(fig)

    # -------------------------------------------------
    # SCATTER PLOT
    # -------------------------------------------------
    if plan.chart_type == "scatter":

        if plan.x_column is None or plan.y_column is None:
            raise ValueError(
                "Scatter plots require both x_column and y_column."
            )

        if plan.x_column not in df.columns:
            raise ValueError(
                f"Column '{plan.x_column}' does not exist in the data."
            )

        if plan.y_column not in df.columns:
            raise ValueError(
                f"Column '{plan.y_column}' does not exist in the data."
            )

        fig = px.scatter(
            df,
            x=plan.x_column,
            y=plan.y_column,
            title=plan.title,
        )

        return apply_company_style(fig)

    # -------------------------------------------------
    # PIE CHART
    # -------------------------------------------------
    if plan.chart_type == "pie":

        if plan.x_column is None or plan.y_column is None:
            raise ValueError(
                "Pie charts require category and value columns."
            )

        if plan.x_column not in df.columns:
            raise ValueError(
                f"Column '{plan.x_column}' does not exist in the data."
            )

        if plan.y_column not in df.columns:
            raise ValueError(
                f"Column '{plan.y_column}' does not exist in the data."
            )

        fig = px.pie(
            df,
            names=plan.x_column,
            values=plan.y_column,
            title=plan.title,
        )

        # Show category name + percentage outside the pie
        fig.update_traces(
            textinfo="percent+label",
            textposition="outside",
        )

        return apply_company_style(fig)

    # -------------------------------------------------
    # HISTOGRAM
    # -------------------------------------------------
    if plan.chart_type == "histogram":

        if plan.x_column is None:
            raise ValueError(
                "Histogram requires an x_column."
            )

        if plan.x_column not in df.columns:
            raise ValueError(
                f"Column '{plan.x_column}' does not exist in the data."
            )

        fig = px.histogram(
            df,
            x=plan.x_column,
            title=plan.title,
        )

        return apply_company_style(fig)

    # -------------------------------------------------
    # BOX PLOT
    # -------------------------------------------------
    if plan.chart_type == "box":

        summary_columns = detect_box_summary_columns(df)

        if summary_columns is None:
            raise ValueError(
                "Box plot requires precomputed summary statistics: "
                "min, q1, median, q3, and max."
            )

        fig = render_summary_box_plot(
            df,
            summary_columns,
            plan,
        )

        return apply_company_style(fig)

    # -------------------------------------------------
    # Unsupported chart type
    # -------------------------------------------------
    raise ValueError(
        f"Unsupported chart type: {plan.chart_type}"
    )