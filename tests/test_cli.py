import sys

import pytest

pytest_plugins = ["pytester"]


@pytest.fixture
def jdd(pytester):
    """Run the `jdd` command in a project with doc tests and one broken unit test."""
    pytester.makepyfile(
        jdd_guide="""
            def test_good(): pass
            def test_bad(): assert False
        """,
        test_code="def test_unit(): assert False",
    )
    return lambda *args: pytester.run(sys.executable, "-m", "jdd.cli", *args)


def test_runs_doc_tests_only(jdd):
    result = jdd()

    result.assert_outcomes(passed=1, failed=1, warnings=0)
    assert result.ret == pytest.ExitCode.TESTS_FAILED


def test_passes_arguments_on_to_pytest(jdd):
    result = jdd("jdd_guide.py", "-k", "good")

    result.assert_outcomes(passed=1, deselected=1)
    assert result.ret == pytest.ExitCode.OK
