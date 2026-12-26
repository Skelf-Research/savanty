"""HTTP contracts for the solver and service probes, without a model connection."""

import time
from unittest.mock import Mock

import pytest
from fastapi.testclient import TestClient

from savanty import __version__, cli
from savanty.solver import ProblemSolverResult

PROBLEM = {"problem_description": "Assign three tasks to two workers"}


@pytest.fixture
def solver(monkeypatch):
    solve = Mock(return_value=ProblemSolverResult(solution="assign(a, b)"))
    monkeypatch.setattr(cli, "solve_optimization_problem", solve)
    return solve


@pytest.fixture
def client(solver):
    with TestClient(cli.create_app()) as client:
        yield client


def test_solve_passes_additional_info(client, solver):
    response = client.post("/solve", json={**PROBLEM, "additional_info": "No overtime"})
    assert response.status_code == 200
    assert response.json()["solution"] == "assign(a, b)"
    solver.assert_called_once_with(PROBLEM["problem_description"], "No overtime")


def test_unsuitable_problem(client, solver):
    solver.return_value = ProblemSolverResult(not_suitable=True, suggested_tool="spreadsheet")
    response = client.post("/solve", json=PROBLEM)
    assert response.status_code == 200
    assert response.json()["not_suitable"] is True
    assert response.json()["suggested_tool"] == "spreadsheet"


def test_clarification_questions(client, solver):
    questions = ["How long does each task take?"]
    solver.return_value = ProblemSolverResult(needs_more_info=True, questions=questions)
    response = client.post("/solve", json=PROBLEM)
    assert response.status_code == 200
    assert response.json()["needs_more_info"] is True
    assert response.json()["questions"] == questions


def test_solver_error(client, solver):
    solver.return_value = ProblemSolverResult(error="No feasible assignment")
    response = client.post("/solve", json=PROBLEM)
    assert response.status_code == 400
    assert response.json()["detail"]["error"] == "No feasible assignment"


def test_solver_timeout(client, solver, monkeypatch):
    monkeypatch.setattr(cli, "SOLVE_TIMEOUT", 0.05)
    solver.side_effect = lambda *_: time.sleep(0.2)
    assert client.post("/solve", json=PROBLEM).status_code == 408


def test_short_problem_rejected_before_solving(client, solver):
    response = client.post("/solve", json={"problem_description": "123456789"})
    assert response.status_code == 422
    solver.assert_not_called()


def test_health_and_readiness(client, monkeypatch):
    monkeypatch.delenv("OPENAI_API_KEY", raising=False)
    health = client.get("/health")
    assert health.status_code == 200
    assert health.json()["version"] == __version__
    assert client.get("/ready").status_code == 503

    monkeypatch.setenv("OPENAI_API_KEY", "test-only")
    assert client.get("/ready").status_code == 200
