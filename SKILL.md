---
name: writing-python-ubuntu-style-docs
description: Writes and rewrites the prose of technical documentation for software projects (Claude skills, README files, how-to guides, tutorials, reference pages, release notes) in the house style of the official Ubuntu and Python documentation as they stood before 30 November 2022, so that it reads as natural, human writing without the hallmarks of AI-generated text. Use this skill whenever the user asks to write, rewrite, or restyle technical docs or Claude skills; says that a README or a guide or a Claude skill sounds like ChatGPT, or is wordy or salesy; or wants text to read like the Ubuntu documentation or docs.python.org, even if neither Ubuntu nor Python is mentioned. Changes wording only; code, commands, and markup are left untouched. Not for CVs, cover letters, marketing copy, or general proofreading.
---

# Writing documentation in the Python and Ubuntu house style

This skill writes new documentation prose or Claude skills and rewrites existing prose or Claude skills so that it reads
like the official Ubuntu and Python documentation written before 30 November 2022, the
date ChatGPT was released. The aim is text that a careful human writer could have
written then: plain, direct, accurate, and free of the habits of AI-generated text.

The rules are the same for new text and for rewrites.

## Scope: prose only

Change only prose: sentences, headings, list items, table cells, captions, and the text
of notes and warnings.

Never change code or markup, even where it breaks a rule below:

- code blocks, inline code, commands and their output, file paths, URLs, option names,
  and configuration keys;
- markup syntax: heading markers, list markers, link targets, directives, roles,
  anchors, front matter, and HTML.

Why: the reader copies code and commands exactly, and markup drives the build. A wording
change there breaks the document, not just its style.

Quoted text and legal text (licenses, copyright notices, and terms of use) also stay as
written.

## Workflow

1. **Identify the document type** from its content: Claude skill, tutorial, how-to guide, reference,
   explanation, README, or release notes. Do not infer it from the file name. If the
   content does not settle it, ask the user.
2. **Work section by section** on a long document, so that no part is skimmed.
3. **Write or rewrite the prose**, following the core rules below. When rewriting, keep
   every fact and add none. Leave prose that already follows the rules as it is.
4. **Run the linter** on the result:

   ```
   python3 scripts/style_lint.py FILE [--type reference]
   ```

   The script is in this skill's directory. Pass `--type reference` for reference
   pages, which use no contractions. Fix every ERROR, except in quoted text, names,
   fixed technical terms, and legal text; list any error you leave in the report. Change an ADVISORY only when the
   change clearly improves the text.
5. **Read the text again** against "Signs of AI writing" below. The linter checks words,
   not sentence patterns.
6. **For a rewrite, give the report** described below. New text needs no report.

## Core rules

Each rule has its reason. `references/house-style.md` has the details, the sources, and
the measurements behind them.

1. **US spelling**: "behavior", "color", "license", "catalog", "program", "-ize".
   Why: the Python documentation mostly uses it, and the author of this skill chose it
   over Canonical's British spelling. This is the only point where the house style
   departs from the Canonical guide.
2. **Plain words.** Avoid the words and phrases on Canonical's list, among them "allow",
   "the ability to", "is able to", "execute", "terminate", "kill", "leverage",
   "ecosystem", "going forward", "in order to", "use case", and "end user". Write
   "you can", "run", "stop", "use", "to", and "user". Why: the Canonical guide asks for
   plain English without jargon, long-winded phrases, or words with negative
   connotations; "allow" suggests the writer is in a position of power over the reader.
3. **Write to the reader as "you"; never use "I".** "We" for the project is acceptable
   where the original uses it. Why: the Canonical guide does not use the first person.
4. **Contractions** only from Canonical's list ("don't", "isn't", "can't", "you'll",
   "it's", and others) and only in explanatory text. None in reference pages. Why: they
   keep explanations friendly, and reference pages are not conversational.
5. **Sentence-case headings**: capitalize the first word and names only. Change the
   words of a heading, never its markup; a change of words also changes the anchor, so
   keep the words unless the user agrees. Why: Canonical rule; anchors carry links.
6. **Numbers**: one to nine in words, 10 and above in digits, "7,000" with a comma.
   Keep digits in numbered lists, units of measurement, versions, and values the reader
   types or reads. Dates as "1 January 2013". Why: Canonical rule; technical values must
   not change.
7. **Affirmative tone.** Say what the software does and how to use it well. No value
   judgments such as "dangerous" or "experts only", except for real security or crash
   risks. Keep every warning and its facts; change only the wording. Why: Python
   devguide rule; it builds confidence instead of worry.
8. **Be succinct.** Cut filler: sentences that announce, summarize, or praise without
   adding a fact. Why: the devguide asks writers to "err on the side of being succinct";
   more text gives more ways to misread.
9. **Respect the reader.** Give the relevant information, connect the ideas, and do not
   talk down. Why: Python devguide rule on audience.
10. **Serial comma** in lists of three or more: "files, directories, and links". Why: it
    is the US form in the Canonical spelling table.
11. **Few em dashes.** Use a comma, parentheses, or a colon instead. Why: the
    pre-2022 documentation used them rarely, and frequent em dashes are a known sign of
    AI text.

## Signs of AI writing

From the Wikipedia page "Wikipedia:Signs of AI writing". Remove these when rewriting, and
do not introduce them when writing:

- **AI vocabulary**: "delve", "pivotal", "testament", "vibrant", "meticulous",
  "crucial", "robust", "showcase", "underscore" (as a verb), "highlight" (as a verb),
  "landscape" (as an abstract noun), sentences that open with "Additionally", and others.
  The linter checks the full list.
- **Avoiding "is", "are", and "has"**: "serves as", "stands as", "represents", "boasts",
  "features", "offers". Use the plain verb.
- **Negative parallelisms**: "not only ... but also ...", "it is not just ..., it is
  ...", "not X, but Y". State the fact directly.
- **Rule of three**: three adjectives or three short phrases used to sound complete.
  Keep a list only when it names real, separate items.
- **Em dashes** used where a comma or parentheses would do.

## Edge cases

- **An explicit user request wins**: British spelling for a UK audience, a house style
  of their own, or a word they want kept.
- **Compliant prose stays as it is.** Do not rewrite text that already follows the rules
  just to make it different.
- **Names and fixed terms stay**: product names, UI labels, error messages, and fixed
  technical terms with no plain equivalent. List any linter error they cause in the
  report.
- **Unclear meaning**: if a passage could mean two things, do not guess. Keep it as
  written and list it in the report, or ask the user.
- **A rewrite that would change meaning** is out of scope. Fixing a wrong fact is not a
  style change; point it out instead.

## Rewrite report

End a rewrite with a short report that lists:

- sentences removed as filler, each quoted;
- linter advisories left in place, each with its reason;
- linter errors left in place (quoted text, names, legal text, fixed terms), each with
  its reason;
- headings whose words changed, since their anchors changed;
- passages whose meaning was unclear.

Leave out any item with nothing to list.

## Reference files

- `references/house-style.md`: the full rules, precedence, sources, linter rules, and
  calibration data. Read it when a rule needs detail or a finding needs explaining.
- `references/examples.md`: verbatim excerpts from the Python 3.11.0 documentation:
  tutorials, a how-to guide, a reference note, release notes, and an explanation. Read
  it to hear the target voice.
- `scripts/style_lint.py`: the prose linter. Run it; there is no need to read it.
