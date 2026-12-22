import pytest

from jdd import MissingPartError, lines, section, span

GUIDE = """\
---
title: Acme
# not a heading
---

# Acme

Resizes images.

## Install

Pick your system.

### macOS

```sh
# not a heading either
brew install acme
```

### Linux

apt install acme

## Update

### macOS

brew upgrade acme
"""


def test_section_goes_from_its_heading_to_the_next_one():
    assert section(GUIDE, "Linux") == "### Linux\n\napt install acme\n"


def test_section_includes_its_subsections():
    install = section(GUIDE, "Install")

    assert install.startswith("## Install\n\nPick your system.\n")
    assert install.endswith("apt install acme\n")


def test_last_section_goes_to_the_end_of_the_document():
    assert section(GUIDE, "Update") == "## Update\n\n### macOS\n\nbrew upgrade acme"


def test_subsection_is_found_under_its_parents():
    assert "brew install" in section(GUIDE, "Install", "macOS")
    assert "brew upgrade" in section(GUIDE, "Acme", "Update", "macOS")


def test_heading_is_matched_as_written_in_the_source():
    assert section("The `jdd` command\n---\n\nRun it.", "The `jdd` command")


@pytest.mark.parametrize(
    "headings",
    [("Uninstall",), ("Update", "Linux"), ("Acme", "Linux"), ("install",)],
)
def test_missing_section_is_an_error(headings):
    with pytest.raises(MissingPartError):
        section(GUIDE, *headings)


def test_missing_section_error_shows_the_actual_sections():
    with pytest.raises(MissingPartError) as error:
        section(GUIDE, "Update", "Linux")

    assert str(error.value) == (
        "Document is missing an expected part\n"
        "  expected:  section Update > Linux\n"
        "  actual:    # Acme\n"
        "             ## Install\n"
        "             ### macOS\n"
        "             ### Linux\n"
        "             ## Update\n"
        "             ### macOS"
    )


def test_missing_section_error_when_there_are_no_sections():
    with pytest.raises(MissingPartError, match="actual:    no sections"):
        section("Just text.", "Install")


def test_ambiguous_section_is_an_error():
    with pytest.raises(ValueError, match="macOS.*lines 14 and 27.*parent"):
        section(GUIDE, "macOS")


def test_section_needs_a_heading():
    with pytest.raises(TypeError):
        section(GUIDE)


def test_missing_part_means_the_document_fails_the_test():
    assert issubclass(MissingPartError, AssertionError)


TEXT = "one\ntwo\n\nfour\n"


def test_lines_count_from_1_and_include_both_ends():
    assert lines(TEXT, 1, 2) == "one\ntwo"
    assert lines(TEXT, 4, 4) == "four"


@pytest.mark.parametrize(("first", "last"), [(0, 2), (3, 5), (9, 9)])
def test_missing_lines_are_an_error(first, last):
    with pytest.raises(MissingPartError) as error:
        lines(TEXT, first, last)

    assert str(error.value) == (
        "Document is missing an expected part\n"
        f"  expected:  lines {first} to {last}\n"
        "  actual:    4 lines"
    )


def test_empty_document_has_no_lines():
    with pytest.raises(MissingPartError, match="actual:    0 lines"):
        lines("", 1, 1)


def test_span_counts_from_1_and_includes_both_ends():
    assert span(TEXT, (1, 2), (4, 3)) == "ne\ntwo\n\nfou"
    assert span(TEXT, (4, 2), (4, 3)) == "ou"
    assert span(TEXT, (1, 1), (4, 4)) == "one\ntwo\n\nfour"


@pytest.mark.parametrize(
    ("start", "end", "expected", "actual"),
    [
        ((1, 1), (2, 4), "character 4 in line 2", "3 characters"),
        ((1, 0), (2, 1), "character 0 in line 1", "3 characters"),
        ((3, 1), (4, 1), "character 1 in line 3", "0 characters"),
        ((1, 1), (5, 1), "lines 1 to 5", "4 lines"),
    ],
)
def test_missing_span_is_an_error(start, end, expected, actual):
    with pytest.raises(MissingPartError) as error:
        span(TEXT, start, end)

    assert str(error.value) == (
        "Document is missing an expected part\n"
        f"  expected:  {expected}\n"
        f"  actual:    {actual}"
    )


def test_reversed_ranges_are_an_error():
    with pytest.raises(ValueError, match="after"):
        lines(TEXT, 2, 1)
    with pytest.raises(ValueError, match="after"):
        span(TEXT, (1, 3), (1, 2))
