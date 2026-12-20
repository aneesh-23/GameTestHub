import streamlit as st
import pandas as pd

st.set_page_config(
    page_title="GameTestHub",
    page_icon="🎮",
    layout="wide"
)

# Sample project data
test_cases = pd.DataFrame([
    ["TC-001", "Player Login", "Pass"],
    ["TC-002", "Game Loading", "Pass"],
    ["TC-003", "Character Movement", "Fail"],
    ["TC-004", "Audio Testing", "Pass"],
    ["TC-005", "Pause Menu", "Blocked"]
], columns=["Test ID", "Test Case", "Status"])

bugs = pd.DataFrame([
    ["BUG-001", "Character gets stuck", "High", "Open"],
    ["BUG-002", "Audio delay", "Medium", "In Progress"],
    ["BUG-003", "Menu display issue", "Low", "Fixed"]
], columns=["Bug ID", "Bug Description", "Severity", "Status"])

# Sidebar
st.sidebar.title("🎮 GameTestHub")
page = st.sidebar.radio(
    "Navigation",
    ["Dashboard", "Test Cases", "Bug Reports"]
)

st.sidebar.divider()
st.sidebar.caption("Game QA Management System")

# Dashboard
if page == "Dashboard":

    st.title("🎮 GameTestHub")
    st.caption("Game Testing & Bug Tracking Dashboard")

    col1, col2, col3, col4 = st.columns(4)

    col1.metric("Test Cases", len(test_cases))
    col2.metric(
        "Passed",
        len(test_cases[test_cases["Status"] == "Pass"])
    )
    col3.metric("Total Bugs", len(bugs))
    col4.metric(
        "Open Bugs",
        len(bugs[bugs["Status"] == "Open"])
    )

    st.divider()

    st.subheader("Testing Overview")

    col1, col2 = st.columns(2)

    with col1:
        st.write("Test Execution Status")
        st.bar_chart(test_cases["Status"].value_counts())

    with col2:
        st.write("Bug Severity")
        st.bar_chart(bugs["Severity"].value_counts())

    st.subheader("Recent Bug Reports")
    st.dataframe(bugs, use_container_width=True)

# Test cases
elif page == "Test Cases":

    st.title("Test Case Management")
    st.write("View and manage game testing cases.")

    st.dataframe(test_cases, use_container_width=True)

# Bug reports
elif page == "Bug Reports":

    st.title("Bug Tracking")
    st.write("Review reported game defects.")

    st.dataframe(bugs, use_container_width=True)
