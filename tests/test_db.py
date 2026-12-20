
from unittest.mock import patch
from types import SimpleNamespace
import db


def test_dashboard_statistics():
    with patch(
        "db.fetch_one",
        side_effect=[
            {"total": 5},
            {
                "total": 4,
                "passed": 2,
                "failed": 1,
                "blocked": 1
            },
            {"total": 3, "open_bugs": 2}
        ]
    ):
        result = db.get_dashboard_stats()

    assert result["test_cases"] == 5
    assert result["executions"] == 4
    assert result["passed"] == 2
    assert result["failed"] == 1
    assert result["blocked"] == 1
    assert result["bugs"] == 3
    assert result["open_bugs"] == 2


def test_add_test_case():
    fake_id = SimpleNamespace(hex="abcdef123456")

    with patch("db.execute_query") as execute:
        with patch("db.uuid4", return_value=fake_id):
            db.add_test_case(
                "Player Login",
                "Test login",
                "Account exists",
                "Enter credentials",
                "Login successful",
                "High"
            )

    query, params = execute.call_args.args

    assert "INSERT INTO test_cases" in query
    assert params[0] == "TC-ABCDEF12"
    assert params[1] == "Player Login"


def test_update_test_case():
    with patch("db.execute_query") as execute:
        db.update_test_case(
            1, "Updated Login", "Description",
            "Precondition", "Steps", "Expected", "High"
        )

    query, params = execute.call_args.args

    assert "UPDATE test_cases" in query
    assert params[0] == "Updated Login"
    assert params[-1] == 1


def test_delete_test_case():
    with patch("db.execute_query") as execute:
        db.delete_test_case(1)

    query, params = execute.call_args.args

    assert "DELETE FROM test_cases" in query
    assert params == (1,)


def test_add_test_result():
    with patch("db.execute_query") as execute:
        db.add_test_result(
            1, "Pass", "Login successful", "Aneesh"
        )

    query, params = execute.call_args.args

    assert "INSERT INTO test_results" in query
    assert params == (
        1, "Pass", "Login successful", "Aneesh"
    )


def test_add_bug_report():
    fake_id = SimpleNamespace(hex="12345678abcdef")

    with patch("db.execute_query") as execute:
        with patch("db.uuid4", return_value=fake_id):
            db.add_bug_report(
                "Pause Menu Freeze",
                "Game stops responding",
                "Open pause menu",
                "Menu should open",
                "Game freezes",
                "High",
                1
            )

    query, params = execute.call_args.args

    assert "INSERT INTO bug_reports" in query
    assert params[0] == "BUG-12345678"
    assert params[1] == "Pause Menu Freeze"


def test_update_bug_report():
    with patch("db.execute_query") as execute:
        db.update_bug_report(
            2, "Updated bug", "Description",
            "Steps", "Expected", "Actual",
            "Critical", "In Progress", 1
        )

    query, params = execute.call_args.args

    assert "UPDATE bug_reports" in query
    assert params[0] == "Updated bug"
    assert params[-1] == 2


def test_update_bug_status():
    with patch("db.execute_query") as execute:
        db.update_bug_status(2, "Fixed")

    query, params = execute.call_args.args

    assert "UPDATE bug_reports" in query
    assert params == ("Fixed", 2)


def test_delete_bug_report():
    with patch("db.execute_query") as execute:
        db.delete_bug_report(2)

    query, params = execute.call_args.args

    assert "DELETE FROM bug_reports" in query
    assert params == (2,)

from types import SimpleNamespace
from unittest.mock import patch
import db


def test_create_test_plan():

    fake_id = SimpleNamespace(hex="12345678abcdef")

    with patch("db.execute_query", return_value=5) as execute:
        with patch("db.uuid4", return_value=fake_id):

            result = db.create_test_plan(
                "Xbox Testing",
                "Racing Game",
                "Xbox",
                "1.0.0",
                "Functionality testing"
            )

    query, params = execute.call_args.args

    assert result == 5
    assert "INSERT INTO test_plans" in query
    assert params[0] == "TP-12345678"
    assert params[1] == "Xbox Testing"


def test_update_test_plan_status():

    with patch("db.execute_query") as execute:

        db.update_test_plan_status(5, "Active")

    query, params = execute.call_args.args

    assert "UPDATE test_plans" in query
    assert params == ("Active", 5)


def test_remove_test_plan_case():

    with patch("db.execute_query") as execute:

        db.remove_test_plan_case(5, 2)

    query, params = execute.call_args.args

    assert "DELETE FROM test_plan_cases" in query
    assert params == (5, 2)
