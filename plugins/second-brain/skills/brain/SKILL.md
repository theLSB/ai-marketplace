---
name: brain
description: Store, update or look up something in the user's second brain - a folder of linked, labeled notes. Fires when the user asks to put something in the brain, remember it for later, check what the brain knows, or says yes to an offer to store something. Not for session logs or handoffs.
argument-hint: "`add <topic>`, `find <words>`, or nothing"
disable-model-invocation: false
---

The second brain is a flat folder of markdown notes, one topic per file. Each note carries a
few labels and a one-line cue in its frontmatter and links to other notes with a reason.
The session header names the folder and lists every label with its count. If there is no
header in context, run `brain header` to get it.

The brain is grepped, never read whole. The catalog `_catalog.md` has one line per note:
`[label][label] name: cue`.

## Reading

1. Pick the labels in the header that touch the task. Grep the catalog for each:
   `grep -F '[label]' <root>/_catalog.md`
2. Read the notes whose cue fits. A note is small; read it whole.
3. Follow a `[[link]] — reason` only when the reason fits the task.
4. For an error string, a file name or any exact text: `grep -l '<text>' <root>/*.md`.
5. To see everything about a thing, linked or not: `grep -l '\[\[thing\]\]' <root>/*.md`.

Never `cat` the catalog. Never load the folder.

## Offering

Offer to store something only at these moments: a fix landed that was not obvious, the
user stated a fact about a project, a tool or a person, or a decision was taken. One line,
naming the note and its labels: `Brain-worthy? conan-docker-cache-contamination [conan, docker]`.
At most once per topic per session. Never write without a yes.

## Writing

1. Grep the catalog for the topic's labels and name words. If a note already covers it,
   update that note; never add a twin.
2. Pick labels from the header. Add a new one only when none fits, and say so.
3. Write the cue as the words an agent would have in hand at the moment of need: tool
   names, error text, file names. Not a summary.
4. Write the body. Link related notes as `[[name]] — reason`, one line each, the reason
   short. A link may name a note that has no file yet.
5. Show the draft. On the nod, write the file and run `brain catalog`.

A note file:

```markdown
---
labels: [conan, docker, clion]
cue: Conan-built tool fails with GLIBC_x.xx / GLIBCXX_3.4.xx not found, other targets build
---

The host and the CLion Docker toolchain share one Conan cache. ...

[[clion-docker-cmake-presets]] — same toolchain setup
[[docker]] — cache mounted here
```

The brain is a git repository. After writing, commit in it with a one-line message naming
the note. Pushing is the user's.

## Naming

- File name is the note's name: lower case, digits and hyphens, the topic not the kind.
  `jenkins-library-branch-pin`, not `lesson-jenkins`.
- Labels: lower case, one or two words, reused across notes. Prefer an existing label over
  a near-synonym.

## First use

When the header says there is no brain, or the folder named does not exist, run
`brain init` (add `--dir <path>` if the user wants it elsewhere; `SECOND_BRAIN_DIR` keeps
that choice). Tell the user the repository has no remote yet and that adding one is theirs.

## Checking

If a note does not show up in the catalog, run `brain check`: it names each file the
catalog cannot read and why.
