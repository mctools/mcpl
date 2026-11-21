# Notes for AI coding agents

Follow [CONTRIBUTING.md](CONTRIBUTING.md). MCPL is a binary file format with a C
library (`mcpl_core/`), a Python module and the `mcpltool` command
(`mcpl_python/`), and converters (`mcpl_extra/`).

## Everyday workflow

- `. devel/setup.sh` puts `mcpldevtool` on the `PATH`. `mcpldevtool cmake`
  builds and runs all tests; `mcpldevtool --help` lists the other modes.
- A `.log` next to a test script in `tests/scripts/` is its expected output, and
  any difference fails the test.
- Run `mcpldevtool check -n fix""me` (spelled so) before committing. The marker
  word "fix"+"me" is only for notes which must be resolved before merging.

## Code and text

- `mcpl.h` must stay usable from C89 and any C++, and `mcpl.c` from C99. The
  Python code supports Python 3.9.
- Every source file carries the licence banner.
- Follow DRY, KISS, and YAGNI. Keep all prose simple and short: docstrings,
  help texts, comments, changelog entries, and commit messages. Comments and
  commit messages should be terse: enough for a clever developer or AI to
  reconstruct the reasoning, not a full explanation for a junior developer.
  Prefer one dense line over a paragraph.
- In the Python code, internal modules, classes, and functions (those users can
  not see) have no docstrings, and comments are only added where they say
  something the code does not show.
- Use the Oxford comma, and no em dashes. Do not mention other software
  packages or projects without permission.
- The pages describing the MCPL format describe the format, not what a given
  release of the software writes.
- Do not add entries to `CHANGELOG` without asking.

## AI agents

- Never commit anything without an explicit go-ahead.
- An AI agent is never the author or committer of a commit: both are the human
  who requested the work. The agent is credited only by a final
  `Assisted-by: <agent name and version>` trailer, never by `Co-Authored-By` or
  similar lines. PR and issue texts written by an agent end with the same
  `Assisted-by` line.
- Never refer to agent sessions anywhere (commits, PR and issue texts and
  comments, code, and docs): no session links or IDs, no "Generated with ..."
  lines, and no references to discussions or results which only exist in a
  session. Refer instead to the code itself, or to published material.
