from types import SimpleNamespace

import pytest
from typesafe_sdk import Noul, TypeSafeClient, TypeSafeError

from jdd import assert_meaning, assert_not_meaning

DOC = "# Acme\n\nRun `brew install acme` to install Acme."
INSTALL = Noul(instructions="Does the document explain how to install Acme?")
UPDATE = Noul(instructions="Does the document explain how to update Acme?")
UNINSTALL = Noul(instructions="Does the document explain how to uninstall Acme?")


@pytest.fixture
def jev(monkeypatch):
    """Offline Jev: answers questions in order with `jev.nouls` and records each request."""
    fake = SimpleNamespace(nouls=[], requests=[])

    def system_one(self, state, questions):
        fake.requests.append((state, list(questions.values())))
        answers = zip(questions, fake.nouls, strict=True)
        return SimpleNamespace(
            model="jev-test",
            nouls={name: SimpleNamespace(noul=noul) for name, noul in answers},
        )

    monkeypatch.setenv("TYPESAFE_API_KEY", "test-key")
    monkeypatch.setattr(TypeSafeClient, "system_one", system_one)
    return fake


@pytest.mark.parametrize("noul", [0.8, 0.95])
def test_meaning_passes_when_answer_reaches_threshold(jev, noul):
    jev.nouls = [noul]

    assert_meaning(DOC, INSTALL, threshold=0.8)


def test_meaning_fails_when_answer_is_below_threshold(jev):
    jev.nouls = [0.12]

    with pytest.raises(AssertionError) as failure:
        assert_meaning(DOC, INSTALL, threshold=0.8)

    assert str(failure.value) == (
        "Document does not have the expected meaning\n"
        "  question:  Does the document explain how to install Acme?\n"
        "  expected:  >= 0.8\n"
        "  actual:    0.12 (jev-test)"
    )


@pytest.mark.parametrize("noul", [0.2, 0.05])
def test_not_meaning_passes_when_answer_stays_within_threshold(jev, noul):
    jev.nouls = [noul]

    assert_not_meaning(DOC, UNINSTALL, threshold=0.2)


def test_not_meaning_fails_when_answer_is_above_threshold(jev):
    jev.nouls = [0.98]

    with pytest.raises(AssertionError) as failure:
        assert_not_meaning(DOC, UNINSTALL, threshold=0.2)

    assert str(failure.value) == (
        "Document has a meaning it should not have\n"
        "  question:  Does the document explain how to uninstall Acme?\n"
        "  expected:  <= 0.2\n"
        "  actual:    0.98 (jev-test)"
    )


@pytest.mark.parametrize(
    ("assertion", "passing", "failing"),
    [(assert_meaning, 0.7, 0.69), (assert_not_meaning, 0.3, 0.31)],
)
def test_default_thresholds(jev, assertion, passing, failing):
    jev.nouls = [passing]
    assertion(DOC, INSTALL)

    jev.nouls = [failing]
    with pytest.raises(AssertionError):
        assertion(DOC, INSTALL)


@pytest.mark.parametrize(
    ("assertion", "noul"), [(assert_meaning, 1.0), (assert_not_meaning, 0.0)]
)
def test_asks_all_questions_about_the_full_document_in_one_request(
    jev, assertion, noul
):
    jev.nouls = [noul, noul]

    assertion(DOC, INSTALL, UPDATE)

    assert jev.requests == [({"document": DOC}, [INSTALL, UPDATE])]


def test_reports_every_failing_question_and_only_those(jev):
    jev.nouls = [0.99, 0.4, 0.01]

    with pytest.raises(AssertionError) as failure:
        assert_meaning(DOC, INSTALL, UPDATE, UNINSTALL)

    assert str(failure.value) == (
        "Document does not have the expected meaning\n"
        "  question:  Does the document explain how to update Acme?\n"
        "  expected:  >= 0.7\n"
        "  actual:    0.4 (jev-test)\n"
        "\n"
        "  question:  Does the document explain how to uninstall Acme?\n"
        "  expected:  >= 0.7\n"
        "  actual:    0.01 (jev-test)"
    )


@pytest.mark.parametrize("assertion", [assert_meaning, assert_not_meaning])
def test_asserting_nothing_is_an_error(monkeypatch, assertion):
    monkeypatch.setenv("TYPESAFE_API_KEY", "test-key")

    with pytest.raises(TypeSafeError, match="At least one question"):
        assertion(DOC)


@pytest.mark.parametrize("assertion", [assert_meaning, assert_not_meaning])
def test_api_errors_are_not_reported_as_wrong_meaning(jev, monkeypatch, assertion):
    def unavailable(self, state, questions):
        raise TypeSafeError("Jev is unavailable")

    monkeypatch.setattr(TypeSafeClient, "system_one", unavailable)

    with pytest.raises(TypeSafeError, match="Jev is unavailable"):
        assertion(DOC, INSTALL)
