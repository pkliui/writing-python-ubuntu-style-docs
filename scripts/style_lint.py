#!/usr/bin/env python3
"""Check the prose of a technical document against the house style of this skill.

Usage:
    style_lint.py FILE [--type {reference,tutorial,howto,readme}] [--format {md,rst,txt}]
                  [--original ORIGINAL]

The linter reads prose only. It skips code blocks, inline code, URLs, markup, and text in
double quotation marks, so code and quoted text are never reported. The format comes from
the file extension (.md, .rst, anything else is plain text) unless --format is given.
For a rewrite, --original names a copy of the text before the rewrite; the linter then
compares the number of prose words and reports a rewrite that is longer.

Each finding is printed as "path:line: LEVEL rule: message". An ERROR breaks a house rule.
An ADVISORY needs a judgment: change the text only if the change clearly improves it. The
exit status is 1 if there is at least one error, 2 for a usage error, and 0 otherwise.

The word lists are in the data directory next to this script; each file names its source.
"""

import argparse
import bisect
import html
import re
import sys
import zlib
from dataclasses import dataclass, field
from pathlib import Path

DATA_DIR = Path(__file__).resolve().parent / "data"
PLACEHOLDER = "CODE"  # inline code becomes "CODE" plus five letters taken from its content
DOC_TYPES = ("reference", "tutorial", "howto", "readme")
FORMATS = {".md": "md", ".markdown": "md", ".rst": "rst", ".rest": "rst"}

# Em-dash advisory (see references/house-style.md). The limit is the 95th percentile of the
# per-page rate in the Python 3.11.0 docs, over pages with at least EM_DASH_MIN_WORDS prose
# words; the Server Guide has one em dash in all its pages, so its percentile is 0.
EM_DASH_MIN_WORDS = 300
EM_DASH_PER_1000 = 1.86

# Concision checks (see references/house-style.md). The sentence limits are the 95th and
# 99th percentiles of sentence length in the Python 3.11.0 docs; the Server Guide's are 30
# and 41 words. A repeated sentence or phrase is reported from REPEAT_MIN_WORDS tokens
# (words, numbers, and symbols; see REPEAT_TOKEN).
LONG_SENTENCE_ADVISORY = 31
LONG_SENTENCE_ERROR = 43
REPEAT_MIN_WORDS = 8
DOUBLED_WORD = re.compile(r"\b([A-Za-z]+)(?:[ \t]{1,2}|[ \t]*\n[ \t]*)\1\b", re.I)

WORD = re.compile(r"[A-Za-z]+(?:'[A-Za-z]+)*")
# The repetition checks also compare numbers and symbols, so "section 2" and "section 3",
# or "§2" and "§3", are different sentences. Sentence length still counts WORD only.
REPEAT_TOKEN = re.compile(r"[A-Za-z0-9]+(?:['.][A-Za-z0-9]+)*|[^\w\s.,;:!?'\"()\[\]{}*`-]+")
URL = re.compile(r"\b(?:https?|ftp)://\S+|\bwww\.[\w.-]+\S*")
EMAIL = re.compile(r"\b[\w.+-]+@[\w-]+\.[\w.-]+\b")
QUOTED = re.compile('"[^"]*"|\u201c[^\u201d]*\u201d')
SENTENCE_SKIP = set(" \t\"'([{*_\u201c\u2018")


@dataclass
class Block:
    kind: str  # "prose", "heading", or "cell"
    lines: list = field(default_factory=list)  # [(line_number, text)]


@dataclass
class Finding:
    line: int
    level: str  # "ERROR" or "ADVISORY"
    rule: str
    message: str
    term: str = ""


def code_token(content):
    """Return one word that stands for a piece of inline code.

    The word keeps the sentence shape for the other checks, and different code gives a
    different word, so two sentences that differ only in their code are not duplicates.
    """
    number = zlib.crc32(content.encode("utf-8"))
    letters = ""
    for _ in range(5):
        number, rest = divmod(number, 26)
        letters += chr(ord("a") + rest)
    return PLACEHOLDER + letters


CODE_TOKEN = re.compile(PLACEHOLDER + "[a-z]{5}")


def indent_of(line):
    return len(line) - len(line.lstrip(" "))


def normalize(text):
    return html.unescape(text).replace("\u2019", "'").replace("\u2018", "'")


# --- Markdown -------------------------------------------------------------------------

MD_FENCE = re.compile(r"^(\s{0,3})(`{3,}|~{3,}|:{3,})\s*(.*)$")
MD_ATX = re.compile(r"^\s{0,3}#{1,6}(?:\s+(.*?))?(?:\s+#+)?\s*$")
MD_SETEXT = re.compile(r"^\s{0,3}(?:=+|-+)\s*$")
MD_RULE = re.compile(r"^\s{0,3}([-*_])(?:\s*\1){2,}\s*$")
MD_LIST = re.compile(r"^(\s*)(?:[-*+]|\d{1,9}[.)])(?:\s+\[[ xX]\])?\s+")
MD_REF_DEF = re.compile(r"^\s{0,3}\[[^\]]+\]:\s*\S")
MD_OPTION = re.compile(r"^\s*:[\w-]+:")
MD_ROLE = re.compile(r"\{[\w:.-]+\}(`+)(.+?)\1")
MD_CODE = re.compile(r"(`+)(.+?)\1")
MD_IMAGE = re.compile(r"!\[[^\]]*\]\([^)]*\)")
MD_LINK = re.compile(r"\[([^\]]*)\]\([^)]*\)")
MD_REF_LINK = re.compile(r"\[([^\]]*)\]\[[^\]]*\]")
MD_FOOTNOTE = re.compile(r"\[\^[^\]]+\]")
MD_AUTOLINK = re.compile(r"<(?:https?|ftp|mailto):[^>]*>")
HTML_TAG = re.compile(r"</?[A-Za-z][^>]*>")
MD_ESCAPE = re.compile(r"\\([\\`*_{}\[\]()#+\-.!|~])")
MD_EMPHASIS = re.compile(r"\*+|~~|(?<![A-Za-z0-9])_+|_+(?![A-Za-z0-9])")

# Directive names whose body is code or data, not prose (reST and MyST).
CODE_DIRECTIVES = {
    "code-block", "code", "code-cell", "sourcecode", "literalinclude", "highlight",
    "productionlist", "doctest", "testcode", "testoutput", "testsetup", "testcleanup",
    "raw", "math", "toctree", "index", "include", "image", "csv-table", "tabularcolumns",
    "graphviz", "digraph", "parsed-literal", "moduleauthor", "sectionauthor", "module",
    "currentmodule", "audit-event", "mermaid", "eval-rst",
}


def clean_md(text):
    text = MD_ROLE.sub(lambda m: code_token(m.group(0)), text)
    text = MD_CODE.sub(lambda m: code_token(m.group(2)), text)
    text = MD_IMAGE.sub("", text)
    text = MD_LINK.sub(r"\1", text)
    text = MD_REF_LINK.sub(r"\1", text)
    text = MD_FOOTNOTE.sub("", text)
    text = MD_AUTOLINK.sub("", text)
    text = URL.sub("", text)
    text = EMAIL.sub("", text)
    text = HTML_TAG.sub("", text)
    text = MD_ESCAPE.sub(r"\1", text)
    text = MD_EMPHASIS.sub("", text)
    return normalize(text)


def split_cells(line):
    return [cell.strip() for cell in re.split(r"(?<!\\)\|", line.strip().strip("|"))]


def extract_md(text):
    lines = text.expandtabs(4).splitlines()
    blocks, current = [], None
    fence = None  # (character, length, is_code)
    fence_options = False
    in_comment = in_table = False
    list_indent = None  # text indent of the current list item
    previous_blank = True

    def flush():
        nonlocal current
        if current and current.lines:
            blocks.append(current)
        current = None

    def add(kind, number, value):
        nonlocal current
        if current is None or current.kind != kind:
            flush()
            current = Block(kind)
        current.lines.append((number, value))

    start = 0
    if lines and lines[0].strip() == "---":  # front matter
        for k in range(1, len(lines)):
            if lines[k].strip() in ("---", "..."):
                start = k + 1
                break
    i = start
    while i < len(lines):
        line, number = lines[i], i + 1
        stripped = line.strip()
        if in_comment:
            if "-->" in line:
                in_comment = False
            i += 1
            continue
        if fence is not None:
            char, length, is_code = fence
            if re.match(r"^\s{0,3}" + re.escape(char) + "{" + str(length) + r",}\s*$", line):
                fence = None
                flush()
            elif not is_code:
                if fence_options and MD_OPTION.match(line):
                    pass
                elif stripped:
                    fence_options = False
                    add("prose", number, clean_md(stripped))
                else:
                    fence_options = False
                    flush()
            i += 1
            continue
        if "<!--" in line:
            before, _, after = line.partition("<!--")
            if "-->" not in after:
                in_comment = True
            line = before + after.partition("-->")[2] if "-->" in after else before
            stripped = line.strip()
            if not stripped:
                i += 1
                continue
        if not stripped:
            flush()
            in_table = False
            previous_blank = True
            i += 1
            continue
        indent = indent_of(line)
        if list_indent is not None and previous_blank and indent < list_indent and not MD_LIST.match(line):
            list_indent = None
        code_indent = 4 if list_indent is None else list_indent + 4
        if previous_blank and indent >= code_indent:  # indented code block
            while i < len(lines) and (not lines[i].strip() or indent_of(lines[i]) >= code_indent):
                i += 1
            flush()
            continue
        previous_blank = False
        match = MD_FENCE.match(line)
        if match:
            flush()
            marker, info = match.group(2), match.group(3).strip()
            name = re.match(r"\{([\w:.-]+)\}", info)
            is_code = not name or name.group(1).split(":")[-1].lower() in CODE_DIRECTIVES
            if marker[0] == ":" and not name:
                i += 1
                continue
            fence = (marker[0], len(marker), is_code)
            fence_options = True
            i += 1
            continue
        if current is not None and current.kind == "prose" and MD_SETEXT.match(line):
            current.kind = "heading"  # setext underline: the paragraph above is a heading
            flush()
            i += 1
            continue
        if MD_RULE.match(line):
            flush()
            i += 1
            continue
        match = MD_ATX.match(line)
        if match:
            flush()
            blocks.append(Block("heading", [(number, clean_md(match.group(1) or ""))]))
            i += 1
            continue
        if i + 1 < len(lines) and MD_SETEXT.match(lines[i + 1]) and lines[i + 1].strip() and current is None:
            blocks.append(Block("heading", [(number, clean_md(stripped))]))
            i += 2
            continue
        if MD_REF_DEF.match(line):
            i += 1
            continue
        is_separator = "|" in line and "-" in line and re.fullmatch(r"[\s|:-]+", line)
        next_is_separator = (
            i + 1 < len(lines)
            and "|" in lines[i + 1]
            and "-" in lines[i + 1]
            and re.fullmatch(r"[\s|:-]+", lines[i + 1])
        )
        if is_separator or next_is_separator or (in_table and "|" in line):
            flush()
            in_table = True
            if not is_separator:
                for cell in split_cells(line):
                    if cell:
                        blocks.append(Block("cell", [(number, clean_md(cell))]))
            i += 1
            continue
        content = stripped
        while content.startswith(">"):
            content = content[1:].lstrip()
        match = MD_LIST.match(line)
        if match:
            flush()
            list_indent = len(match.group(0))
            content = line[len(match.group(0)):].strip()
        add("prose", number, clean_md(content))
        i += 1
    flush()
    return blocks


# --- reStructuredText -----------------------------------------------------------------

RST_ADORNMENT = re.compile(r"^([!-/:-@\[-`{-~])\1{2,}\s*$")
RST_DIRECTIVE = re.compile(r"^(\s*)\.\.\s+([A-Za-z][\w.:-]*?)::(?:\s+(.*))?$")
RST_EXPLICIT = re.compile(r"^(\s*)\.\.(?:\s|$)")
RST_FOOTNOTE = re.compile(r"^\s*\.\.\s+\[[^\]]+\]\s+(.*)$")
RST_GRID_BORDER = re.compile(r"^\s*\+[-=+:]+\+\s*$")
RST_SIMPLE_BORDER = re.compile(r"^\s*=+(?:\s+=+)+\s*$")
RST_FIELD = re.compile(r"^\s*:(?!\s)([^:`]+?):(?:\s+(.*))?$")
RST_OPTION = re.compile(r"^\s*:[\w-]+:")
RST_ITEM = re.compile(r"^(\s*)(?:[-*+\u2022]|\d+[.)]|#[.)]|\(\d+\)|[a-zA-Z][.)])\s+")
RST_LINE_BLOCK = re.compile(r"^(\s*)\|\s+")
RST_ANONYMOUS_TARGET = re.compile(r"^\s*__\s")
RST_PROSE_ARGUMENT = {
    "note", "warning", "tip", "important", "caution", "attention", "danger", "error",
    "hint", "admonition", "seealso", "versionadded", "versionchanged", "deprecated",
    "deprecated-removed", "sidebar", "topic", "rubric", "centered", "impl-detail",
}
RST_VERSION = re.compile(r"^\s*\d+(?:\.\d+)*(?:\s+\d+(?:\.\d+)*)?\s*")
RST_TEXT_ROLE = re.compile(r":(?:std:)?term:`([^`<]*?)\s*(?:<[^`>]*>)?`")
RST_TITLED_ROLE = re.compile(r":(?:std:)?(?:ref|doc|any):`([^`<]+?)\s*<[^`>]*>`")
RST_ROLE = re.compile(r":[\w:+.-]+:`[^`]*`")
RST_LINK = re.compile(r"`([^`<]*?)\s*<[^`>]*>`__?")
RST_REFERENCE = re.compile(r"`([^`]+)`__?")
RST_INTERPRETED = re.compile(r"`[^`]+`")
RST_FOOTNOTE_REF = re.compile(r"\s?\[(?:#[\w-]*|\*|\d+|[\w.-]+)\]_")
RST_SUBSTITUTION = re.compile(r"\|[^|\s][^|]*?\|_{0,2}")


def clean_rst(text):
    text = re.sub(r"``(.+?)``", lambda m: code_token(m.group(1)), text)
    text = RST_TEXT_ROLE.sub(r"\1", text)
    text = RST_TITLED_ROLE.sub(r"\1", text)
    text = RST_ROLE.sub(lambda m: code_token(m.group(0)), text)
    text = RST_LINK.sub(r"\1", text)
    text = RST_REFERENCE.sub(r"\1", text)
    text = RST_INTERPRETED.sub(lambda m: code_token(m.group(0)), text)
    text = RST_FOOTNOTE_REF.sub("", text)
    text = RST_SUBSTITUTION.sub(lambda m: code_token(m.group(0)), text)
    text = URL.sub("", text)
    text = EMAIL.sub("", text)
    text = text.replace("**", "").replace("*", "")
    text = text.replace("\\ ", "")
    text = re.sub(r"\\(.)", r"\1", text)
    return normalize(text)


def extract_rst(text):
    lines = text.expandtabs(8).splitlines()
    blocks, current = [], None
    current_indent = None
    skip_base = None  # skip blank lines and lines indented more than this
    literal_base = None  # indent of a paragraph that ended with "::"
    in_doctest = in_grid = False

    def flush():
        nonlocal current, current_indent
        if current and current.lines:
            blocks.append(current)
        current, current_indent = None, None

    i = 0
    while i < len(lines):
        line, number = lines[i], i + 1
        stripped = line.strip()
        indent = indent_of(line)
        if skip_base is not None:
            if not stripped or indent > skip_base:
                i += 1
                continue
            skip_base = None
        if in_doctest:
            if stripped:
                i += 1
                continue
            in_doctest = False
        if not stripped:
            flush()
            in_grid = False
            i += 1
            continue
        if literal_base is not None:
            base, literal_base = literal_base, None
            if indent > base:
                skip_base = base
                continue
        if RST_ADORNMENT.match(line):
            flush()
            i += 1
            continue
        if i + 1 < len(lines) and RST_ADORNMENT.match(lines[i + 1]) and current is None:
            blocks.append(Block("heading", [(number, clean_rst(stripped))]))
            i += 2
            continue
        match = RST_DIRECTIVE.match(line)
        if match:
            flush()
            base = len(match.group(1))
            name = match.group(2).split(":")[-1].lower()
            header = [(number, match.group(3) or "")]
            j = i + 1
            while j < len(lines) and lines[j].strip() and indent_of(lines[j]) > base:
                header.append((j + 1, lines[j].strip()))
                j += 1
            if name in CODE_DIRECTIVES:
                skip_base = base
                i += 1
                continue
            if name in RST_PROSE_ARGUMENT:
                block = Block("prose")
                for k, (line_number, value) in enumerate(header):
                    if RST_OPTION.match(value):
                        continue
                    if k == 0 and name.startswith(("version", "deprecated")):
                        value = RST_VERSION.sub("", value)
                    if value:
                        block.lines.append((line_number, clean_rst(value)))
                if block.lines:
                    blocks.append(block)
            i = j
            continue
        if RST_EXPLICIT.match(line) or RST_ANONYMOUS_TARGET.match(line):
            flush()
            match = RST_FOOTNOTE.match(line)
            if match:
                current, current_indent = Block("prose", [(number, clean_rst(match.group(1)))]), indent + 3
            else:
                skip_base = indent
            i += 1
            continue
        if stripped.startswith(">>>"):
            flush()
            in_doctest = True
            i += 1
            continue
        if RST_GRID_BORDER.match(line):
            flush()
            in_grid = True
            i += 1
            continue
        if in_grid and stripped.startswith("|"):
            for cell in split_cells(stripped):
                if cell:
                    blocks.append(Block("cell", [(number, clean_rst(cell))]))
            i += 1
            continue
        if RST_SIMPLE_BORDER.match(line):
            flush()
            i += 1
            continue
        content, text_indent = stripped, indent
        match = RST_FIELD.match(line)
        item = RST_ITEM.match(line) or RST_LINE_BLOCK.match(line)
        if match:
            flush()
            content, text_indent = match.group(2) or "", indent + 3
        elif item:
            flush()
            content, text_indent = line[len(item.group(0)):].strip(), len(item.group(0))
        elif current is not None and indent != current_indent:
            flush()
        if content.endswith("::"):
            content = content[:-2].rstrip() if content.endswith(" ::") or content == "::" else content[:-1]
            literal_base = text_indent if current is None else current_indent
        if current is None:
            current, current_indent = Block("prose"), text_indent
        if content:
            current.lines.append((number, clean_rst(content)))
        i += 1
    flush()
    return blocks


# --- Plain text -----------------------------------------------------------------------


def extract_txt(text):
    lines = text.expandtabs(4).splitlines()
    blocks, current = [], None
    previous_blank, in_code = True, False
    for i, line in enumerate(lines):
        stripped = line.strip()
        if not stripped:
            if current and current.lines:
                blocks.append(current)
            current, previous_blank = None, True
            continue
        if in_code and indent_of(line) >= 4:
            continue
        in_code = previous_blank and indent_of(line) >= 4
        previous_blank = False
        if in_code or stripped.startswith(("$ ", ">>> ")):
            continue
        if current is None:
            current = Block("prose")
        current.lines.append((i + 1, normalize(EMAIL.sub("", URL.sub("", stripped)))))
    if current and current.lines:
        blocks.append(current)
    return blocks


def extract_blocks(text, fmt):
    return {"md": extract_md, "rst": extract_rst, "txt": extract_txt}[fmt](text)


# --- Data -----------------------------------------------------------------------------


def read_tsv(path):
    rows = [line.split("\t") for line in path.read_text(encoding="utf-8").splitlines()
            if line and not line.startswith("#")]
    header = rows[0]
    return [dict(zip(header, row + [""] * (len(header) - len(row)))) for row in rows[1:]]


def word_pattern(word):
    """Match a listed word with regular inflections: -s, -es, -d, -ed, -ing."""
    if len(word) < 4:
        return re.escape(word)
    stem = word
    for suffix in ("ing", "ed", "es", "s", "e"):
        if word.endswith(suffix) and len(word) - len(suffix) >= 4:
            stem = word[: -len(suffix)]
            break
    return re.escape(stem) + "(?:e|es|s|ed|d|ing)?"


def phrase_pattern(phrase):
    if phrase == "not only...but also...":
        return re.compile(r"\bnot only\b[^.!?]*?\bbut also\b", re.I)
    if phrase == "is able to":
        return re.compile(r"\b(?:is|are) able to\b", re.I)
    words = [word_pattern(word) for word in phrase.split()]
    return re.compile(r"\b" + r"[\s-]+".join(words) + r"\b", re.I)


def load_data(data_dir=DATA_DIR):
    uk = {row["british"]: row["american"] for row in read_tsv(data_dir / "uk_us.tsv")}
    data = {
        "uk_words": {key: value for key, value in uk.items() if " " not in key},
        "uk_phrases": [(re.compile(r"\b" + re.escape(key).replace(r"\ ", r"\s+") + r"\b", re.I), key, value)
                       for key, value in uk.items() if " " in key],
        "avoid": [(phrase_pattern(row["phrase"]), row["phrase"], row["note"])
                  for row in read_tsv(data_dir / "canonical_avoid.tsv")],
        "ai": [(phrase_pattern(row["word"].lower()), row["word"], row["qualifier"], row["severity"],
                int(row.get("python_hits") or 0) + int(row.get("server_guide_hits") or 0))
               for row in read_tsv(data_dir / "ai_vocabulary.tsv")],
        "contractions": {row["contraction"]: row for row in read_tsv(data_dir / "canonical_contractions.tsv")},
        "proper_nouns": set(),
    }
    nouns = data_dir / "proper_nouns.txt"
    if nouns.exists():
        data["proper_nouns"] = {line.strip().lower() for line in nouns.read_text(encoding="utf-8").splitlines()
                                if line.strip() and not line.startswith("#")}
    return data


# --- Checks ---------------------------------------------------------------------------

CONTRACTION = re.compile(
    r"(?<![\w'])(?:[A-Za-z]+n't|[A-Za-z]+'(?:re|ve|ll|d|m)|it's|something's|'twas|gonna|gotta)(?![\w'])",
    re.I,
)
FIRST_PERSON = re.compile(r"(?<![\w/'.-])I(?![\w/'.-])")
DIGIT = re.compile(r"(?<![\w.,/:%#+$(\u2013-])[1-9](?![\w.,/:%)\u2013-])")
EM_DASH = {
    "md": re.compile("\u2014|(?<!-)---(?!-)|(?<=\\s)--(?=\\s)"),
    "rst": re.compile("\u2014|(?<!-)---(?!-)"),
    "txt": re.compile("\u2014|(?<=\\s)--(?=\\s)"),
}
HEADING_BREAK = re.compile("[:?!.]|\u2014|\u2013|---|--")


class Document:
    """The prose of a file as one string, with a map from offsets to lines and blocks."""

    def __init__(self, blocks):
        parts, self.line_starts, self.line_numbers = [], [], []
        self.block_starts, self.block_kinds = [], []
        position = 0
        for block in blocks:
            text = QUOTED.sub(lambda m: re.sub(r"[^\n]", " ", m.group(0)),
                              "\n".join(value for _, value in block.lines))
            self.block_starts.append(position)
            self.block_kinds.append(block.kind)
            for (number, _), value in zip(block.lines, text.split("\n")):
                value = value or " "  # an empty line would read as a block boundary
                self.line_starts.append(position)
                self.line_numbers.append(number)
                parts.append(value + "\n")
                position += len(value) + 1
            parts.append("\n")
            position += 1
        self.text = "".join(parts)

    def line(self, offset):
        return self.line_numbers[bisect.bisect_right(self.line_starts, offset) - 1]

    def kind(self, offset):
        return self.block_kinds[bisect.bisect_right(self.block_starts, offset) - 1]

    def sentence_start(self, offset):
        j = offset - 1
        while j >= 0:
            char = self.text[j]
            if char == "\n" and j > 0 and self.text[j - 1] == "\n":
                return True
            if char not in SENTENCE_SKIP and char != "\n":
                return char in ".!?:"
            j -= 1
        return True


def title_form(word):
    return word[:1].isupper() and len(word) > 1 and word[1:].islower()


def looks_like_name(doc, match):
    """A capitalized word in the middle of a sentence is treated as a name or a label."""
    return doc.kind(match.start()) != "heading" and title_form(match.group(0)) and not doc.sentence_start(match.start())


def prose_stats(doc, dash_pattern):
    """Return (words, em dashes, offset of the first em dash) for the non-heading prose."""
    words = dashes = 0
    first_dash = None
    ends = doc.block_starts[1:] + [len(doc.text)]
    for start, end, kind in zip(doc.block_starts, ends, doc.block_kinds):
        if kind == "heading":
            continue
        segment = doc.text[start:end]
        words += len(WORD.findall(segment))
        for match in dash_pattern.finditer(segment):
            dashes += 1
            first_dash = start + match.start() if first_dash is None else first_dash
    return words, dashes, first_dash


SENTENCE_END = re.compile(r"[.!?]+(?=\s+[A-Z\"'(\[]|\s*$)")


def sentences(doc, token=WORD):
    """Yield (start offset, token list) for each sentence of the prose blocks.

    The tokens are words by default; pass REPEAT_TOKEN to keep numbers and symbols too.
    """
    ends = doc.block_starts[1:] + [len(doc.text)]
    for start, end, kind in zip(doc.block_starts, ends, doc.block_kinds):
        if kind != "prose":
            continue
        segment = doc.text[start:end].rstrip()
        position = 0
        for match in SENTENCE_END.finditer(segment):
            piece = segment[position: match.end()]
            words = token.findall(piece)
            if words:
                offset = start + position + (len(piece) - len(piece.lstrip()))
                yield offset, words
            position = match.end()
        piece = segment[position:]
        words = token.findall(piece)
        if words:
            yield start + position + (len(piece) - len(piece.lstrip())), words


def check_document(blocks, fmt, doc_type, data, dash_pattern=None):
    doc = Document(blocks)
    text = doc.text
    findings = []

    def report(offset, level, rule, message, term=""):
        findings.append(Finding(doc.line(offset), level, rule, message, term))

    for match in WORD.finditer(text):
        american = data["uk_words"].get(match.group(0).lower())
        if american and not looks_like_name(doc, match) and match.group(0).lower() not in data["proper_nouns"]:
            report(match.start(), "ERROR", "uk-spelling",
                   f'"{match.group(0)}" is British spelling; use "{american}"', match.group(0).lower())
    for pattern, key, american in data["uk_phrases"]:
        for match in pattern.finditer(text):
            report(match.start(), "ERROR", "uk-spelling", f'"{match.group(0)}" is British usage; use "{american}"', key)

    for pattern, phrase, note in data["avoid"]:
        for match in pattern.finditer(text):
            if looks_like_name(doc, match):
                continue
            advice = f" ({note})" if note else ""
            report(match.start(), "ERROR", "avoid-word",
                   f'"{match.group(0)}" is on the Canonical list of words and phrases to avoid{advice}', phrase)

    for pattern, word, qualifier, severity, corpus_hits in data["ai"]:
        for match in pattern.finditer(text):
            if looks_like_name(doc, match):
                continue
            sense = f", {qualifier}" if qualifier else ""
            times = "once" if corpus_hits == 1 else f"{corpus_hits} times"
            usage = f"; the pre-2022 corpora use it {times}" if corpus_hits else ""
            report(match.start(), "ERROR" if severity == "error" else "ADVISORY", "ai-vocabulary",
                   f'"{match.group(0)}" is on the Wikipedia list of AI vocabulary words{sense}{usage}', word)

    for match in CONTRACTION.finditer(text):
        form = match.group(0).lower()
        row = data["contractions"].get(form)
        if row and row["status"] == "avoid":
            note = f" ({row['note']})" if row["note"] else ""
            report(match.start(), "ERROR", "contraction", f'"{match.group(0)}" is on the Canonical list of contractions not to use{note}', form)
        elif form.startswith("i'"):
            report(match.start(), "ERROR", "contraction", f'"{match.group(0)}" is first person; the documentation does not use "I"', form)
        elif doc_type == "reference":
            report(match.start(), "ERROR", "contraction", f'"{match.group(0)}" is a contraction; reference pages use the full form', form)
        elif not row:
            report(match.start(), "ADVISORY", "contraction", f'"{match.group(0)}" is not on the Canonical list of contractions you can use', form)

    for match in FIRST_PERSON.finditer(text):
        report(match.start(), "ADVISORY", "first-person", '"I" is first person; write for the reader, as "you"', "I")

    proper = set(data["proper_nouns"])
    lower_seen, capital_seen = set(), set()
    for match in WORD.finditer(text):
        if doc.kind(match.start()) == "heading":
            continue
        word = match.group(0)
        if word.islower():
            lower_seen.add(word)
        elif title_form(word) and not doc.sentence_start(match.start()):
            capital_seen.add(word.lower())
    proper |= capital_seen - lower_seen
    for start, kind in zip(doc.block_starts, doc.block_kinds):
        if kind != "heading":
            continue
        heading = text[start: text.index("\n", start)]
        flagged, first = [], True
        for piece in re.split(f"({HEADING_BREAK.pattern})", heading):
            if HEADING_BREAK.fullmatch(piece or " "):
                first = True
                continue
            for word in WORD.findall(piece):
                if not first and title_form(word) and word.lower() not in proper:
                    flagged.append(word)
                first = False
        if flagged:
            words = ", ".join(f'"{word}"' for word in flagged)
            report(start, "ADVISORY", "heading-case",
                   f"possible title case ({words}); headings use sentence case, with capitals only for names", heading)

    for match in DIGIT.finditer(text):
        if doc.kind(match.start()) != "prose":
            continue
        before = WORD.findall(text[max(0, match.start() - 40): match.start()])
        after = WORD.findall(text[match.end(): match.end() + 40])
        if (before and before[-1][:1].isupper() and text[match.start() - 1] == " ") or (after and after[0][:1].isupper()):
            continue
        report(match.start(), "ADVISORY", "number",
               f'"{match.group(0)}" as a digit; numbers below 10 are spelled out, except in numbered lists and units of measurement',
               match.group(0))

    words, dashes, first_dash = prose_stats(doc, dash_pattern or EM_DASH[fmt])
    if words >= EM_DASH_MIN_WORDS and dashes * 1000 / words > EM_DASH_PER_1000:
        report(first_dash, "ADVISORY", "em-dash",
               f"{dashes} em dashes in {words} prose words ({dashes * 1000 / words:.1f} per 1,000; "
               f"the limit is {EM_DASH_PER_1000:g}); consider commas, parentheses, or colons",
               "em-dash")

    check_concision(doc, report)

    findings.sort(key=lambda finding: finding.line)
    return findings, words


def check_concision(doc, report):
    """Report doubled words, long sentences, and repeated sentences and phrases."""
    text = doc.text
    for match in DOUBLED_WORD.finditer(text):
        if doc.kind(match.start()) == "prose" and not CODE_TOKEN.fullmatch(match.group(1)):
            report(match.start(), "ERROR", "doubled-word",
                   f'"{match.group(1)} {match.group(1)}": the same word twice in a row', match.group(1).lower())

    sentence_list = list(sentences(doc))
    for offset, words in sentence_list:
        count = len(words)
        if count > LONG_SENTENCE_ERROR:
            report(offset, "ERROR", "long-sentence",
                   f"a sentence of {count} words; split sentences longer than {LONG_SENTENCE_ERROR} words", str(count))
        elif count > LONG_SENTENCE_ADVISORY:
            report(offset, "ADVISORY", "long-sentence",
                   f"a sentence of {count} words; consider splitting sentences longer than {LONG_SENTENCE_ADVISORY} words",
                   str(count))

    repeat_list = list(sentences(doc, REPEAT_TOKEN))
    first_seen, repeated = {}, set()
    for index, (offset, words) in enumerate(repeat_list):
        if len(words) < REPEAT_MIN_WORDS:
            continue
        key = " ".join(word.lower() for word in words)
        if key in first_seen:
            repeated.update((index, first_seen[key][0]))
            report(offset, "ERROR", "repeated-sentence",
                   f"this sentence repeats the one on line {doc.line(first_seen[key][1])}", key)
        else:
            first_seen[key] = (index, offset)

    tokens = []  # (word, offset of the sentence); None separates sentences
    for index, (offset, words) in enumerate(repeat_list):
        if index not in repeated:
            tokens.extend((word.lower(), offset) for word in words)
            tokens.append(None)
    first_gram, run_end = {}, -1
    for index in range(len(tokens) - REPEAT_MIN_WORDS + 1):
        window = tokens[index: index + REPEAT_MIN_WORDS]
        if None in window:
            continue
        gram = tuple(word for word, _ in window)
        first = first_gram.setdefault(gram, index)
        if index - first < REPEAT_MIN_WORDS:
            continue
        if index > run_end:  # report each repeated stretch once, at its start
            end = index + REPEAT_MIN_WORDS
            while end < len(tokens) and tokens[end] is not None and first + end - index < index \
                    and tokens[first + end - index] is not None and tokens[first + end - index][0] == tokens[end][0]:
                end += 1
            phrase = [word for word, _ in tokens[index:end]]
            shown = " ".join(phrase[:12]) + (" ..." if len(phrase) > 12 else "")
            report(window[0][1], "ADVISORY", "repeated-phrase",
                   f'"{shown}" ({len(phrase)} words) repeats a phrase from line {doc.line(tokens[first][1])}',
                   " ".join(phrase))
            run_end = end - REPEAT_MIN_WORDS


def lint_text(text, fmt, doc_type=None, data=None):
    data = data or load_data()
    findings, _ = check_document(extract_blocks(text, fmt), fmt, doc_type, data)
    return findings


def prose_words(text, fmt):
    """Count the prose words of a text, as the em-dash and length checks count them."""
    return prose_stats(Document(extract_blocks(text, fmt)), EM_DASH[fmt])[0]


def main(argv=None):
    parser = argparse.ArgumentParser(description="Check the prose of a document against the house style.")
    parser.add_argument("file", help="the Markdown, reStructuredText, or plain-text file to check")
    parser.add_argument("--type", choices=DOC_TYPES, help="the document type; reference pages use no contractions")
    parser.add_argument("--format", choices=("md", "rst", "txt"), help="override the format taken from the file extension")
    parser.add_argument("--original", help="for a rewrite: a copy of the text before the rewrite")
    args = parser.parse_args(argv)
    path = Path(args.file)
    fmt = args.format or FORMATS.get(path.suffix.lower(), "txt")
    text = path.read_text(encoding="utf-8", errors="replace")
    findings = lint_text(text, fmt, args.type)
    if args.original:
        before = prose_words(Path(args.original).read_text(encoding="utf-8", errors="replace"), fmt)
        after = prose_words(text, fmt)
        change = f"{(after - before) / before:+.0%}" if before else "n/a"
        print(f"{args.file}: {after} prose words; the original has {before} ({change})")
        if after > before:
            findings.insert(0, Finding(1, "ERROR", "rewrite-length",
                                       f"the rewrite has {after} prose words and the original {before}; "
                                       "a rewrite keeps every fact and is no longer than the original"))
    for finding in findings:
        print(f"{args.file}:{finding.line}: {finding.level} {finding.rule}: {finding.message}")
    errors = sum(finding.level == "ERROR" for finding in findings)
    print(f"{errors} errors, {len(findings) - errors} advisories")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
