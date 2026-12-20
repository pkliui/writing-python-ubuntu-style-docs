---
name: writing-python-ubuntu-style-docs
description: Writes and rewrites the prose of technical documentation for software projects (Claude skills, README files, how-to guides, tutorials, reference pages, release notes) in the house style of the official Ubuntu and Python documentation as they stood before 30 November 2022, so that it reads as natural, human writing without the hallmarks of AI-generated text. Use this skill whenever the user asks to write, rewrite, or restyle technical docs or Claude skills; says that a README or a guide or a Claude skill sounds like ChatGPT, or is wordy or salesy; or wants text to read like the Ubuntu documentation or docs.python.org, even if neither Ubuntu nor Python is mentioned. Changes wording only; code, commands, and markup are left untouched. Not for CVs, cover letters, marketing copy, or general proofreading.
---

# Writing documentation in the Python and Ubuntu house style

This skill writes and rewrites documentation prose and Claude skills so that they read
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

There is one exception. The rule "Connected sentences" turns a bulleted list of two cases,
written in prose, into two paragraphs. This changes list markers only, never code.

Quoted text and legal text (licenses, copyright notices, and terms of use) also stay as
written.

## Workflow

1. **Identify the document type** from its content: Claude skill, tutorial, how-to guide, reference,
   explanation, README, or release notes. Do not infer it from the file name. If the
   content does not settle it, ask the user.
2. **Before a rewrite, save a copy of the original** in a temporary file. The linter
   compares the rewrite with it.
3. **Work section by section** on a long document, so that no part is skimmed.
4. **Write or rewrite the prose**, following the core rules below. When rewriting, keep
   every fact and add none. Leave prose that already follows the rules as it is.
5. **Run the linter** on the result:

   ```
   python3 scripts/style_lint.py FILE [--type reference] [--original COPY]
   ```

   The script is in this skill's directory. Pass `--type reference` for reference
   pages, which use no contractions, and `--original` with the copy from step 2 for a
   rewrite. Fix every ERROR, except in quoted text, names, fixed technical terms, and
   legal text. A `rewrite-length` error can also stay if the extra words come only from
   the rule "Connected sentences". List any error you leave in the report. Change an
   ADVISORY only when the change clearly improves the text.
6. **Read the text again** for what the linter cannot see. The core rules and the section
   "Signs of AI writing" below describe each of these:
   - the same point made twice in different words;
   - vague words, and statements that are not literally true;
   - sentences that do not connect;
   - the patterns of AI writing.
7. **For a rewrite, give the report** described below. New text needs no report.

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
   connotations. The word "allow" suggests that the writer is in a position of power over
   the reader.
3. **Write to the reader as "you", and never use "I".** "We" for the project is acceptable
   where the original uses it. Why: the Canonical guide does not use the first person.
4. **Contractions** only from Canonical's list ("don't", "isn't", "can't", "you'll",
   "it's", and others) and only in explanatory text. None in reference pages. Why: they
   keep explanations friendly, and reference pages are not conversational.
5. **Sentence-case headings**: capitalize the first word and names only. Change the
   words of a heading, never its markup. A change of words also changes the anchor, so
   keep the words unless the user agrees. Why: sentence case is a Canonical rule, and
   links point to anchors.
6. **Numbers**: one to nine in words, 10 and above in digits, "7,000" with a comma.
   Keep digits in numbered lists, units of measurement, versions, and values the reader
   types or reads. Dates as "1 January 2013". Why: it is a Canonical rule, but technical
   values must not change.
7. **Affirmative tone.** Say what the software does and how to use it well. No value
   judgments such as "dangerous" or "experts only", except for real security or crash
   risks. Keep every warning and its facts, and change only the wording. Why: it is a
   Python devguide rule, and it builds confidence instead of worry.
8. **Be concise, and state each fact once.**
   - Cut filler. Filler means sentences that announce, summarize, or praise without
     adding a fact, including the section summaries in "Signs of AI writing".
   - State each fact once, where the reader first needs it. When two passages state the
     same fact, keep the clearer one and delete the other.
   - Keep one idea to a sentence. If a sentence is longer than 31 words, split it where
     you can. No sentence is longer than 43 words.
   - A rewrite is never longer than the original, except by the words that the rule
     "Connected sentences" adds.

   Why: the devguide asks writers to "err on the side of being succinct", and every
   repeated or extra sentence costs the reader time. The limits of 31 and 43 words are
   the 95th and 99th percentiles of sentence length in the pre-2022 Python documentation.
9. **Use the same term for the same concept.** Repeating a technical term is not
   repetition. Do not swap it for synonyms to avoid the repeat. Why: a new word suggests
   a new concept, and the Wikipedia page "Signs of AI writing" lists this "elegant
   variation" as a sign of AI text.
10. **Precise technical terms.** Name each concept by its technical term, and make each
    statement literally true. The linter does not check this, so read the text for it.
    - Replace a vague noun such as "thing" or "stuff" with the term for what is meant:
      "external systems and services", not "things".
    - Replace a weak verb with the verb for the action: "write an acceptance criterion",
      not "gets an acceptance criterion".
    - If the document, the project, or a reference file already has a term for a concept,
      use that term instead of a description of your own.
    - Check that each statement is literally true. A statement that nobody has confirmed is
      an assumption, not a fact.

    Why: the author of this skill requires precise technical terminology, and the Canonical
    guide says "The key is not to write anything that is ambiguous or inelegant". The
    pre-2022 documentation also rarely uses vague nouns. In the Python 3.11.0
    documentation, "thing" and "things" occur 0.19 times per 1,000 words, and in the
    Server Guide 0.32 times.
11. **Respect the reader.** Give the relevant information, connect the ideas, and do not
    talk down. Why: Python devguide rule on audience.
12. **Serial comma** in lists of three or more: "files, directories, and links". Why: it
    is the US form in the Canonical spelling table.
13. **Few em dashes.** Use a comma or parentheses instead. Why: the
    pre-2022 documentation used them rarely, and frequent em dashes are a known sign of
    AI text.
14. **Connected sentences.** Make each sentence follow from the one before it.
    - Where a colon or a semicolon leaves a fragment, write a full sentence.
    - Put a condition first, as a clause with a subject: "If you are unsure, ...".
    - Where the text already states a contrast or a result, join the sentences with
      "but", "so", or "instead". When rewriting, add no reason that the original does
      not give.
    - Where a short reference such as "either doc" makes the reader look back, write out
      what it refers to.
    - Write a list of two cases as two paragraphs that start with "If".

    Why: "Respect the reader" asks writers to connect the ideas, and this rule says how.
    In the Ubuntu Server Guide, "because", "so that", "therefore", or "this means" occur
    2.8 times per 100 sentences, and "but", "however", or "although" 4.6 times. A Claude
    skill rewritten with the other rules had 0.3 of each, and it still read as
    machine-written to the author of this skill.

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
- **Section summaries**: a paragraph or section that ends by restating its main point,
  or a closing "Conclusion".

## Edge cases

- **An explicit user request wins**: British spelling for a UK audience, a house style
  of their own, or a word they want kept.
- **Compliant prose stays as it is.** Do not rewrite text that already follows the rules
  just to make it different.
- **Names and fixed terms stay**: product names, UI labels, error messages, and fixed
  technical terms with no plain equivalent. List any linter error they cause in the
  report.
- **Unclear meaning**: if a passage has two possible meanings, do not guess. Keep it as
  written and list it in the report, or ask the user.
- **A rewrite that would change meaning** is out of scope. Fixing a wrong fact is not a
  style change, so point it out instead.

## Rewrite report

End a rewrite with a short report that lists:

- the number of prose words before and after, from the linter;
- sentences removed as filler or repetition, each quoted;
- linter advisories left in place, each with its reason;
- linter errors left in place (quoted text, names, legal text, fixed terms, or extra
  words from "Connected sentences"), each with its reason;
- headings whose words changed, since their anchors changed;
- passages whose meaning was unclear.

Leave out any item with nothing to list.

## Reference files

- `references/house-style.md`: the full rules, precedence, sources, linter rules, and
  calibration data. Read it when a rule needs detail or a finding needs explaining.
- `references/examples.md`: verbatim excerpts from the Python 3.11.0 documentation:
  tutorials, a how-to guide, a reference note, release notes, and an explanation. Read
  it to hear the target voice.
- `scripts/style_lint.py`: the prose linter. Run it. There is no need to read it.
