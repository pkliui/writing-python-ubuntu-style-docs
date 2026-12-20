# House style

This file holds the full rules of the skill, the reason for each rule, and the sources
and measurements behind them. SKILL.md gives the short form. Read this file when a rule
needs more detail or when a linter finding needs an explanation.

## Contents

- Scope
- Precedence
- Sources
- Spelling
- Common terms
- Punctuation
- Headings
- Contractions
- Person and address
- Words and phrases to avoid
- Plain English, tone, and audience
- Connected sentences
- Numbers and dates
- Grammar
- Signs of AI writing
- The linter
- Calibration

## Scope

The rules apply to prose: sentences, headings, list items, table cells, captions, and the
text of notes and warnings.

Code and markup are never changed, even where they break a rule in this file. This
covers code blocks, inline code, commands and their output, file paths, URLs, option
names, configuration keys, and all markup syntax (heading markers, list markers, link
targets, directives, roles, anchors, front matter, and HTML). A command named "kill" or
an option named "--allow-root" stays as it is; only the sentence around it can change.

There is one exception, described in "Connected sentences": a bulleted list of two cases,
written in prose, can become two paragraphs.

Quoted text and legal text (licenses, copyright notices, and terms of use) also stay as
written.

## Precedence

1. Code and markup are never edited, except as "Scope" describes.
2. An explicit request from the user comes before every rule below. For example, a user
   who asks for British spelling gets British spelling.
3. The Canonical Documentation Style Guide, except that spelling is US English.
4. The Python devguide style guide, for topics that the Canonical guide does not cover.

Where the two guides disagree, the Canonical rule applies, so that a document has one
consistent voice. The single exception is spelling: the Python documentation uses US
spelling in most of its text, and the user of this skill chose US spelling.

## Sources

| Source | Version | Use in this skill |
|---|---|---|
| Canonical Documentation Style Guide, `en/index.md` in github.com/canonical/documentation-style-guide | Commit `db01e994`, 9 June 2022 | Main rules. The repository has no license file at this commit, so this skill paraphrases it and quotes only short phrases |
| Python Developer's Guide, "Style Guide", `documentation/style-guide.rst` in github.com/python/devguide | Commit `2b8d8239`, 6 October 2022 | Rules on topics that the Canonical guide does not cover. Paraphrased |
| Python 3.11.0 documentation sources, `Doc/` in github.com/python/cpython | Tag `v3.11.0`, commit `deaf509e`, 24 October 2022 | Calibration, and the verbatim excerpts in examples.md (PSF License Agreement) |
| Ubuntu Server Guide, ubuntu.com/server/docs | 156 pages; for each page, the latest Internet Archive capture before 30 November 2022 (captures from 14 December 2019 to 29 November 2022, 143 of them from 2022) | Calibration only. Copyright 2022 Canonical Ltd.; no text is copied |
| VarCon, part of SCOWL | Release 2020.12.07 | British and American spelling pairs (`scripts/data/uk_us.tsv`, with its notice) |
| Wikipedia, "Wikipedia:Signs of AI writing" | Revision 1392052166 | AI vocabulary and the patterns in "Signs of AI writing" below. CC BY-SA 4.0; cited and paraphrased, not copied |

The style sources all predate 30 November 2022, the public release date of ChatGPT, so
they describe human writing. The Wikipedia page is newer by design: it describes the
habits of AI-generated text.

## Spelling

Use US spelling: "behavior", "color", "license" (noun and verb), "defense", "catalog",
"program", "percent", "skeptical", "traveling", "labeled", and the "-ize" and "-or"
endings.

Why: the user chose US spelling, and the Python documentation mostly uses it. In the
prose of the Python 3.11.0 documentation, "behavior" and "behaviors" occur 419 times
and "behaviour" and "behaviours" 186 times.

The linter reports a British spelling as an error (rule "uk-spelling"). Its word list
has two parts:

- the US and UK columns of the spelling table in the Canonical guide;
- every VarCon word that has a British spelling tag and no accepted American tag, in
  clusters at SCOWL level 70 or below ("can be found in the dictionary"). VarCon lines
  whose spelling depends on the sense of the word are left out.

A word written with a capital letter in the middle of a sentence is treated as a name
and not reported. Known false positive: VarCon gives "prev" as the British form of
"perv". When "prev" is an abbreviation of "previous", leave it and say so in the report.

## Common terms

The Canonical guide fixes the spelling of these terms, shown here with US spelling:
email, online, setup (noun) and set up (verb), backup (noun) and back up (verb), login
(noun) and log in (verb), web, website, internet, systems management, virtualization,
space-separated, comma-delimited, and load balancer. "Load balancer" takes capitals only
as part of a product name, such as Elastic Load Balancer.

The linter does not check these terms.

## Punctuation

Use the serial comma: "sausages, beans, and mash" is the US form in the Canonical
spelling table.

Use em dashes sparingly. A comma, parentheses, or a colon usually does the same work.
Why: the Wikipedia page notes that AI output uses em dashes much more often than human
writing of the same kind, often where a human would use a comma, parentheses, or a
colon, and usually with spaces around them. The page now files this sign under
"Historical indicators" (2022 to September 2026) and says it is most useful together
with other signs, so treat it as a weak signal on its own. The pre-2022 documentation
used few em dashes; see "Calibration".

## Headings

Write headings in sentence case: capitalize the first word and names only. Names are
product names, personal names, company names, brands, and places. The Canonical guide
gives "Ubuntu Server, not Ubuntu server" and says never to capitalize keywords,
technical terms, or jargon.

The Python devguide prefers sentence case but puts consistency within a unit first. The
Canonical rule applies here: every heading uses sentence case.

Change only the words of a heading, never its markup. Most generators, including GitHub
and docutils, build heading anchors in lowercase, so a change of case alone keeps the
anchor. A change of words changes the anchor and can break links. Keep the words unless
the user agrees, and list any such change in the report.

The devguide also advises against starting a sentence with a word that must begin with a
lowercase letter, such as a function name. Rephrase the sentence instead.

## Contractions

In the Canonical guide, contractions are fine when they are commonly understood and not
regional, and only in the conversational parts of a document, which it describes as
explanatory text. It lists the ones to use:

"aren't", "can't", "could've", "couldn't", "didn't", "doesn't", "don't", "hadn't",
"hasn't", "haven't", "it's", "isn't", "mustn't", "o'clock", "wasn't", "we'll", "we're",
"we've", "won't", "would've", "wouldn't", "you'd", "you'll", "you're", and "you've".

It lists the ones not to use:

"ain't", "how'd", "how'll", "I'd", "'twas", "something's", "mayn't", "may've", "mightn't",
"might've", "gonna", and "gotta".

House rule: a reference page is not conversational, so it uses no contractions at all.
A contraction that neither list names, such as "they're" or "shouldn't", is an advisory:
prefer a listed contraction or the full form.

## Person and address

Never write in the first person singular. The Canonical guide notes, next to "I'd", that
its documentation does not use the first person. Address the reader as "you". "We" for
the project or its maintainers is acceptable where the original uses it.

## Words and phrases to avoid

The Canonical guide asks writers to avoid jargon, long-winded phrases, and words with
negative connotations, and lists these: "allow", "the ability to", "is able to", "not
only ... but also ...", "eliminate", "execute", "terminate", "kill", "disruptive",
"explosive", "leverage", "ecosystem", "going forward", "in order to", "form factor",
"use case", "end user", and "Linux for human beings".

The guide gives these reasons and replacements:

- "allow" suggests a position of power, as if the writer permits the reader to act;
- "we can" replaces "we have the ability to";
- "Ubuntu can" replaces "Ubuntu is able to";
- "user" replaces "end user".

Common plain replacements for the others: "run" for "execute", "stop" or "end" for
"terminate" and "kill", "use" for "leverage", "to" for "in order to", and "you can" or
"lets you" for "allows you to". Choose the one that keeps the meaning.

The linter reports these as errors (rule "avoid-word"), with their regular inflected
forms ("allows", "allowed", "allowing"). It also matches "are able to".

The Python documentation uses several of these words often; for example, the prose of
the 3.11.0 documentation has 1,166 matches for "allow" and 728 for "execute". The
Canonical rule still applies. Keep such a word only when it is part of a fixed technical
term with no plain equivalent, and list it in the report.

## Plain English, tone, and audience

- **Plain words.** The Canonical guide warns against flowery, official-sounding words
  where plain English would do.
- **Economy.** The devguide says that more documentation is not necessarily better
  documentation, and asks writers to "err on the side of being succinct". Long
  descriptions full of corner cases can make a feature look harder to use than it is.
- **Affirmative tone.** State what the software does and how to use it well. Avoid value
  judgments such as "feature x is dangerous" or "experts only", except for real security
  or crash risks. When a rewrite touches a warning, change only its wording; keep the
  warning and its facts.
- **Respect for the reader.** Lay out the relevant information, show examples that match
  real tasks, and connect the ideas, but do not talk down to the reader or waste their
  time.

## Connected sentences

Make each sentence follow from the one before it. The examples below come from a real
rewrite of a Claude skill.

- **Full sentences instead of shorthand.** Where a colon or a semicolon leaves a
  fragment, write a full sentence. "Every decision needs the user's approval; only the
  timing differs:" became "Every decision needs the user's approval, but when you ask
  depends on how hard the decision is to reverse." A colon that introduces a list or an
  example stays.
- **Conditions first.** Put the condition first, as a clause with a subject. "When
  unsure, treat a decision as hard to reverse" became "If you are unsure which kind a
  decision is, treat it as hard to reverse."
- **Connecting words for what the text already says.** Where the text states a contrast
  or a result, join the sentences with "but", "so", or "instead". When rewriting, add no
  reason that the original does not give, because a reason is a fact.
- **Names instead of short references.** Where a short reference makes the reader look
  back, name the thing in full. "Either doc" became "the requirements doc, the design
  doc".
- **Cases as paragraphs.** Write a list of two cases as two paragraphs that start with
  "If". This is the only change of markup that the skill makes, and it applies only to
  lists whose items are prose.

These changes can make a rewrite a little longer. The concision rule in SKILL.md makes an
exception for this increase, and the report gives the number of prose words before and
after.

Why: the devguide asks writers to connect the ideas (see "Respect for the reader"). The
measurements in "Calibration" show that the pre-2022 documentation joins its sentences
with such words far more often than a Claude skill rewritten with the other rules did.
The linter does not check these patterns, so read the text for them after the linter
passes.

## Numbers and dates

- Spell out the numbers one to nine; use digits from 10 onward. The Canonical guide makes
  exceptions for numbered lists and units of measurement.
- Use commas in numbers of four digits or more: "7,000", not "7000".
- Keep digits in version numbers and in values that the reader types or reads in output,
  such as an exit status or a port number. Changing these would change the meaning.
- Write dates as "1 January 2013", ranges in one month as "1-2 January 2013", and ranges
  across months as "1 January - 2 February 2013".

The linter reports a single digit from "1" to "9" as an advisory (rule "number"). It skips
digits after a capitalized word, as in "Python 3" or "Step 2", digits before a
capitalized word, as in "4 GB" or "1 January", and digits in versions, ranges, and table
cells.

## Grammar

The Canonical guide answers three common questions:

- "Fewer" means not as many; "less" means not as much. A count measured as a quantity or
  a unit takes "less", as in "less than ten pounds".
- "That" defines; "which" adds information and usually follows a comma.
- Splitting an infinitive is fine when it reads better. The aim is to write nothing
  ambiguous or inelegant.

## Signs of AI writing

These patterns come from the "Language and grammar" section of the Wikipedia page and
its section on em dashes. They are paraphrased here; the page has examples.

- **AI vocabulary.** Words that AI text uses far more often than human text: "delve",
  "pivotal", "testament", "vibrant", "crucial", "robust", "showcase", "underscore" (as a
  verb), and others. The linter checks the page's whole list (rule "ai-vocabulary"); see
  "Calibration" for which words are errors.
- **Avoiding "is" and "are".** AI text replaces plain copulas with phrases such as
  "serves as", "stands as", "marks", or "represents", and replaces "has" with "features"
  or "offers". Use "is", "are", and "has".
- **Negative parallelisms.** Forms such as "not only ... but ...", "it is not just ...,
  it is ...", "not X, but Y", and "Y rather than X", which correct a misunderstanding the
  reader never had. State the fact directly.
- **Rule of three.** Lists of three adjectives or three short phrases, used to make a
  point sound complete. Keep a list only when it names real, separate items.
- **Em dashes.** See "Punctuation".

The page also lists signs at the level of content (for example, inflated claims about
significance) and of markup (boldface, inline-header lists, emoji, tables, and curly
quotation marks). Content is out of scope, because a rewrite keeps the meaning. Markup is
out of scope, because markup is never changed. Title case in headings is covered by
"Headings".

The linter cannot see sentence patterns, so read the text against this list after the
linter passes.

## The linter

`scripts/style_lint.py FILE [--type reference|tutorial|howto|readme] [--format md|rst|txt]`

The linter uses the Python standard library only. It reads Markdown (including MyST
directives), reStructuredText, and plain text, and checks prose only. It skips code
blocks, inline code, URLs, email addresses, markup, and text in double quotation marks.
A word written with a capital letter in the middle of a sentence is treated as a name
and skipped by the spelling, word, and vocabulary checks.

| Rule | Level | Checks | Source |
|---|---|---|---|
| uk-spelling | error | British spellings | Canonical spelling table, VarCon |
| avoid-word | error | Words and phrases to avoid | Canonical guide |
| contraction | error | Contractions not to use; first-person contractions; any contraction in a reference page | Canonical guide |
| contraction | advisory | Contractions that neither Canonical list names | Canonical guide |
| ai-vocabulary | error or advisory | The AI vocabulary list | Wikipedia, calibrated |
| first-person | advisory | "I" | Canonical guide |
| heading-case | advisory | Capitalized words after the first word of a heading, other than names | Canonical guide |
| number | advisory | Digits from 1 to 9 in prose | Canonical guide |
| em-dash | advisory | More than 1.86 em dashes per 1,000 prose words, in a document of 300 prose words or more | Wikipedia, calibrated |

The word lists are in `scripts/data/`, and each file names its source. No entry was
written by hand: `uk_us.tsv`, `canonical_avoid.tsv`, `canonical_contractions.tsv`, and
`ai_vocabulary.tsv` are extracted from the sources above, and `proper_nouns.txt` is
derived from the corpora.

Limits:

- A word match cannot tell senses apart, so "underscore" the character and "underscore"
  the verb look the same. Entries with a sense qualifier are therefore advisories.
- Names are recognized only by capitalization, from the corpora and from the document
  itself.
- Contractions ending in "'s" are checked only for "it's" and "something's", because
  other forms look the same as possessives.
- In Markdown, "--" between spaces counts as an em dash; in reStructuredText, "---" does,
  because Sphinx renders it as one.

## Calibration

The linter was run over two corpora of human documentation written before 30 November
2022:

- the Python 3.11.0 documentation: 496 reStructuredText files (all of `Doc/` except
  `license.rst` and `copyright.rst`), 1,101,324 prose words;
- the Ubuntu Server Guide: 156 archived pages, 122,653 prose words.

**AI vocabulary.** A word that neither corpus uses is an error. A word that either corpus
uses, or whose entry carries a sense qualifier, is an advisory, because pre-2022 human
writers used it; the advisory reports how often. No word was dropped. Counts include
inflected forms.

| Word | Python | Server Guide | Level |
|---|---|---|---|
| "bolstered", "deep dive", "delve", "enduring", "garner", "interplay", "meticulous", "meticulously", "pivotal", "testament", "vibrant" | 0 | 0 | error |
| "boasts" (meaning "has"), "tapestry" (abstract noun) | 0 | 0 | advisory (qualifier) |
| "Additionally" (at the start of a sentence) | 63 | 8 | advisory |
| "highlight" (as a verb) | 45 | 7 | advisory |
| "landscape" (abstract noun) | 1 | 4 | advisory |
| "underscore" (as a verb) | 99 | 0 | advisory |
| "enhance" | 39 | 4 | advisory |
| "robust" | 16 | 5 | advisory |
| "valuable" | 7 | 0 | advisory |
| "emphasizing" | 4 | 0 | advisory |
| "showcase" | 3 | 0 | advisory |
| "crucial" | 1 | 2 | advisory |
| "intricate" | 2 | 0 | advisory |
| "align with", "fostering", "intricacies" | 1 each | 0 | advisory |

**Em dashes.** The Python documentation has 308 em dashes, 0.28 per 1,000 prose words.
Of its 384 pages with 300 prose words or more, 285 have none. The 90th, 95th, and 99th
percentiles of the per-page rate are 0.94, 1.86, and 4.57 per 1,000 words, and the
highest rate is 9.0. The Server Guide has one em dash in all its pages; its writers used
spaced hyphens and en dashes instead. The limit of 1.86 is the Python 95th percentile, so
20 of the 384 Python pages (5.2 percent) and none of the 120 Server Guide pages get the
advisory. The minimum of 300 prose words keeps short pages, whose rates are unstable,
out of the check.

**Names.** `proper_nouns.txt` lists 634 words. A word is listed when the corpora
capitalize it in more than half of its uses in the middle of a sentence, and at least
three times; the devguide's special names (Python, Unicode, and Unix) are always listed.
The words of the Canonical "Other common terms" list are never listed, because the guide
writes them in lowercase; this removed "internet", which the corpora capitalize 55 times
and write in lowercase 50 times.

**Hit rates of the linter on the corpora**, as a check of how strict the merged style is.
The rates are per 1,000 prose words:

| Rule | Python | Server Guide |
|---|---|---|
| avoid-word | 2,582 (2.34) | 411 (3.35) |
| heading-case | 1,593 of 4,488 headings | 341 of 1,060 headings |
| number | 467 (0.42) | 58 (0.47) |
| uk-spelling | 342 (0.31) | 19 (0.15) |
| ai-vocabulary, advisories only | 283 (0.26) | 30 (0.24) |
| first-person | 192 (0.17) | 3 (0.02) |
| contraction | 176 (0.16) | 16 (0.13) |
| em-dash | 20 pages | 0 pages |

The source documentation does not follow every rule of the merged style; for example,
both corpora use Canonical's words to avoid. The linter enforces the merged house style,
not either source as it was written.

**Connected sentences.** `tools/voice_stats.py`, in the workspace folder outside this
repository, measures sentence features with the linter's own prose extractor, over prose
blocks only. The rates are per 100 sentences, except where the table says per 100 words.
"Skill before" is a Claude skill after a rewrite with the other rules. "Skill after" is
the same file after the changes in "Connected sentences".

| Measure | Python 3.11.0 | Python how-to and tutorial pages | Server Guide | Skill before | Skill after |
|---|---|---|---|---|---|
| Sentences | 75,577 | 5,419 | 8,415 | 289 | 309 |
| Mean sentence length (words) | 13.4 | 16.0 | 13.9 | 12.3 | 12.0 |
| "because", "so that", "therefore", "this means", "for this reason", "since" | 2.7 | 4.9 | 2.8 | 0.3 | 0.6 |
| "but", "however", "although", "though" | 4.1 | 7.7 | 4.6 | 0.3 | 1.0 |
| "you" and "your" (per 100 words) | 0.6 | 1.7 | 1.8 | 0.4 | 0.6 |
| "a", "an", and "the" (per 100 words) | 11.8 | 10.9 | 10.4 | 13.5 | 13.5 |
| Semicolons | 4.3 | 5.5 | 0.6 | 6.9 | 3.2 |
| Colons | 13.4 | 21.2 | 27.8 | 32.9 | 19.4 |

The counts are word matches, so "since" in its sense of time also counts. Sentence length
and the use of articles in the skill were close to the corpora. The difference was in the
words that connect its sentences. The skill after the changes is still below the corpora,
because its own rules keep reasons out of its text.
