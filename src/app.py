import asyncio
import streamlit as st

from orchestrator import run_analysis
from access_control import (
    USERS,
    get_user,
    get_allowed_databases,
    add_database_for_user,
    has_database_access,
    grant_database_access,
    revoke_database_access,
)

from database_registry import list_registered_databases

from dotenv import load_dotenv
from agents import set_tracing_disabled

load_dotenv()
set_tracing_disabled(True)

st.set_page_config(
    page_title="Data Analysis and Visualization Agent",
    layout="wide",
)

st.title("Data Analysis and Visualization Agent")

# Customize Streamlit UI elements with CSS
st.markdown(
    """
    <style>
    /* Global text size */
    html, body, [class*="css"] {
        font-size: 18px;
    }

    /* Labels */
    label, .stSelectbox label, .stTextInput label, .stTextArea label,
    .stFileUploader label {
        font-size: 18px !important;
        font-weight: 600 !important;
    }

    /* Input text */
    input, textarea {
        font-size: 18px !important;
    }

    /* Selectbox text */
    div[data-baseweb="select"] * {
        font-size: 18px !important;
    }

    /* Buttons */
    .stButton > button {
        font-size: 18px !important;
        padding: 0.5rem 1rem !important;
    }

    /* Alert text */
    div[data-testid="stAlert"] {
        font-size: 17px !important;
    }

    /* Body paragraphs */
    p {
        font-size: 18px;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

# Clear cache for user context when user changes
# Initialize UI generation counter
if "user_context_version" not in st.session_state:
    st.session_state["user_context_version"] = 0


def clear_user_context():
    st.session_state["user_context_version"] += 1

    for key in [
        "selected_database",
        "question",
        "admin_target_user",
        "admin_target_database",
    ]:
        st.session_state.pop(key, None)
        
# -----------------------------
# User selection
# -----------------------------

user_name = st.selectbox(
    "User",
    list(USERS.keys()),
    key="current_user",
    on_change=clear_user_context,
)


# -----------------------------
# Admin Panel
# -----------------------------

if get_user(user_name)["role"] == "admin":

    st.header("Admin Panel")
    st.write("Manage database access for users.")

    col1, col2 = st.columns(2)

    with col1:
        target_users = [
            name
            for name, info in USERS.items()
            if info["role"] != "admin"
        ]

        target_user = st.selectbox(
            "User to manage",
            target_users,
            key="admin_target_user",
        )

    with col2:
        all_databases = list_registered_databases()

        target_database = st.selectbox(
            "Database to manage",
            all_databases,
            key="admin_target_database",
        )

    has_access = has_database_access(
        target_user,
        target_database,
    )

    if has_access:
        st.success(
            f"{target_user} currently has access to {target_database}."
        )

        if st.button("Revoke Access"):
            revoke_database_access(
                admin_name=user_name,
                user_name=target_user,
                database_name=target_database,
            )

            st.success("Access revoked successfully.")
            st.rerun()

    else:
        st.warning(
            f"{target_user} currently does not have access to "
            f"{target_database}."
        )

        if st.button("Grant Access"):
            grant_database_access(
                admin_name=user_name,
                user_name=target_user,
                database_name=target_database,
            )

            st.success("Access granted successfully.")
            st.rerun()

    # Separator after admin panel
    st.divider()


# -----------------------------
# Upload Database
# -----------------------------

version = st.session_state["user_context_version"]

uploaded_file = st.file_uploader(
    "Choose a SQLite database",
    type=["db", "sqlite", "sqlite3"],
    key=f"uploaded_file_{version}",
)

database_name_input = st.text_input(
    "Database name",
    key=f"database_name_{version}",
)

if st.button("Add database"):

    if uploaded_file is None:
        st.error("Please upload a database file.")

    elif not database_name_input.strip():
        st.error("Please enter a database name.")

    else:
        database_name = database_name_input.strip().lower()

        save_path = (
            f"data/uploads/"
            f"{user_name}_{uploaded_file.name}"
        )

        with open(save_path, "wb") as file:
            file.write(uploaded_file.getbuffer())

        add_database_for_user(
            user_name=user_name,
            database_name=database_name,
            path=save_path,
        )

        # Store message so it survives rerun
        st.session_state["database_success_message"] = (
            f"Database '{database_name}' added successfully."
        )

        # Reset upload widgets
        st.session_state["user_context_version"] += 1

        st.rerun()

if "database_success_message" in st.session_state:
    st.success(
        st.session_state.pop("database_success_message")
    )

# Separator between upload and analysis
st.divider()


# -----------------------------
# Data Analysis
# -----------------------------

st.header("Data Analysis")

allowed_databases = get_allowed_databases(
    user_name
)

if not allowed_databases:

    st.warning(
        "You currently do not have access to any databases."
    )

else:

    database_name = st.selectbox(
        "Database",
        allowed_databases,
        key="selected_database",
    )

    question = st.text_area(
        "What would you like to analyze?",
        placeholder=None,
        key="question",
    )
    
    # Optional parameters for analysis (auto is the default)
    analysis_type = st.selectbox(
        "Analysis type",
        [
            "Auto",
            "Summary",
            "Ranking",
            "Trend",
            "Distribution",
            "Relationship",
        ],
    )

    time_granularity = st.selectbox(
        "Time granularity",
        [
            "Auto",
            "Day",
            "Month",
            "Quarter",
            "Year",
        ],
    )

    visualization_type = st.selectbox(
        "Visualization",
        [
            "Auto",
            "Bar",
            "Line",
            "Scatter",
            "Pie",
            "Histogram",
            "Box",
            "None",
        ],
    )

    if st.button(
        "Analyze",
        type="primary",
    ):

        if not question.strip():

            st.error(
                "Please enter a question."
            )

        else:

            with st.spinner(
                "Analyzing data..."
            ):

                result = asyncio.run(
                    run_analysis(
                        user_name=user_name,
                        database_name=database_name,
                        question=question,
                        analysis_type=analysis_type,
                        time_granularity=time_granularity,
                        visualization_type=visualization_type,
                    )
                )

            st.subheader("Analysis")
            st.write(result["answer"])

            if result["data"]:

                st.subheader("Results")

                st.dataframe(
                    result["data"],
                    use_container_width=True,
                    hide_index=True,
                )

                st.subheader("Visualization")

                if result["figure"] is not None:

                    st.plotly_chart(
                    result["figure"],
                    use_container_width=True,
                    )

                    plan = result["visualization_plan"]

                    if plan.recommendation:
                        st.info(
                        f"Suggestion: {plan.recommendation}"
                        )

                else:

                    plan = result["visualization_plan"]

                    st.warning(
                        "Visualization unavailable for this data type."
                    )

                    if plan is not None and plan.reasoning:
                        st.write(plan.reasoning)

            if result["sql"]:

                with st.expander(
                    "Show SQL"
                ):

                    st.code(
                        result["sql"],
                        language="sql",
                    )