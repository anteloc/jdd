# JDD: Jev Driven Documents

**JDD** is **TDD for agentic-generated Markdown documents** like e.g. **README.md**, **AGENTS.md**, **SKILL.md**, etc.

About **JDD:**
- Provides a **skill** for agents to **write their own documentation tests.**
- Uses **[TypeSafe's Jev](https://typesafe.ai/)** under the hood to verify **assertions about documents**.
- It's **[pytest](https://docs.pytest.org/en/stable/)-compatible.**

#### How agents use it

It's very similar to **TDD**, actually:
1. Agent creates an **empty** document.
2. Writes a **test file** stating the **expected contents** for the document.
3. Executes the test to ensure it **fails**.
4. **Adds** and **modifies content** in the document until tests **pass**.
5. ... and back to creating more documents and writing more tests.

```mermaid
flowchart LR
    create["Create an empty document"] a1@--> write["Write a test file stating the expected contents for the document"]
    write a2@--> fail["Run it and see it fail"]
    fail a3@--> edit["Add or modify content"]
    edit a4@--> pass{"Do the tests pass?"}
    pass a5@-- No --> edit
    pass a6@-- "Yes: create more documents, write more tests" --> write
    a1@{ animate: true }
    a2@{ animate: true }
    a3@{ animate: true }
    a4@{ animate: true }
    a5@{ animate: true }
    a6@{ animate: true }
    linkStyle 4 stroke:red
    linkStyle 5 stroke:green
```

## Why this?

When agents generate both **code** and **tests**, they gain the ability to **self-correct** code by getting feedback from **failed assertions** reported by test executions.

However, even when agents can produce **considerable amounts** of documents, I found no easy way to **reliably** make them **self-correct** those, or even to **partially guarantee** that they would contain **the right information**.

This project was created with the main goal of giving agents tooling to **close the loop**, making possible for them to **iteratively test** and **fix by themselves** the documentation they produce, same as they do with code.

## Install

You need Python 3.13 or later with [**uv**](https://docs.astral.sh/uv/), and (optionally) Node.js 22.20 or later and **npx** for installing the skill. 

Run these in your project:

1. Add the Python package:

   ```sh
	# with uv
   uv add --dev "jdd @ https://github.com/anteloc/jdd/releases/download/v0.5.0/jdd-0.5.0-py3-none-any.whl"
   
   # or pip
   pip install "jdd @ https://github.com/anteloc/jdd/releases/download/v0.5.0/jdd-0.5.0-py3-none-any.whl"
   ```

2. Add the required [JDD skill](skills/jdd/SKILL.md):

With **npx**:

```sh
npx skills add "anteloc/jdd#v0.5.0" --skill jdd
```

Another way:

```sh
curl -fsSL --create-dirs -o .agents/skills/jdd/SKILL.md https://raw.githubusercontent.com/anteloc/jdd/v0.5.0/skills/jdd/SKILL.md && \
mkdir -p .claude/skills && ln -sfn ../../.agents/skills/jdd .claude/skills/jdd
```

3. Get your [API key for Jev](https://console.typesafe.ai/keys), and then export the following env var:

   ```sh
   export TYPESAFE_API_KEY="your-key"
   ```

## Quick start

As an example, with the skill installed, ask your agent for docs as usual:

> Write an install guide for this project, using JDD.

The agent will start by creating a `jdd_*.py`  test file similar to this one:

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

Then it will run **all** doc tests:

```sh
uv run jdd
```

If the guide never says e.g. how to uninstall Acme, the test **fails** and names the gap, showing Jev's **expected threshold** to consider that the test passes, and also the **actual score** it got:

```
E       AssertionError: Document does not have the expected meaning
E         question:  Does the document explain how to uninstall Acme?
E         expected:  >= 0.7
E         actual:    0.01 (jev-1.14.0)
```

And the agent will **add** the **missing instructions** to the guide, and test again, until the test passes.

> [!IMPORTANT]
> Each test sends the text it checks to **TypeSafe's API**. Don't test documents that you **can't share** with a third party!

## What the agent can check

| To check that                       | Use                                                            |
| ----------------------------------- | -------------------------------------------------------------- |
| a document says something           | `assert_meaning(GUIDE, question)`                              |
| a document does *not* say something | `assert_not_meaning(GUIDE, question)`                          |
| one Markdown section says something | `assert_meaning(section(GUIDE, "Install", "macOS"), question)` |
| a Markdown section exists           | `section(GUIDE, "Install", "macOS")`                           |

Alternatively to `section`, for testing **text ranges** in a document, use:
- `lines(GUIDE, 10, 20)`: takes a range of full lines.
- `span(GUIDE, (10, 5), (12, 30))`: goes from one line and character to another.

By default, `assert_meaning` needs for Jev to return a **score** of at least **0.7** for the given text.

For `assert_not_meaning` , however, at most **0.3** is required.

Pass `threshold=` to change that.

A **passing test** means that the **document *says* something**, **not that it is *true***. 

## Excluding documents

To prevent agents from blindly testing every document they find or write, list the ones they **may** test in your `AGENTS.md` (or `CLAUDE.md`):

```markdown
## Doc tests

Write JDD tests **only** for `README.md` and `docs/`.
Never test any other document, and never send one to Jev unless requested.
If in doubt, ask first.
```

## Development

```sh
git clone https://github.com/anteloc/jdd.git
cd jdd
uv run pytest   # unit tests; the ones that call Jev are skipped without an API key
uv run jdd      # doc tests for this README and the skill; these need the key
```

`jdd` is **pytest** limited to `jdd_*.py` files, so it takes the same arguments.

## License

Code is licensed under [AGPL-3.0](LICENSE), and documentation under [CC BY-SA 4.0](CC-BY-SA-4.0).
