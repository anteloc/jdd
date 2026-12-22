from collections.abc import Callable

from typesafe_sdk import Noul, TypeSafeClient


def assert_meaning(doc: str, *questions: Noul, threshold: float = 0.7) -> None:
    """Assert that Jev answers yes to every question about `doc`.

    `doc` is the document's full text, and `threshold` the lowest
    probability of yes (0 to 1) that passes.
    """
    __tracebackhide__ = True  # pytest then points at the failing doc test

    _assert_answers(
        doc,
        questions,
        passes=lambda noul: noul >= threshold,
        expected=f">= {threshold}",
        failure="Document does not have the expected meaning",
    )


def assert_not_meaning(doc: str, *questions: Noul, threshold: float = 0.3) -> None:
    """Assert that Jev answers no to every question about `doc`.

    `doc` is the document's full text, and `threshold` the highest
    probability of yes (0 to 1) that passes.
    """
    __tracebackhide__ = True

    _assert_answers(
        doc,
        questions,
        passes=lambda noul: noul <= threshold,
        expected=f"<= {threshold}",
        failure="Document has a meaning it should not have",
    )


def _assert_answers(
    doc: str,
    questions: tuple[Noul, ...],
    passes: Callable[[float], bool],
    expected: str,
    failure: str,
) -> None:
    __tracebackhide__ = True

    asked = {str(i): question for i, question in enumerate(questions)}
    with TypeSafeClient() as client:
        response = client.system_one(state={"document": doc}, questions=asked)

    failures = [
        f"  question:  {question.instructions}\n"
        f"  expected:  {expected}\n"
        f"  actual:    {response.nouls[name].noul} ({response.model})"
        for name, question in asked.items()
        if not passes(response.nouls[name].noul)
    ]
    assert not failures, f"{failure}\n" + "\n\n".join(failures)
