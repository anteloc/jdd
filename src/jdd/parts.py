"""Take parts of a document, as plain text, to test them on their own."""

from itertools import pairwise
from typing import NamedTuple

from markdown_it import MarkdownIt
from mdit_py_plugins.front_matter import front_matter_plugin

_MARKDOWN = MarkdownIt().use(front_matter_plugin)


class MissingPartError(AssertionError):
    """The document doesn't have a part that the test expects."""

    def __init__(self, expected: str, actual: str) -> None:
        super().__init__(
            "Document is missing an expected part\n"
            f"  expected:  {expected}\n"
            f"  actual:    {actual}"
        )


def section(doc: str, heading: str, *subheadings: str) -> str:
    """Return a section of a Markdown document, with its heading and subsections.

    Subheadings lead to a subsection: `section(doc, "Install", "macOS")`.
    """
    __tracebackhide__ = True  # pytest then points at the failing doc test

    headings = (heading, *subheadings)
    sections = _sections(doc)
    found = [s for s in sections if s.path[-len(headings) :] == headings]
    name = f"section {' > '.join(headings)}"

    if not found:
        outline = [f"{'#' * s.level} {s.path[-1]}" for s in sections]
        raise MissingPartError(name, f"\n{' ' * 13}".join(outline) or "no sections")
    if len(found) > 1:
        places = " and ".join(str(s.first) for s in found)
        raise ValueError(f"More than one {name}, at lines {places}: add its parent")

    return lines(doc, found[0].first, found[0].last)


def lines(doc: str, first: int, last: int) -> str:
    """Return lines `first` to `last`, counting from 1 and including both."""
    __tracebackhide__ = True

    if first > last:
        raise ValueError(f"First line {first} is after last line {last}")
    doc_lines = _split_lines(doc)
    if first < 1 or last > len(doc_lines):
        raise MissingPartError(f"lines {first} to {last}", f"{len(doc_lines)} lines")

    return "\n".join(doc_lines[first - 1 : last])


def span(doc: str, start: tuple[int, int], end: tuple[int, int]) -> str:
    """Return the text from `start` to `end`, each a `(line, character)`.

    Both count from 1 and are included.
    """
    __tracebackhide__ = True

    if start > end:
        raise ValueError(f"Start {start} is after end {end}")
    text = lines(doc, start[0], end[0])
    text_lines = text.split("\n")
    for (line, character), content in [(start, text_lines[0]), (end, text_lines[-1])]:
        if not 1 <= character <= len(content):
            raise MissingPartError(
                f"character {character} in line {line}", f"{len(content)} characters"
            )

    characters_after_end = len(text_lines[-1]) - end[1]
    return text[start[1] - 1 : len(text) - characters_after_end]


class _Section(NamedTuple):
    path: tuple[str, ...]  # its parents' headings, then its own
    level: int
    first: int
    last: int


def _sections(doc: str) -> list[_Section]:
    headings = [
        (int(heading.tag[1]), text.content, heading.map[0] + 1)
        for heading, text in pairwise(_MARKDOWN.parse(doc))
        if heading.type == "heading_open" and heading.level == 0
    ]
    sections = []
    path = []
    for i, (level, title, first) in enumerate(headings):
        path = [parent for parent in path if parent[0] < level] + [(level, title)]
        next_first = next(
            (line for other, _, line in headings[i + 1 :] if other <= level),
            len(_split_lines(doc)) + 1,
        )
        titles = tuple(title for _, title in path)
        sections.append(_Section(titles, level, first, next_first - 1))
    return sections


def _split_lines(doc: str) -> list[str]:
    """Split on "\\n" only, like editors and the Markdown parser do."""
    return doc.removesuffix("\n").split("\n") if doc else []
