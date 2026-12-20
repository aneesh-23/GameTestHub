
import mysql.connector
import streamlit as st
from uuid import uuid4


# ========== DATABASE CONNECTION ==========

def get_connection():
    return mysql.connector.connect(
        **dict(st.secrets["database"])
    )


# ========== DATABASE HELPERS ==========

def fetch_all(query, params=()):
    connection = get_connection()
    cursor = connection.cursor(dictionary=True)

    try:
        cursor.execute(query, params)
        return cursor.fetchall()
    finally:
        cursor.close()
        connection.close()


def fetch_one(query, params=()):
    connection = get_connection()
    cursor = connection.cursor(dictionary=True)

    try:
        cursor.execute(query, params)
        return cursor.fetchone()
    finally:
        cursor.close()
        connection.close()


def execute_query(query, params=()):
    connection = get_connection()
    cursor = connection.cursor()

    try:
        cursor.execute(query, params)
        connection.commit()
        return cursor.lastrowid
    except Exception:
        connection.rollback()
        raise
    finally:
        cursor.close()
        connection.close()


# ========== DASHBOARD ==========

def get_dashboard_stats():

    cases = fetch_one("""
        SELECT COUNT(*) AS total
        FROM test_cases
    """)

    results = fetch_one("""
        SELECT
            COUNT(*) AS total,
            COALESCE(SUM(execution_status = 'Pass'), 0) AS passed,
            COALESCE(SUM(execution_status = 'Fail'), 0) AS failed,
            COALESCE(SUM(execution_status = 'Blocked'), 0) AS blocked
        FROM test_results
    """)

    bugs = fetch_one("""
        SELECT
            COUNT(*) AS total,
            COALESCE(SUM(status = 'Open'), 0) AS open_bugs
        FROM bug_reports
    """)

    return {
        "test_cases": cases["total"],
        "executions": results["total"],
        "passed": results["passed"],
        "failed": results["failed"],
        "blocked": results["blocked"],
        "bugs": bugs["total"],
        "open_bugs": bugs["open_bugs"]
    }


# ========== TEST CASES ==========

def get_test_cases():
    return fetch_all("""
        SELECT
            id,
            test_case_code,
            title,
            description,
            preconditions,
            steps_to_reproduce,
            expected_result,
            priority,
            created_at
        FROM test_cases
        ORDER BY id DESC
    """)


def add_test_case(
    title, description, preconditions,
    steps, expected, priority
):
    code = "TC-" + uuid4().hex[:8].upper()

    execute_query("""
        INSERT INTO test_cases (
            test_case_code,
            title,
            description,
            preconditions,
            steps_to_reproduce,
            expected_result,
            priority
        )
        VALUES (%s, %s, %s, %s, %s, %s, %s)
    """, (
        code, title, description, preconditions,
        steps, expected, priority
    ))


def update_test_case(
    case_id, title, description, preconditions,
    steps, expected, priority
):
    execute_query("""
        UPDATE test_cases
        SET title = %s,
            description = %s,
            preconditions = %s,
            steps_to_reproduce = %s,
            expected_result = %s,
            priority = %s
        WHERE id = %s
    """, (
        title, description, preconditions,
        steps, expected, priority, case_id
    ))


def delete_test_case(case_id):
    execute_query("""
        DELETE FROM test_cases
        WHERE id = %s
    """, (case_id,))


# ========== TEST EXECUTION ==========

def get_test_results():
    return fetch_all("""
        SELECT
            r.id,
            t.test_case_code,
            t.title,
            r.execution_status,
            r.actual_result,
            r.executed_by,
            r.executed_at
        FROM test_results r
        JOIN test_cases t
            ON r.test_case_id = t.id
        ORDER BY r.id DESC
    """)


def add_test_result(
    test_case_id, status, actual_result, executed_by
):
    execute_query("""
        INSERT INTO test_results (
            test_case_id,
            execution_status,
            actual_result,
            executed_by
        )
        VALUES (%s, %s, %s, %s)
    """, (
        test_case_id, status, actual_result, executed_by
    ))


# ========== BUG REPORTS ==========

def get_bug_reports():
    return fetch_all("""
        SELECT
            b.id,
            b.bug_code,
            b.title,
            b.description,
            b.steps_to_reproduce,
            b.expected_result,
            b.actual_result,
            b.severity,
            b.status,
            b.test_case_id,
            b.created_at,
            t.test_case_code
        FROM bug_reports b
        LEFT JOIN test_cases t
            ON b.test_case_id = t.id
        ORDER BY b.id DESC
    """)


def add_bug_report(
    title, description, steps,
    expected, actual, severity, test_case_id
):
    code = "BUG-" + uuid4().hex[:8].upper()

    execute_query("""
        INSERT INTO bug_reports (
            bug_code,
            title,
            description,
            steps_to_reproduce,
            expected_result,
            actual_result,
            severity,
            test_case_id
        )
        VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
    """, (
        code, title, description, steps,
        expected, actual, severity, test_case_id
    ))


def update_bug_status(bug_id, status):
    execute_query("""
        UPDATE bug_reports
        SET status = %s
        WHERE id = %s
    """, (status, bug_id))


def update_bug_report(
    bug_id, title, description, steps,
    expected, actual, severity, status, test_case_id
):
    execute_query("""
        UPDATE bug_reports
        SET title = %s,
            description = %s,
            steps_to_reproduce = %s,
            expected_result = %s,
            actual_result = %s,
            severity = %s,
            status = %s,
            test_case_id = %s
        WHERE id = %s
    """, (
        title, description, steps, expected,
        actual, severity, status, test_case_id, bug_id
    ))


def delete_bug_report(bug_id):
    execute_query("""
        DELETE FROM bug_reports
        WHERE id = %s
    """, (bug_id,))


# ========== TEST PLAN MANAGEMENT ==========

def get_test_plans():
    return fetch_all("""
        SELECT
            p.id,
            p.plan_code,
            p.name,
            p.game_title,
            p.platform,
            p.build_version,
            p.description,
            p.status,
            p.created_at,
            (
                SELECT COUNT(*)
                FROM test_plan_cases pc
                WHERE pc.plan_id = p.id
            ) AS total_test_cases
        FROM test_plans p
        ORDER BY p.id DESC
    """)


def create_test_plan(
    name, game_title, platform, build_version, description
):
    code = "TP-" + uuid4().hex[:8].upper()

    return execute_query("""
        INSERT INTO test_plans (
            plan_code,
            name,
            game_title,
            platform,
            build_version,
            description
        )
        VALUES (%s, %s, %s, %s, %s, %s)
    """, (
        code, name, game_title,
        platform, build_version, description
    ))


def update_test_plan_status(plan_id, status):
    execute_query("""
        UPDATE test_plans
        SET status = %s
        WHERE id = %s
    """, (status, plan_id))


def get_test_plan_cases(plan_id):
    return fetch_all("""
        SELECT
            tc.id,
            tc.test_case_code,
            tc.title,
            tc.priority,
            tc.created_at
        FROM test_plan_cases pc
        JOIN test_cases tc
            ON pc.test_case_id = tc.id
        WHERE pc.plan_id = %s
        ORDER BY tc.id DESC
    """, (plan_id,))


def add_test_plan_cases(plan_id, test_case_ids):
    if not test_case_ids:
        return

    connection = get_connection()
    cursor = connection.cursor()

    try:
        cursor.executemany("""
            INSERT IGNORE INTO test_plan_cases (
                plan_id, test_case_id
            )
            VALUES (%s, %s)
        """, [
            (plan_id, case_id)
            for case_id in test_case_ids
        ])

        connection.commit()

    except Exception:
        connection.rollback()
        raise

    finally:
        cursor.close()
        connection.close()


def remove_test_plan_case(plan_id, test_case_id):
    execute_query("""
        DELETE FROM test_plan_cases
        WHERE plan_id = %s AND test_case_id = %s
    """, (plan_id, test_case_id))
