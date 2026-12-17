# CLI demo

Complete the [one-time setup](./README.md#one-time-setup) to create the Todo Lite sample
repo. If the demo already exists, continue with it or [reset it](./README.md#reset-the-demo)
to start fresh. No API server is needed. From this folder:

```bash
source ./env.sh
cd todo-lite
compose check
```

## 1. Brainstorming (optional)

```bash
compose brainstorming docs/brief.md docs/design.md
```

Talk the idea through. When the reviewed design summary is ready, choose **Start Fidelity
Consolidation** at the handoff; in a detached session, use
`compose brainstorming handoff start`. This records your approval but does not start
Fidelity Consolidation automatically. If you paused earlier, continue with
`compose brainstorming` or `compose brainstorming say "…"`; finish or abort that run
before starting Fidelity Consolidation.

## 2. Run Fidelity Consolidation

```bash
compose consolidation docs/
```

Fidelity Consolidation reads the approved Brainstorming summary automatically, if there
is one, along with the docs. Answer the prompts and confirm the foundation in the terminal.
Move on to Build once the result passes and merges into `main`.

If you ran it with `-d` (`--detach`) or aren't sure it merged, use
`compose consolidation status` to check. If it reports a current PASS with a pending
merge, clear any blockers it reports and run `compose consolidation merge`.

## 3. Build the to-do page

```bash
compose build "Create index.html: a single-page to-do list with add, numbered list and remove, persisted in browser localStorage"
```

Respond to any review prompts. If a finished run is reported **blocked** (only
explicitly blocked prerequisites) or **buggy** (other unchecked tasks or failed
verification), read its reason and next action before using Retry; a completed
pipeline is not itself proof that every task was verified. When the build completes,
open `index.html` in
`todo-lite/` if the build reports that it merged into `main`. If it wasn't merged,
open `index.html` in the worktree shown on the `Files:` line.

See the [longer CLI walkthrough](./DEMO.md) for a presenter script and troubleshooting.
