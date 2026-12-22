# JDD: Jev Driven Docs

Unit tests for what your docs *mean*.

AI agents check their own code by running tests, but nothing tells them whether the docs they write say what they should. JDD fills that gap with TDD for documentation: you state what a document should mean, watch the test fail, and then you or your agent write until it passes.

The judge is [Jev](https://docs.typesafe.ai), a model by TypeSafe that answers yes/no questions with a probability instead of generated text. JDD wraps it in a few assertions for [pytest](https://docs.pytest.org).

> [!NOTE]
> JDD is an early proof of concept, so expect its API to change.

## Install

You need Python 3.13 or later with [uv](https://docs.astral.sh/uv/), and Node.js 22.20 or later for the skill. Run these in your project:

1. Add the Python package:

   ```sh
   uv add --dev "jdd @ git+https://github.com/anteloc/jdd"
   ```

2. Add the [skill](skills/jdd/SKILL.md), which teaches your AI agents to write good doc tests, and to write them before the docs:

   ```sh
   npx skills add anteloc/jdd --skill jdd
   ```

3. Set your API key, which you get from the [TypeSafe console](https://console.typesafe.ai/keys):

   ```sh
   export TYPESAFE_API_KEY="your-key"
   ```

## Quick start

With the skill installed, ask your agent for docs as usual:

> Write an install guide for this project, using JDD.

To write a doc test yourself, say what the document should mean in a file named `jdd_*.py`. A `Noul` is Jev's name for a yes/no question:

```python
# tests/jdd_install.py
from pathlib import Path

from jdd import assert_meaning
from typesafe_sdk import Noul

GUIDE = Path("docs/install.md").read_text()


def test_covers_the_whole_lifecycle():
    assert_meaning(
        GUIDE,
        Noul(instructions="Does the document explain how to install Acme?"),
        Noul(instructions="Does the document explain how to uninstall Acme?"),
    )
```

Then run your doc tests:

```sh
uv run jdd
```

If the guide never says how to uninstall Acme, the test fails and names the gap:

```
E       AssertionError: Document does not have the expected meaning
E         question:  Does the document explain how to uninstall Acme?
E         expected:  >= 0.7
E         actual:    0.01 (jev-1.14.0)
```

Add the missing instructions to the guide, and the test passes.

> [!IMPORTANT]
> Each test sends the text it checks to TypeSafe's API. Don't test documents that you can't share with a third party.

## What you can check

| To check that | Use |
| --- | --- |
| a document says something | `assert_meaning(GUIDE, question)` |
| a document does *not* say something | `assert_not_meaning(GUIDE, question)` |
| one section says something | `assert_meaning(section(GUIDE, "Install", "macOS"), question)` |
| a section exists | `section(GUIDE, "Install", "macOS")` |

`section` works on Markdown headings. For other text, `lines(GUIDE, 10, 20)` takes a range of lines, and `span(GUIDE, (10, 5), (12, 30))` goes from one line and character to another.

By default, `assert_meaning` needs a probability of at least 0.7, and `assert_not_meaning` at most 0.3. Pass `threshold=` to change that.

A passing test means that the document *says* something, not that it is true. Facts still need a human eye.

## Development

```sh
git clone https://github.com/anteloc/jdd.git
cd jdd
uv run pytest   # unit tests; the ones that call Jev are skipped without an API key
uv run jdd      # doc tests for this README and the skill; these need the key
```

`jdd` is pytest limited to `jdd_*.py` files, so it takes the same arguments.

## License

Code is licensed under [AGPL-3.0](LICENSE), and documentation under [CC BY-SA 4.0](CC-BY-SA-4.0).
