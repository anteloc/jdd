"""Real Jev API calls, skipped when TYPESAFE_API_KEY is not set."""

import os
from pathlib import Path

import pytest
from typesafe_sdk import Noul

from jdd import assert_meaning, assert_not_meaning

pytestmark = pytest.mark.skipif(
    not os.getenv("TYPESAFE_API_KEY"), reason="TYPESAFE_API_KEY is not set"
)

INSTALL_GUIDE = (Path(__file__).parent / "docs/install-guide.md").read_text()

COVERED = [
    Noul(instructions="Does the document explain how to install Acme?"),
    Noul(instructions="Does the document explain how to check that Acme works?"),
]
NOT_COVERED = [
    Noul(instructions="Does the document explain how to uninstall Acme?"),
    Noul(instructions="Does the document explain how to install Acme on Windows?"),
]


def test_passes_when_document_means_what_it_should():
    assert_meaning(INSTALL_GUIDE, *COVERED)
    assert_not_meaning(INSTALL_GUIDE, *NOT_COVERED)


def test_fails_when_document_lacks_the_meaning():
    with pytest.raises(AssertionError, match="does not have the expected meaning"):
        assert_meaning(INSTALL_GUIDE, *NOT_COVERED)


def test_fails_when_document_has_an_unwanted_meaning():
    with pytest.raises(AssertionError, match="has a meaning it should not have"):
        assert_not_meaning(INSTALL_GUIDE, *COVERED)
