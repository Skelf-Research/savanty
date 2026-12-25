"""Check the published benchmark labels and witnesses without calling an LLM."""

import json

import pytest

from benchmark.build_dataset import PROBLEMS_DIR
from benchmark.reference import ground_truth
from benchmark.verify import verify

PROBLEMS = sorted(PROBLEMS_DIR.glob("*.json"))
assert PROBLEMS, f"No benchmark problems found in {PROBLEMS_DIR}"


@pytest.mark.parametrize(
    "path",
    [
        pytest.param(
            path, id=path.stem, marks=pytest.mark.slow if path.name.startswith("xl_") else ()
        )
        for path in PROBLEMS
    ],
)
def test_benchmark_ground_truth(path):
    spec = json.loads(path.read_text(encoding="utf-8"))
    truth = ground_truth(spec)
    assert truth["feasible"] is spec["feasible"]
    assert truth["optimal_value"] == spec["optimal_value"]

    if spec["feasible"]:
        result = verify(spec, spec["_reference_witness"])
        assert result.feasible, result.violations
        assert result.objective == spec["optimal_value"]
