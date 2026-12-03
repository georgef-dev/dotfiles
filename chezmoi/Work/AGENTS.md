# ~/Work

This directory is a session root. Agent and harness sessions start here.

**No code lives here.** Every checkout is under `~/src`. If a task names a
project, the project is in `~/src`, not in this directory.

## What belongs here

- Scratch files, notes, and throwaway scripts for the current session.
- Output you want to keep for a short time, such as a report or an export.

Nothing here is tracked in Git. Treat the contents as temporary. This file is
the one exception: chezmoi manages it, from
`chezmoi/Work/AGENTS.md` in the dotfiles repository.

## What belongs in ~/src

All repository checkouts, in the layout `~/src/github.com/<owner>/<repo>`.
For example, the dotfiles repository is at
`~/src/github.com/georgef-dev/dotfiles`, which `~/dotfiles` also points to.

This layout is not a preference. `minidev` reads it as its `github_root`, so
`dev cd <name>` and `dev clone <repo>` both depend on it.

## Rules for an agent working here

1. Do not create a repository in this directory. Clone into `~/src` instead,
   or use `dev clone`.
2. Do not write build output, caches, or generated files into `~/src`.
   Use this directory, or the repository's own ignored paths.
3. Starting a session here does not limit the task to this directory. Read and
   change files in the relevant checkout under `~/src` as the task needs.
4. A repository under `~/src` can hold its own `AGENTS.md`. That file describes
   the project and takes priority over this one for work inside it.
