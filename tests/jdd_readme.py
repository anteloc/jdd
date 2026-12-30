from pathlib import Path

from jdd import assert_meaning, assert_not_meaning, section
from typesafe_sdk import Noul

README = (Path(__file__).parents[1] / "README.md").read_text()
VERSION = "0.5.0"  # the release that the README installs


def test_introduces_the_project():
    assert_meaning(
        README,
        Noul(instructions="Does the document explain what problem JDD solves?"),
        Noul(instructions="Does the document explain what the skill is for?"),
    )


def test_is_written_for_humans_who_work_with_agents():
    assert_meaning(
        README,
        Noul(instructions="Does the document tell the reader to ask their AI agent to write documentation?"),
    )


def test_flowchart_shows_the_loop_that_agents_follow():
    flowchart = section(README, "How agents use it").partition("```mermaid")[2]

    assert_meaning(
        flowchart,
        Noul(instructions="Does the flowchart start with creating an empty document?"),
        Noul(instructions="Does the flowchart show a test failing before content is added to the document?"),
        Noul(instructions="Does the flowchart go back to changing the document while the tests don't pass?"),
        Noul(instructions="Does the flowchart go back to writing tests once the tests pass?"),
    )


def test_installs_the_same_release_of_package_and_skill():
    install = section(README, "Install")
    wheel = f"https://github.com/anteloc/jdd/releases/download/v{VERSION}/jdd-{VERSION}-py3-none-any.whl"
    skill = f"https://raw.githubusercontent.com/anteloc/jdd/v{VERSION}/skills/jdd/SKILL.md"

    assert f'uv add --dev "jdd @ {wheel}"' in install
    assert f'pip install "jdd @ {wheel}"' in install
    assert f'npx skills add "anteloc/jdd#v{VERSION}" --skill jdd' in install
    assert f"curl -fsSL --create-dirs -o .agents/skills/jdd/SKILL.md {skill}" in install
    assert "ln -sfn ../../.agents/skills/jdd .claude/skills/jdd" in install
    assert_meaning(
        install,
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
        Noul(instructions="Does the document claim that a passing doc test proves that a document is true?"),
    )


def test_explains_how_to_keep_documents_out_of_the_tests():
    assert_meaning(
        section(README, "Excluding documents"),
        Noul(instructions="Does the document explain how to tell AI agents which documents they may test?"),
        Noul(instructions="Does the document show an example of such an instruction?"),
    )
