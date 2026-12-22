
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
    [
        "Dashboard",
        "Test Cases",
        "Test Execution",
        "Bug Reports",
        "Test Plans",
        "Regression Testing",
        "QA Analytics"
    ]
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
                    db.add_test_case(
                        title, description, preconditions,
                        steps, expected, priority
                    )
                    st.success("Test case created!")
                    st.rerun()

    st.divider()
    st.subheader("Saved Test Cases")

    cases = db.get_test_cases()

    if cases:

        st.dataframe(
            pd.DataFrame(cases),
            use_container_width=True,
            hide_index=True
        )

        st.divider()
        st.subheader("✏️ Edit / Delete Test Case")

        case_names = {
            c["id"]: f'{c["test_case_code"]} - {c["title"]}'
            for c in cases
        }

        case_id = st.selectbox(
            "Select Test Case",
            list(case_names),
            format_func=lambda x: case_names[x],
            key="edit_case_select"
        )

        selected = next(c for c in cases if c["id"] == case_id)

        with st.form("edit_case_form"):

            title = st.text_input(
                "Title", value=selected["title"]
            )
            description = st.text_area(
                "Description", value=selected["description"] or ""
            )
            preconditions = st.text_area(
                "Preconditions", value=selected["preconditions"] or ""
            )
            steps = st.text_area(
                "Steps", value=selected["steps_to_reproduce"] or ""
            )
            expected = st.text_area(
                "Expected Result", value=selected["expected_result"] or ""
            )

            priorities = ["Low", "Medium", "High", "Critical"]

            priority = st.selectbox(
                "Priority",
                priorities,
                index=priorities.index(selected["priority"])
            )

            confirm = st.checkbox(
                "I understand deleting this test case also deletes its execution history."
            )

            save = st.form_submit_button(
                "Save Changes", type="primary"
            )

            delete = st.form_submit_button("Delete Test Case")

        if save:

            if not title.strip():
                st.error("Title cannot be empty.")
            else:
                db.update_test_case(
                    case_id, title, description,
                    preconditions, steps, expected, priority
                )
                st.success("Test case updated!")
                st.rerun()

        if delete:

            if confirm:
                db.delete_test_case(case_id)
                st.success("Test case deleted!")
                st.rerun()
            else:
                st.warning("Confirm deletion before continuing.")

    else:
        st.info("No test cases available.")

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


# ========== TEST PLANS ==========

elif page == "Test Plans":

    st.title("📁 Test Plan Management")
    st.caption("Organize game testing into structured plans.")

    # Create a new plan
    with st.expander("➕ Create New Test Plan", expanded=True):

        with st.form("create_test_plan_form"):

            plan_name = st.text_input("Test Plan Name")

            game_title = st.text_input("Game Title")

            platform = st.selectbox(
                "Gaming Platform",
                [
                    "PlayStation",
                    "Xbox",
                    "PC",
                    "Nintendo Switch",
                    "Mobile",
                    "Other"
                ]
            )

            build_version = st.text_input("Game Build Version")

            description = st.text_area("Plan Description")

            submitted = st.form_submit_button(
                "Create Test Plan",
                type="primary"
            )

            if submitted:

                if not plan_name.strip() or not game_title.strip():
                    st.error("Enter the plan name and game title.")

                else:
                    try:
                        db.create_test_plan(
                            plan_name,
                            game_title,
                            platform,
                            build_version,
                            description
                        )

                        st.success("Test plan created successfully!")
                        st.rerun()

                    except Exception as error:
                        st.error(f"Could not create plan: {error}")

    st.divider()

    # Display plans
    st.subheader("📋 Existing Test Plans")

    try:

        plans = db.get_test_plans()

        if plans:

            st.dataframe(
                pd.DataFrame(plans),
                use_container_width=True,
                hide_index=True
            )

            st.divider()
            st.subheader("Manage Test Plan")

            plan_options = {
                p["id"]: f'{p["plan_code"]} - {p["name"]}'
                for p in plans
            }

            selected_plan_id = st.selectbox(
                "Select Test Plan",
                list(plan_options),
                format_func=lambda x: plan_options[x]
            )

            selected_plan = next(
                p for p in plans
                if p["id"] == selected_plan_id
            )

            st.write(
                f'**Game:** {selected_plan["game_title"]}'
            )

            st.write(
                f'**Platform:** {selected_plan["platform"]}'
            )

            st.write(
                f'**Build:** {selected_plan["build_version"] or "Not specified"}'
            )

            # Update plan status
            statuses = ["Draft", "Active", "Completed"]

            new_status = st.selectbox(
                "Plan Status",
                statuses,
                index=statuses.index(selected_plan["status"])
            )

            if st.button("Update Plan Status"):

                db.update_test_plan_status(
                    selected_plan_id,
                    new_status
                )

                st.success("Plan status updated!")
                st.rerun()

            st.divider()

            # Add test cases
            st.subheader("🧪 Add Test Cases to Plan")

            all_cases = db.get_test_cases()

            case_options = {
                c["id"]: f'{c["test_case_code"]} - {c["title"]}'
                for c in all_cases
            }

            if case_options:

                selected_cases = st.multiselect(
                    "Select Test Cases",
                    options=list(case_options),
                    format_func=lambda x: case_options[x]
                )

                if st.button("Add Selected Test Cases"):

                    db.add_test_plan_cases(
                        selected_plan_id,
                        selected_cases
                    )

                    st.success("Test cases added to plan!")
                    st.rerun()

            else:
                st.info("Create test cases before assigning them.")

            st.divider()

            # Display assigned cases
            st.subheader("Assigned Test Cases")

            assigned = db.get_test_plan_cases(
                selected_plan_id
            )

            if assigned:

                st.dataframe(
                    pd.DataFrame(assigned),
                    use_container_width=True,
                    hide_index=True
                )

                assigned_options = {
                    c["id"]: (
                        f'{c["test_case_code"]} - {c["title"]}'
                    )
                    for c in assigned
                }

                remove_case = st.selectbox(
                    "Remove Test Case from Plan",
                    list(assigned_options),
                    format_func=lambda x: assigned_options[x]
                )

                if st.button("Remove Selected Test Case"):

                    db.remove_test_plan_case(
                        selected_plan_id,
                        remove_case
                    )

                    st.success("Test case removed from plan!")
                    st.rerun()

            else:
                st.info("No test cases assigned to this plan.")

        else:
            st.info("Create your first test plan to get started.")

    except Exception as error:
        st.error(f"Test Plan Error: {error}")

# ========== REGRESSION TESTING ==========

elif page == "Regression Testing":

    st.title("🔄 Regression Testing")
    st.caption("Track game quality across different builds.")

    try:

        plans = db.get_test_plans()
        plans_with_cases = [
            p for p in plans
            if p["total_test_cases"] > 0
        ]

        st.subheader("Create Regression Run")

        if plans_with_cases:

            plan_options = {
                p["id"]: f'{p["plan_code"]} - {p["name"]}'
                for p in plans_with_cases
            }

            with st.form("create_regression_form"):

                plan_id = st.selectbox(
                    "Select Test Plan",
                    list(plan_options),
                    format_func=lambda x: plan_options[x]
                )

                build_version = st.text_input(
                    "Game Build Version",
                    placeholder="Example: 1.1.0"
                )

                notes = st.text_area(
                    "Release Notes / Changes"
                )

                tester = st.text_input("Tester Name")

                submitted = st.form_submit_button(
                    "Start Regression Run",
                    type="primary"
                )

                if submitted:

                    if not build_version.strip() or not tester.strip():
                        st.error(
                            "Enter build version and tester name."
                        )

                    else:

                        new_run_id = db.create_regression_run(
                            plan_id,
                            build_version,
                            notes,
                            tester
                        )

                        st.success(
                            f"Regression run created! ID: {new_run_id}"
                        )

                        st.rerun()

        else:
            st.info(
                "Create a Test Plan with at least one assigned "
                "test case before starting regression testing."
            )

        st.divider()

        # ---------- REGRESSION HISTORY ----------

        st.subheader("📊 Regression Run History")

        runs = db.get_regression_runs()

        if runs:

            st.dataframe(
                pd.DataFrame(runs),
                use_container_width=True,
                hide_index=True
            )

            st.divider()

            st.subheader("Regression Execution")

            run_options = {
                r["id"]: (
                    f'{r["run_code"]} | '
                    f'{r["build_version"]} | '
                    f'{r["status"]}'
                )
                for r in runs
            }

            selected_run_id = st.selectbox(
                "Select Regression Run",
                list(run_options),
                format_func=lambda x: run_options[x]
            )

            selected_run = next(
                r for r in runs
                if r["id"] == selected_run_id
            )

            cases = db.get_regression_run_cases(
                selected_run_id
            )

            planned = selected_run["planned_cases"]
            executed = selected_run["executed_cases"]

            st.write(
                f'**Game:** {selected_run["game_title"]}'
            )

            st.write(
                f'**Build:** {selected_run["build_version"]}'
            )

            st.write(
                f'**Status:** {selected_run["status"]}'
            )

            if planned:
                progress = min(executed / planned, 1.0)
                st.progress(
                    progress,
                    text=f"{executed} / {planned} test cases executed"
                )
            else:
                st.warning("No test cases are assigned to this plan.")

            # ---------- TEST CASE EXECUTION ----------

            st.subheader("🧪 Assigned Test Cases")

            if cases:

                display_cases = [
                    {
                        "Test Case": c["test_case_code"],
                        "Title": c["title"],
                        "Priority": c["priority"],
                        "Result": c["execution_status"] or "Not Run"
                    }
                    for c in cases
                ]

                st.dataframe(
                    pd.DataFrame(display_cases),
                    use_container_width=True,
                    hide_index=True
                )

                if selected_run["status"] == "In Progress":

                    case_options = {
                        c["id"]: (
                            f'{c["test_case_code"]} - {c["title"]}'
                        )
                        for c in cases
                    }

                    selected_case_id = st.selectbox(
                        "Choose Test Case to Execute",
                        list(case_options),
                        format_func=lambda x: case_options[x]
                    )

                    current_case = next(
                        c for c in cases
                        if c["id"] == selected_case_id
                    )

                    statuses = ["Pass", "Fail", "Blocked"]

                    existing_status = current_case["execution_status"]

                    status_index = (
                        statuses.index(existing_status)
                        if existing_status in statuses else 0
                    )

                    with st.form("regression_result_form"):

                        result_status = st.selectbox(
                            "Execution Result",
                            statuses,
                            index=status_index
                        )

                        actual_result = st.text_area(
                            "Actual Result",
                            value=current_case["actual_result"] or ""
                        )

                        executed_by = st.text_input(
                            "Tester Name",
                            value=current_case["executed_by"] or ""
                        )

                        save_result = st.form_submit_button(
                            "Save Regression Result",
                            type="primary"
                        )

                        if save_result:

                            if not executed_by.strip():
                                st.error("Enter tester name.")

                            else:

                                db.save_regression_result(
                                    selected_run_id,
                                    selected_case_id,
                                    result_status,
                                    actual_result,
                                    executed_by
                                )

                                st.success(
                                    "Regression result saved!"
                                )

                                st.rerun()

                    st.divider()

                    if st.button(
                        "Complete Regression Run",
                        type="primary"
                    ):

                        try:

                            db.complete_regression_run(
                                selected_run_id
                            )

                            st.success(
                                "Regression run completed successfully!"
                            )

                            st.rerun()

                        except ValueError as error:
                            st.warning(str(error))

                else:
                    st.success(
                        "This regression run is completed and "
                        "its results are preserved."
                    )

            else:
                st.warning("No assigned test cases found.")

        else:
            st.info("No regression runs created yet.")

        # ---------- BUILD COMPARISON ----------

        st.divider()

        st.subheader("📈 Build-wise Regression Comparison")

        if runs:

            history_plan_options = {
                p["id"]: f'{p["plan_code"]} - {p["name"]}'
                for p in plans
            }

            if history_plan_options:

                compare_plan = st.selectbox(
                    "Choose Test Plan for Comparison",
                    list(history_plan_options),
                    format_func=lambda x: history_plan_options[x]
                )

                history = [
                    r for r in runs
                    if r["plan_id"] == compare_plan
                    and r["status"] == "Completed"
                ]

                history = sorted(
                    history,
                    key=lambda x: x["id"]
                )

                if history:

                    comparison = pd.DataFrame([
                        {
                            "Run": r["run_code"],
                            "Build": r["build_version"],
                            "Passed": r["passed"],
                            "Failed": r["failed"],
                            "Blocked": r["blocked"],
                            "Pass Rate": round(
                                r["passed"] / r["executed_cases"] * 100,
                                1
                            ) if r["executed_cases"] else 0
                        }
                        for r in history
                    ])

                    st.dataframe(
                        comparison,
                        use_container_width=True,
                        hide_index=True
                    )

                    chart_data = comparison.set_index("Run")[
                        ["Passed", "Failed", "Blocked"]
                    ]

                    st.write("Regression Results by Build")
                    st.bar_chart(chart_data)

                else:
                    st.info(
                        "Complete at least one regression run "
                        "to see build comparisons."
                    )

    except Exception as error:
        st.error(f"Regression Testing Error: {error}")

# ========== QA ANALYTICS ==========

elif page == "QA Analytics":

    st.title("📊 QA Analytics & Reports")

    st.caption(
        "Game quality, defect intelligence and regression performance."
    )

    try:

        overview = db.get_qa_overview()

        # ---------- OVERVIEW ----------

        st.subheader("Quality Overview")

        c1, c2, c3 = st.columns(3)

        c1.metric(
            "Test Cases",
            overview["total_test_cases"]
        )

        c2.metric(
            "Total Bugs",
            overview["total_bugs"]
        )

        c3.metric(
            "Open Bugs",
            overview["open_bugs"]
        )

        c4, c5, c6 = st.columns(3)

        c4.metric(
            "Critical Open Bugs",
            overview["active_critical_bugs"]
        )

        c5.metric(
            "Regression Runs",
            overview["total_regression_runs"]
        )

        c6.metric(
            "Completed Runs",
            overview["completed_runs"]
        )

        st.divider()

        # ---------- REGRESSION OVERVIEW ----------

        st.subheader("Regression Performance")

        total_regression = (
            overview["regression_passed"]
            + overview["regression_failed"]
        )

        regression_pass_rate = (
            round(
                overview["regression_passed"]
                / total_regression * 100, 1
            )
            if total_regression else 0
        )

        a, b, c = st.columns(3)

        a.metric(
            "Passed Regression Tests",
            overview["regression_passed"]
        )

        b.metric(
            "Failed Regression Tests",
            overview["regression_failed"]
        )

        c.metric(
            "Regression Pass Rate",
            f"{regression_pass_rate}%"
        )

        st.divider()

        # ---------- DEFECT ANALYTICS ----------

        st.subheader("Defect Intelligence")

        left, right = st.columns(2)

        severity = db.get_bug_severity_analytics()

        with left:

            st.write("Bugs by Severity")

            severity_order = [
                "Critical", "High", "Medium", "Low"
            ]

            severity_df = pd.DataFrame(
                severity,
                columns=["severity", "total"]
            )

            if severity:
                severity_df = (
                    severity_df
                    .set_index("severity")
                    .reindex(severity_order, fill_value=0)
                )

                st.bar_chart(severity_df)

            else:
                st.info("No defect records available.")

        status = db.get_bug_status_analytics()

        with right:

            st.write("Bugs by Status")

            status_df = pd.DataFrame(status)

            if not status_df.empty:

                status_df = (
                    status_df
                    .set_index("status")
                    .reindex(
                        ["Open", "In Progress", "Fixed", "Closed"],
                        fill_value=0
                    )
                )

                st.bar_chart(status_df)

            else:
                st.info("No bug status data available.")

        st.divider()

        # ---------- DEFECT TRENDS ----------

        st.subheader("📈 Defect Trends – Last 30 Days")

        trends = db.get_bug_trend_analytics()

        trend_df = pd.DataFrame(trends)

        if not trend_df.empty:

            trend_df["report_date"] = pd.to_datetime(
                trend_df["report_date"]
            )

            trend_df = trend_df.set_index("report_date")

            st.line_chart(
                trend_df[["new_bugs"]]
            )

        else:
            st.info(
                "No defects were reported during the last 30 days."
            )

        st.divider()

        # ---------- REGRESSION REPORTS ----------

        st.subheader("Build-wise Regression Reports")

        regression = db.get_regression_build_analytics()

        regression_df = pd.DataFrame(regression)

        if not regression_df.empty:

            st.dataframe(
                regression_df,
                use_container_width=True,
                hide_index=True
            )

            st.download_button(
                "⬇️ Download Regression Report",
                regression_df.to_csv(index=False).encode("utf-8"),
                file_name="gametesthub_regression_report.csv",
                mime="text/csv"
            )

        else:
            st.info("No regression runs available.")

        st.divider()

        # ---------- PLAN COVERAGE ----------

        st.subheader("Test Plan Execution Coverage")

        coverage = db.get_test_plan_coverage_analytics()

        coverage_df = pd.DataFrame(coverage)

        if not coverage_df.empty:

            st.dataframe(
                coverage_df,
                use_container_width=True,
                hide_index=True
            )

            st.download_button(
                "⬇️ Download Test Coverage Report",
                coverage_df.to_csv(index=False).encode("utf-8"),
                file_name="gametesthub_test_coverage.csv",
                mime="text/csv"
            )

        else:
            st.info("No test plans available.")

    except Exception as error:

        st.error(f"QA Analytics Error: {error}")
