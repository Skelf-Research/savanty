"""Tests for the CLI interface."""

from unittest.mock import patch

from click.testing import CliRunner

from savanty.cli import main
from savanty.solver import ProblemSolverResult


def test_cli_help():
    """Test that the CLI provides help text."""
    runner = CliRunner()
    result = runner.invoke(main, ["--help"])
    assert result.exit_code == 0
    assert "Usage:" in result.output
    assert "Savanty CLI" in result.output


def test_cli_without_args():
    """Test that the CLI shows basic info when run without args."""
    runner = CliRunner()
    result = runner.invoke(main)
    assert result.exit_code == 0
    assert "Savanty" in result.output
    assert "optimization problem solver" in result.output


@patch("savanty.cli.solve_optimization_problem")
def test_cli_with_problem(mock_solve):
    """Test that the CLI can solve a problem."""
    # Mock the solver to return a successful result
    mock_result = ProblemSolverResult(solution="Solution found")
    mock_solve.return_value = mock_result

    runner = CliRunner()
    result = runner.invoke(main, ["-p", "Minimize x+y subject to x>=0, y>=0"])

    assert result.exit_code == 0
    assert "Solution found" in result.output
    mock_solve.assert_called_once_with("Minimize x+y subject to x>=0, y>=0", "")


@patch("savanty.cli.solve_optimization_problem")
def test_cli_with_invalid_problem(mock_solve):
    """Test that the CLI handles invalid problems gracefully."""
    # Mock the solver to return an error result
    mock_result = ProblemSolverResult(error="Invalid problem")
    mock_solve.return_value = mock_result

    runner = CliRunner()
    result = runner.invoke(main, ["-p", "This is not a valid optimization problem"])

    assert result.exit_code == 1
    assert "Error:" in result.output


@patch("savanty.cli.solve_optimization_problem")
def test_cli_with_needs_info_problem(mock_solve):
    """Test that the CLI handles problems that need more info."""
    # Mock the solver to first return needs more info, then a solution
    mock_result1 = ProblemSolverResult(needs_more_info=True, questions=["What is the objective?"])
    mock_result2 = ProblemSolverResult(solution="Solution found")

    mock_solve.side_effect = [mock_result1, mock_result2]

    runner = CliRunner()
    result = runner.invoke(main, ["-p", "Solve something"], input="Minimize x\n")

    assert result.exit_code == 0
    assert "I need more information" in result.output
    assert "Solution found" in result.output
    assert mock_solve.call_count == 2


def test_resolve_frontend_file_stays_inside_dist(tmp_path):
    """Paths outside the frontend build directory are never served."""
    from savanty.cli import resolve_frontend_file

    dist = tmp_path / "dist"
    (dist / "assets").mkdir(parents=True)
    (dist / "index.html").write_text("index")
    (dist / "assets" / "app.js").write_text("js")
    (tmp_path / "secret.txt").write_text("outside")
    (tmp_path / "dist-other").mkdir()
    (tmp_path / "dist-other" / "x.txt").write_text("sibling")

    assert resolve_frontend_file(dist, "assets/app.js") == (dist / "assets" / "app.js").resolve()
    assert resolve_frontend_file(dist, "index.html") == (dist / "index.html").resolve()
    assert resolve_frontend_file(dist, "../secret.txt") is None
    assert resolve_frontend_file(dist, "../dist-other/x.txt") is None
    assert resolve_frontend_file(dist, str(tmp_path / "secret.txt")) is None
    assert resolve_frontend_file(dist, "assets") is None
    assert resolve_frontend_file(dist, "missing.js") is None


@patch("savanty.cli.uvicorn.run")
@patch("savanty.cli.create_app")
def test_cli_web_binds_loopback_by_default(mock_create_app, mock_run, monkeypatch):
    """The web server listens on 127.0.0.1 unless --host is given."""
    runner = CliRunner()
    result = runner.invoke(main, ["--web"])
    assert result.exit_code == 0
    assert mock_run.call_args.kwargs["host"] == "127.0.0.1"

    result = runner.invoke(main, ["--web", "--host", "0.0.0.0"])
    assert result.exit_code == 0
    assert mock_run.call_args.kwargs["host"] == "0.0.0.0"
    assert "Warning" in result.output
