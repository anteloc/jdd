from pathlib import Path

from jdd import assert_meaning, assert_not_meaning, section
from typesafe_sdk import Noul

README = (Path(__file__).parents[1] / "README.md").read_text()


def test_introduces_the_project():
    assert_meaning(
        README,
        Noul(instructions="Does the document explain what problem JDD solves?"),
        Noul(instructions="Does the document explain what Jev is?"),
        Noul(instructions="Does the document say that the project is at an early stage?"),
    )


def test_installs_with_one_command_each_for_package_and_skill():
    install = section(README, "Install")

    assert 'uv add --dev "jdd @ git+https://github.com/anteloc/jdd"' in install
    assert "npx skills add anteloc/jdd --skill jdd" in install
    assert_meaning(
        install,
        Noul(instructions="Does the document explain what the skill is for?"),
        Noul(instructions="Does the document say which Python version is needed?"),
        Noul(instructions="Does the document say where to get an API key?"),
    )


def test_only_contributors_clone_the_repository():
    assert README.count("git clone") == 1
    assert "git@github.com" not in README  # cloning must not need an SSH key
    assert "git clone" in section(README, "Development")


def test_quick_start_gets_a_first_test_running():
    assert_meaning(
        section(README, "Quick start"),
        Noul(instructions="Does the document show a complete example of a doc test?"),
        Noul(instructions="Does the document explain how to run doc tests?"),
        Noul(instructions="Does the document show what a failed doc test reports?"),
        Noul(instructions="Does the document explain how to have an AI agent use JDD?"),
    )


def test_covers_everyday_use():
    assert_meaning(
        README,
        Noul(instructions="Does the document explain how to test a single section of a document?"),
        Noul(instructions="Does the document explain how to check that a document does not say something?"),
        Noul(instructions="Does the document warn that tested documents are sent to an external API?"),
    )


def test_helps_contributors():
    assert_meaning(
        section(README, "Development"),
        Noul(instructions="Does the document explain how to run the project's unit tests?"),
        Noul(instructions="Does the document explain how to run the project's own doc tests?"),
    )


def test_states_the_licenses():
    licenses = section(README, "License")

    assert "AGPL-3.0" in licenses
    assert "CC BY-SA 4.0" in licenses


def test_does_not_mislead():
    assert_not_meaning(
        README,
        Noul(instructions="Does the document say that JDD can be installed from PyPI?"),
        Noul(instructions="Is the document addressed to AI agents instead of human developers?"),
        Noul(instructions="Does the document claim that a passing doc test proves that a document is true?"),
    )
