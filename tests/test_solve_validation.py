"""The solver should receive only meaningful, trimmed problem descriptions."""

from unittest.mock import patch

import pytest
from fastapi.testclient import TestClient

from savanty.cli import create_app
from savanty.solver import ProblemSolverResult


@pytest.mark.parametrize("description", ["         x", " 123456789 ", " " * 10, None])
def test_invalid_description_never_reaches_solver(description):
    with (
        patch("savanty.cli.solve_optimization_problem") as solve,
        TestClient(create_app()) as client,
    ):
        solve.return_value = ProblemSolverResult(solution="assign(a, b)")
        response = client.post("/solve", json={"problem_description": description})
        assert response.status_code == 422
        solve.assert_not_called()


@pytest.mark.parametrize("description", ["Schedule 3 nurses", "1234567890"])
def test_valid_description_is_trimmed(description):
    with (
        patch("savanty.cli.solve_optimization_problem") as solve,
        TestClient(create_app()) as client,
    ):
        solve.return_value = ProblemSolverResult(solution="assign(a, b)")
        response = client.post("/solve", json={"problem_description": f"  {description}  "})
        assert response.status_code == 200
        solve.assert_called_once_with(description, "")
