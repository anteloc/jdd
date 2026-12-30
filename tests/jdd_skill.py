from pathlib import Path

from jdd import assert_meaning, assert_not_meaning, section
from typesafe_sdk import Noul

SKILL = (Path(__file__).parents[1] / "skills/jdd/SKILL.md").read_text()


def test_teaches_the_loop():
    assert_meaning(
        SKILL,
        Noul(instructions="Does the document tell the reader to write the test before writing the documentation?"),
        Noul(instructions="Does the document tell the reader to see the test fail before writing the documentation?"),
        Noul(instructions="Does the document explain how to run doc tests with the `jdd` command?"),
        Noul(instructions="Does the document tell the reader to fix the documentation when a doc test fails?"),
    )


def test_teaches_how_to_ask():
    assert_meaning(
        SKILL,
        Noul(instructions="Does the document tell the reader to check only one condition per question?"),
        Noul(instructions="Does the document tell the reader to ask all the questions about a document in a single call?"),
        Noul(instructions="Does the document show how to assert that a document should not mean something?"),
        Noul(instructions="Does the document explain what a probability between 0.3 and 0.7 means?"),
    )


def test_teaches_how_to_test_parts():
    assert_meaning(
        section(SKILL, "JDD: TDD for documentation", "Test part of a document"),
        Noul(instructions="Does the document explain how to test a single section of a Markdown document?"),
        Noul(instructions="Does the document explain how to test a range of lines?"),
        Noul(instructions="Does the document explain how to test the text between two character positions?"),
        Noul(instructions="Does the document recommend selecting by section over selecting by line number?"),
    )


def test_teaches_how_to_check_structure():
    assert_meaning(
        section(SKILL, "Test part of a document", "Check the structure"),
        Noul(instructions="Does the document say that a test fails when an expected section is missing?"),
        Noul(instructions="Does the document tell the reader to add a missing section to the documentation?"),
        Noul(instructions="Does the document tell the reader to select parts inside the test functions?"),
    )


def test_warns_about_the_risks():
    assert_meaning(
        SKILL,
        Noul(instructions="Does the document warn that tested documents are sent to an external API?"),
    )


def test_leaves_installing_to_the_user():
    assert "uv add" not in SKILL
    assert "pip install" not in SKILL
    assert_meaning(
        SKILL,
        Noul(instructions="Does the document tell the reader to ask the user for help if the `jdd` command is missing?"),
    )


def test_gives_no_harmful_advice():
    assert_not_meaning(
        SKILL,
        Noul(instructions="Does the document recommend loosening the threshold so that a failing test passes?"),
        Noul(instructions="Does the document recommend asking Jev to count things or compare numbers?"),
    )
