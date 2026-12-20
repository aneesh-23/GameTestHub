
import streamlit as st
import pandas as pd
import db

st.set_page_config(
    page_title="GameTestHub",
    page_icon="🎮",
    layout="wide"
)

st.sidebar.title("🎮 GameTestHub")
st.sidebar.caption("Professional QA Management")

page = st.sidebar.radio(
    "Navigation",
    ["Dashboard", "Test Cases", "Test Execution", "Bug Reports"]
)

st.sidebar.divider()
st.sidebar.caption("Python | MariaDB | Streamlit")


def show_download(data, filename, key):
    if data:
        csv = pd.DataFrame(data).to_csv(index=False).encode("utf-8")
        st.download_button(
            "⬇️ Download CSV",
            csv,
            file_name=filename,
            mime="text/csv",
            key=key
        )


# ============== DASHBOARD ==============

if page == "Dashboard":

    st.title("🎮 GameTestHub")
    st.caption("Game Quality Assurance Analytics")

    try:
        stats = db.get_dashboard_stats()
        bugs = db.get_bug_reports()

        completed = (
            stats["passed"] +
            stats["failed"] +
            stats["blocked"]
        )

        pass_rate = (
            round(stats["passed"] / completed * 100, 1)
            if completed else 0
        )

        c1, c2, c3, c4 = st.columns(4)

        c1.metric("Test Cases", stats["test_cases"])
        c2.metric("Executions", stats["executions"])
        c3.metric("Pass Rate", f"{pass_rate}%")
        c4.metric("Open Bugs", stats["open_bugs"])

        st.divider()

        st.subheader("Testing Analytics")

        left, right = st.columns(2)

        with left:
            st.write("Test Execution Results")

            outcomes = pd.DataFrame(
                {"Executions": [
                    stats["passed"],
                    stats["failed"],
                    stats["blocked"]
                ]},
                index=["Pass", "Fail", "Blocked"]
            )

            st.bar_chart(outcomes)

        with right:
            st.write("Bug Severity Distribution")

            severity_order = ["Critical", "High", "Medium", "Low"]

            severity_counts = pd.Series(
                [b["severity"] for b in bugs]
            ).value_counts()

            severity_chart = pd.DataFrame({
                "Bugs": severity_counts.reindex(
                    severity_order, fill_value=0
                )
            })

            st.bar_chart(severity_chart)

        st.divider()

        st.subheader("Latest Bug Reports")

        if bugs:
            st.dataframe(
                pd.DataFrame(bugs[:5]),
                use_container_width=True,
                hide_index=True
            )
        else:
            st.info("No bug reports available.")

    except Exception as e:
        st.error(f"Dashboard error: {e}")


# ============== TEST CASES ==============

elif page == "Test Cases":

    st.title("📋 Test Case Management")

    with st.expander("➕ Create Test Case"):

        with st.form("create_case"):

            title = st.text_input("Test Case Title")
            description = st.text_area("Description")
            preconditions = st.text_area("Preconditions")
            steps = st.text_area("Steps to Reproduce")
            expected = st.text_area("Expected Result")

            priority = st.selectbox(
                "Priority",
                ["Low", "Medium", "High", "Critical"]
            )

            submit = st.form_submit_button("Save Test Case")

            if submit:
                if not title.strip():
                    st.error("Enter a test case title.")
                else:
                    try:
                        db.add_test_case(
                            title, description, preconditions,
                            steps, expected, priority
                        )
                        st.success("Test case created!")
                        st.rerun()
                    except Exception as e:
                        st.error(f"Error: {e}")

    st.divider()
    st.subheader("Saved Test Cases")

    try:
        cases = db.get_test_cases()

        if cases:

            c1, c2 = st.columns(2)

            with c1:
                search = st.text_input("Search by title or code")

            with c2:
                priority_filter = st.selectbox(
                    "Filter by Priority",
                    ["All", "Critical", "High", "Medium", "Low"]
                )

            filtered = [
                case for case in cases
                if search.lower() in (
                    case["title"] + case["test_case_code"]
                ).lower()
                and (
                    priority_filter == "All"
                    or case["priority"] == priority_filter
                )
            ]

            st.write(f"Showing {len(filtered)} test cases")

            st.dataframe(
                pd.DataFrame(filtered),
                use_container_width=True,
                hide_index=True
            )

            show_download(filtered, "test_cases.csv", "case_csv")

        else:
            st.info("Create your first test case.")

    except Exception as e:
        st.error(f"Error: {e}")


# ============== TEST EXECUTION ==============

elif page == "Test Execution":

    st.title("🧪 Test Execution")

    try:
        cases = db.get_test_cases()

        if cases:

            case_options = {
                case["id"]:
                f'{case["test_case_code"]} - {case["title"]}'
                for case in cases
            }

            with st.expander("➕ Record Test Execution"):

                with st.form("execution_form"):

                    selected = st.selectbox(
                        "Select Test Case",
                        list(case_options),
                        format_func=lambda x: case_options[x]
                    )

                    status = st.selectbox(
                        "Execution Status",
                        ["Pass", "Fail", "Blocked"]
                    )

                    actual = st.text_area("Actual Result")
                    tester = st.text_input("Tester Name")

                    submit = st.form_submit_button("Save Result")

                    if submit:

                        if not tester.strip():
                            st.error("Enter tester name.")
                        else:
                            db.add_test_result(
                                selected, status, actual, tester
                            )
                            st.success("Execution recorded!")
                            st.rerun()

        else:
            st.warning("Create test cases first.")

        st.divider()
        st.subheader("Execution History")

        results = db.get_test_results()

        if results:

            status_filter = st.selectbox(
                "Filter Execution Status",
                ["All", "Pass", "Fail", "Blocked"]
            )

            filtered = [
                result for result in results
                if status_filter == "All"
                or result["execution_status"] == status_filter
            ]

            st.dataframe(
                pd.DataFrame(filtered),
                use_container_width=True,
                hide_index=True
            )

            show_download(
                filtered, "test_execution.csv", "execution_csv"
            )

        else:
            st.info("No execution records found.")

    except Exception as e:
        st.error(f"Execution error: {e}")


# ============== BUG REPORTS ==============

elif page == "Bug Reports":

    st.title("🐛 Bug Tracking System")

    try:
        cases = db.get_test_cases()

        case_options = {
            case["id"]:
            f'{case["test_case_code"]} - {case["title"]}'
            for case in cases
        }

        with st.expander("➕ Report New Bug"):

            with st.form("bug_form"):

                title = st.text_input("Bug Title")
                description = st.text_area("Bug Description")
                steps = st.text_area("Steps to Reproduce")
                expected = st.text_area("Expected Result")
                actual = st.text_area("Actual Result")

                severity = st.selectbox(
                    "Severity",
                    ["Low", "Medium", "High", "Critical"]
                )

                options = [None] + list(case_options)

                linked_case = st.selectbox(
                    "Related Test Case",
                    options,
                    format_func=lambda x:
                    "Not linked" if x is None else case_options[x]
                )

                submit = st.form_submit_button("Submit Bug Report")

                if submit:

                    if not title.strip():
                        st.error("Enter a bug title.")
                    else:
                        db.add_bug_report(
                            title, description, steps,
                            expected, actual, severity, linked_case
                        )

                        st.success("Bug reported successfully!")
                        st.rerun()

        st.divider()
        st.subheader("Bug Reports")

        bugs = db.get_bug_reports()

        if bugs:

            c1, c2 = st.columns(2)

            with c1:
                severity_filter = st.selectbox(
                    "Filter Severity",
                    ["All", "Critical", "High", "Medium", "Low"]
                )

            with c2:
                status_filter = st.selectbox(
                    "Filter Status",
                    ["All", "Open", "In Progress", "Fixed", "Closed"]
                )

            filtered = [
                bug for bug in bugs
                if (
                    severity_filter == "All"
                    or bug["severity"] == severity_filter
                )
                and (
                    status_filter == "All"
                    or bug["status"] == status_filter
                )
            ]

            st.dataframe(
                pd.DataFrame(filtered),
                use_container_width=True,
                hide_index=True
            )

            show_download(filtered, "bug_reports.csv", "bug_csv")

            st.divider()
            st.subheader("Update Bug Status")

            bug_options = {
                bug["id"]:
                f'{bug["bug_code"]} - {bug["title"]}'
                for bug in bugs
            }

            selected_bug = st.selectbox(
                "Choose Bug",
                list(bug_options),
                format_func=lambda x: bug_options[x]
            )

            current_bug = next(
                b for b in bugs if b["id"] == selected_bug
            )

            statuses = ["Open", "In Progress", "Fixed", "Closed"]

            new_status = st.selectbox(
                "New Status",
                statuses,
                index=statuses.index(current_bug["status"])
            )

            if st.button("Update Bug", type="primary"):

                db.update_bug_status(selected_bug, new_status)

                st.success("Bug status updated!")
                st.rerun()

        else:
            st.info("No bugs reported yet.")

    except Exception as e:
        st.error(f"Bug report error: {e}")
