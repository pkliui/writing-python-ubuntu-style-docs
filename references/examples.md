# Examples

Read this file when you need to hear the target voice before writing or rewriting.

## Contents

- Excerpts from the Python 3.11.0 documentation: a tutorial that explains a problem, a
  tutorial that speaks to the reader, a how-to guide, a reference note, release notes,
  and an explanation
- Before and after pairs

## Excerpts from the Python 3.11.0 documentation

Each excerpt is quoted from the documentation sources at tag `v3.11.0` (commit
`deaf509e`), with its file and line numbers under `Doc/`. Every excerpt passes
`scripts/style_lint.py` with no findings. The note after each excerpt says what it shows.

Copyright © 2001-2022 Python Software Foundation; All Rights Reserved. The excerpts are
used under the PSF License Agreement, which is in `LICENSE-PSF.txt` at the root of this
skill. Changes made: line breaks and the two spaces after some sentences are not kept,
and the reStructuredText note directive in the fourth excerpt is shown as plain text. The
words are unchanged.

### A tutorial explains a problem

`tutorial/venv.rst`, lines 11-21, from "Virtual Environments and Packages":

> Python applications will often use packages and modules that don't come as part of the
> standard library. Applications will sometimes need a specific version of a library,
> because the application may require that a particular bug has been fixed or the
> application may be written using an obsolete version of the library's interface.
>
> This means it may not be possible for one Python installation to meet the requirements
> of every application. If application A needs version 1.0 of a particular module but
> application B needs version 2.0, then the requirements are in conflict and installing
> either version 1.0 or 2.0 will leave one application unable to run.

The problem comes before the solution, in plain words and with a concrete case. Versions
stay as digits. "Don't" is a contraction from the Canonical list, in explanatory text.

### A tutorial speaks to the reader

`tutorial/modules.rst`, lines 7-14, from "Modules":

> If you quit from the Python interpreter and enter it again, the definitions you have
> made (functions and variables) are lost. Therefore, if you want to write a somewhat
> longer program, you are better off using a text editor to prepare the input for the
> interpreter and running it with that file as input instead. This is known as creating a
> *script*. As your program gets longer, you may want to split it into several files for
> easier maintenance. You may also want to use a handy function that you've written in
> several programs without copying its definition into each program.

The reader is "you" throughout. A new term, *script*, is named at the point where the
text defines it. Each sentence moves the reader one step further.

### A how-to guide describes a failure

`howto/curses.rst`, lines 127-131, from "Curses Programming with Python":

> A common problem when debugging a curses application is to get your terminal messed up
> when the application dies without restoring the terminal to its previous state. In
> Python this commonly happens when your code is buggy and raises an uncaught exception.
> Keys are no longer echoed to the screen when you type them, for example, which makes
> using the shell difficult.

The text says what goes wrong, when it happens, and what the reader sees, without
alarm or emphasis.

### A reference note states a limit

`library/logging.handlers.rst`, lines 575-580, a note on `DatagramHandler`:

> As UDP is not a streaming protocol, there is no persistent connection between an
> instance of this handler and *host*. For this reason, when using a network socket, a DNS
> lookup might have to be made each time an event is logged, which can introduce some
> latency into the system. If this affects you, you can do a lookup yourself and
> initialize this handler using the looked-up IP address rather than the hostname.

This is the affirmative tone of the devguide: the limit is a plain fact with its cause,
followed by what the reader can do about it. There is no contraction, as the house rule
asks for reference pages.

### Release notes state a change

`whatsnew/3.1.rst`, lines 62-66, from "PEP 372: Ordered Dictionaries":

> The OrderedDict API is substantially the same as regular dictionaries but will iterate
> over keys and values in a guaranteed order depending on when a key was first inserted.
> If a new entry overwrites an existing entry, the original insertion position is left
> unchanged. Deleting an entry and reinserting it will move it to the end.

The note describes behavior and nothing else: no claims about how important the change
is, and no adjectives of praise.

### An explanation answers a question

`faq/design.rst`, lines 670-674, from the answer to "Why doesn't Python have a "with"
statement for attribute assignments?":

> Python uses dynamic types. It is impossible to know in advance which attribute will be
> referenced at runtime. Member attributes may be added or removed from objects on the
> fly. This makes it impossible to know, from a simple reading, what attribute is being
> referenced: a local one, a global one, or a member attribute?

Short declarative sentences build the answer. "Is" and "are" carry the statements, where
AI text tends to write "serves as" or "represents".

## Before and after pairs

Pairs are added here only from real rewrites that the user approved. There are none yet.
