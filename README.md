# writing-python-ubuntu-style-docs

A skill for Claude that writes and rewrites the prose of technical documentation in the
house style of the official Ubuntu and Python documentation as it stood before
30 November 2022. It changes wording only; code, commands, and markup stay as they are.

## Install

Clone the repository, then link it into the skills directory of Claude Code:

```
ln -s /path/to/writing-python-ubuntu-style-docs ~/.claude/skills/writing-python-ubuntu-style-docs
```

Claude loads the skill when a request matches its description in `SKILL.md`, for example
a request to rewrite a README that sounds like ChatGPT.

## Contents

| Path | Purpose |
|---|---|
| `SKILL.md` | Scope, workflow, core rules, and the rewrite report |
| `references/house-style.md` | Full rules, sources, linter rules, and calibration data |
| `references/examples.md` | Excerpts from the Python 3.11.0 documentation |
| `scripts/style_lint.py` | Prose linter for Markdown, reStructuredText, and plain text |
| `scripts/data/` | Word lists for the linter; each file names its source and license |
| `LICENSE-CC-BY-SA-4.0.txt` | The Creative Commons Attribution-ShareAlike 4.0 International license |
| `LICENSE-MIT.txt` | The MIT License, which covers `scripts/style_lint.py` |
| `LICENSE-PSF.txt` | The PSF License Agreement, which covers the excerpts |

The linter uses only the Python standard library and was tested with Python 3.12. To check
a file by hand:

```
python3 scripts/style_lint.py docs/guide.md
python3 scripts/style_lint.py docs/api.rst --type reference
```

It prints one line for each finding and exits with status 1 if there is an error.

## Sources and attribution

- Canonical Documentation Style Guide, commit `db01e994` (9 June 2022),
  github.com/canonical/documentation-style-guide, published by Canonical under the
  Creative Commons Attribution-ShareAlike 4.0 International license (CC BY-SA 4.0). The
  rules are paraphrased. `scripts/data/canonical_avoid.tsv` and
  `scripts/data/canonical_contractions.tsv` are adapted from its lists, and the Canonical
  rows of `scripts/data/uk_us.tsv` from its spelling table; each file states its changes.
- Python Developer's Guide, "Style Guide", commit `2b8d8239` (6 October 2022),
  github.com/python/devguide, CC0 1.0. Paraphrased.
- Python 3.11.0 documentation. The excerpts in `references/examples.md` are Copyright ©
  2001-2022 Python Software Foundation; All Rights Reserved, and are used under the PSF
  License Agreement in `LICENSE-PSF.txt`.
- Ubuntu Server Guide, as archived by the Internet Archive before 30 November 2022. Used
  for measurements only; no text is copied.
- VarCon, SCOWL release 2020.12.07, by Kevin Atkinson and others. `scripts/data/uk_us.tsv`
  is derived from it and carries its copyright and permission notice.
- "Wikipedia:Signs of AI writing" by Wikipedia contributors, revision 1392052166,
  CC BY-SA 4.0. The list in `scripts/data/ai_vocabulary.tsv` is adapted from it, and the
  file states its changes; the patterns are paraphrased.

This project has no affiliation with Canonical Ltd. or the Python Software Foundation.
Ubuntu is a registered trademark of Canonical Ltd. Python is a registered trademark of
the Python Software Foundation.

## License

Three licenses cover the files of this project:

- `LICENSE-CC-BY-SA-4.0.txt`, the Creative Commons Attribution-ShareAlike 4.0
  International license (https://creativecommons.org/licenses/by-sa/4.0/), covers every
  file not named below. The Canonical Documentation Style Guide and the Wikipedia page
  are published under this license, so the data files adapted from them use it too.
- `LICENSE-MIT.txt`, the MIT License, covers `scripts/style_lint.py`.
- `LICENSE-PSF.txt`, the PSF License Agreement, covers the excerpts in
  `references/examples.md`.

The VarCon notices in `scripts/data/uk_us.tsv` also apply to its rows from VarCon.
