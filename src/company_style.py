COMPANY_STYLE = {
    "font_family": "Arial",

    # Company colors
    "primary_color": "#000080",
    "secondary_color": "#6666B2",
    "pie_colors": [
        "#000080",  # Navy
        "#25C5D6",
        "#0EE194",
        "#940CEF",
        "#F2E30E",
        "#1E7BF4",
    ],
    # Text
    "title_color": "#000080",
    "text_color": "#000080",
    "muted_text_color": "#55558A",

    # Background / grid
    "background_color": "#FFFFFF",
    "paper_color": "#FFFFFF",
    "grid_color": "#E2E2F4",
}

def apply_company_style(fig):

    # -----------------------------
    # Trace styling
    # -----------------------------
    for trace in fig.data:

        if trace.type == "bar":
            trace.marker.color = COMPANY_STYLE["primary_color"]

            if trace.textfont is not None:
                trace.textfont.color = COMPANY_STYLE["text_color"]

        elif trace.type == "scatter":
            trace.line.color = COMPANY_STYLE["primary_color"]
            trace.line.width = 2.5
            trace.marker.color = COMPANY_STYLE["primary_color"]
        
        elif trace.type == "pie":
            trace.marker.colors = COMPANY_STYLE["pie_colors"]
            trace.textfont.color = COMPANY_STYLE["text_color"]

        elif trace.type == "box":
            trace.marker.color = COMPANY_STYLE["primary_color"]
            trace.line.color = COMPANY_STYLE["primary_color"]

    # -----------------------------
    # General layout
    # -----------------------------
    fig.update_layout(
        font=dict(
            family=COMPANY_STYLE["font_family"],
            color=COMPANY_STYLE["text_color"],
            size=13,
        ),

        plot_bgcolor=COMPANY_STYLE["background_color"],
        paper_bgcolor=COMPANY_STYLE["paper_color"],

        title=dict(
            x=0,
            xanchor="left",
            font=dict(
                size=20,
                color=COMPANY_STYLE["title_color"],
            ),
        ),

        margin=dict(
            l=70,
            r=70,
            t=70,
            b=60,
        ),

        legend=dict(
            orientation="h",
            yanchor="bottom",
            y=1.02,
            xanchor="left",
            x=0,
            font=dict(
                color=COMPANY_STYLE["text_color"],
            ),
        ),
    )

    # -----------------------------
    # X axis
    # -----------------------------
    fig.update_xaxes(
        showgrid=True,
        gridcolor=COMPANY_STYLE["grid_color"],
        gridwidth=1,
        zeroline=False,
        showline=False,

        title_font=dict(
            color=COMPANY_STYLE["text_color"],
            size=13,
        ),

        tickfont=dict(
            color=COMPANY_STYLE["muted_text_color"],
            size=12,
        ),
    )

    # -----------------------------
    # Y axis
    # -----------------------------
    fig.update_yaxes(
        showgrid=False,
        zeroline=False,
        showline=False,

        title_font=dict(
            color=COMPANY_STYLE["text_color"],
            size=13,
        ),

        tickfont=dict(
            color=COMPANY_STYLE["muted_text_color"],
            size=12,
        ),
    )

    return fig