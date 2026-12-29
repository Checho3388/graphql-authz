"""Run each framework example; frameworks that aren't installed are skipped."""
import importlib.util
from pathlib import Path

import pytest

EXAMPLES = Path(__file__).parent.parent / "examples"


def load_example(name: str):
    spec = importlib.util.spec_from_file_location(name, EXAMPLES / f"{name}_example.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def errors_and_data(result):
    # Ariadne returns (success, dict); Graphene and Strawberry return a result object.
    if isinstance(result, tuple):
        return [e["message"] for e in result[1].get("errors", [])], result[1]["data"]
    return [e.message for e in result.errors or []], result.data


@pytest.mark.parametrize("framework", ["graphene", "ariadne", "strawberry"])
def test_framework_example(framework):
    pytest.importorskip(framework)
    execute = load_example(framework).execute

    assert errors_and_data(execute("{ hello }", "guest")) == ([], {"hello": "world"})
    assert errors_and_data(execute("{ secret }", "admin")) == ([], {"secret": "42"})
    assert errors_and_data(execute("{ s: secret }", "guest")) == (["guest can not query secret"], {"s": None})
