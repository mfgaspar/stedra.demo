# Stedra: quickstart and demo script

This is the CLI guide for the [Stedra demo kit](./README.md). Run its demo steps
from this folder unless noted. It has two parts:

- the **quickstart** is about ten minutes of reading and typing, to get Stedra working on a repo of your own;
- the **demo script** is a rehearsed walkthrough, about 25 minutes, that shows the whole factory on a small sample project.

Stedra works in two required steps, with an optional conversation beforehand:

1. **`sted brainstorming` (optional).** Talk the idea through and approve the reviewed design summary at the handoff.
2. **`sted consolidation`, the Intention Foundation.** This settles the application's *why*, its *rules* and its *how* once, in `.consolidation/`. People only answer the questions that are still open.
3. **`sted build`, delivery.** This specifies, plans and implements one feature at a time, autonomously, inside that foundation.

In a repo that started consolidation, a build requires `CONSOLIDATION: PASS`. In a repo without it, the build still runs, with a warning.

## What's in this folder

| File | What it's for |
|---|---|
| `DEMO.md` | this guide |
| `brief.md` | the sample project's intentionally brief, slightly ambiguous description of a personal to-do list |
| `env.sh` | source it in every demo terminal tab. It points `STEDRA_HOME` at `./home`, so the demo has its own runs, worktrees and costs. If `sted` isn't on your PATH, it uses the parent checkout's virtualenv |
| `config.yml` | source configuration for the demo's model and engine; `setup.sh` copies it to `home/config.yml` |
| `setup.sh` | creates the sample repo `./todo-lite` with the brief and Stedra installed, committed on `main`, and registers it; also makes the `billing-engine-v2` and `payments-api` sample projects with their work items (scripted engine, nothing left running) |
| `serve.sh` | runs the API for the Desktop and Web demos: `todo-lite` (real Copilot runs), the two sample projects (scripted runs), four local webhook backlog fixtures, and placeholder scores. It starts nothing on its own |
| `reset.sh` | removes `./todo-lite` and `./home`, including the runtime config and the sample projects |

Everything the demo creates stays inside this folder.

---

## Part 1: Quickstart

### 1. Install

You need:

- Python 3.11+
- git
- Claude Code, signed in (`claude auth login`) or with `ANTHROPIC_API_KEY` set

The install script also installs [uv](https://docs.astral.sh/uv/) if it's missing.

Install Stedra using the instructions for your checkout, then run:

```bash
sted check                             # git, the engine, the current repo
```

You can skip the global install for the demo: run `uv sync` from the Stedra checkout to
create `.venv`, which `env.sh` uses if `Stedra` isn't already on your PATH.
This quickstart uses Claude Code on your own repo; the Todo Lite walkthrough below uses Copilot.

### 2. Prepare your repository

```bash
cd /path/to/your/repo
```

```bash
sted init --engine claude
```

```bash
git add .claude .stedra .gitignore && git commit -m "Add Stedra"
```

`init` sets up four things:

- the skills, in `.claude/skills/`;
- the templates, in `.stedra/templates/`;
- a starter constitution;
- the repo's registration with Stedra.

Commit those files so your team gets them too.

### 3. The foundation: `sted consolidation`

Point it at whatever you already have: a PRD, notes, RFCs, issue URLs, or a `docs/` folder.

```bash
sted consolidation docs/
```

The default mode is `mixed`:

1. Stedra drafts every document unattended, on a `consolidation` branch.
2. On your terminal, it asks only what's still open, most important first. Press Enter to take the recommendation. The questions come in this order:
   1. setup: which documents are mandatory, and who approves them;
   2. gaps;
   3. one review of the whole foundation;
   4. approvals.
3. It generates the constitution and validates. On PASS, it fast-forwards your local default branch to the result.

If you'd rather answer later, detach the run. It then pauses at its questions:

```bash
sted consolidation docs/ -d     # prints the run id and returns
```

```bash
sted consolidation questions    # what's pending, with recommendations
```

```bash
sted consolidation answer Q-001 confirm
```

```bash
sted consolidation status       # documents, verdict, constitution, whether a build can start
```

The run resumes on its own once nothing it asked is still pending. Two other modes are available:

- `--mode auto` drafts and never asks. Its verdict is always FAIL, and its questions wait for a later run.
- `--mode interactive` is the full stage-by-stage conversation in Claude Code.

### 4. Delivery: `sted build`

```bash
sted build "Add a single-page to-do list with local browser storage" \
  -i allowed_tools="Bash(python3 -m unittest:*),Bash(chmod +x:*)"
```

The build gets its own feature branch and worktree, under `$STEDRA_HOME/worktrees/<repo>/` (by default `~/.stedra`). It runs specify, clarify, plan, tasks, analyze, implement and converge there. Nothing is pushed: review the branch and merge it yourself.

`allowed_tools` lists the commands that implement may run on its own. Usually that's your tests.
If a pipeline has finished but verification reports **blocked** or **buggy**, read its
unchecked tasks and reason before retrying; execution completion alone is not verification.

### 5. Follow it

```bash
sted status               # recent runs
```

```bash
sted status <run>         # each step: status, time, cost, tokens, files
```

```bash
sted trace <run> --step implement
```

```bash
sted cost --by feature
```

The same is available over HTTP. Run `sted serve`, then open http://127.0.0.1:8765/docs.
The Stedra checkout README and documentation cover the rest.

---

## Part 2: Demo script

**Audience:** anyone who wants to see an AI software factory go from a one-page brief to a validated foundation and a built feature.

**Length:** about 25 minutes live.

**Model and cost:** every step uses the model from `config.yml`, copied into `home/config.yml` by setup. The cost and length of a build depend on the feature. Time one during your rehearsal; the reported cost may be a notional API-price estimate on a subscription.

### Before the demo (do this the day before)

1. Make sure the Copilot CLI is installed and signed in (`copilot login`). If you don't
   have Stedra installed globally, run `uv sync` in the Stedra checkout.

2. Rehearse with a fresh copy. From this folder, copy only the demo inputs,
   not the generated repo or run history:

   ```bash
   export STEDRA_CHECKOUT="$(cd ../compose.build.automate && pwd -P)" # or the path to your checkout
   export PATH="$STEDRA_CHECKOUT/.venv/bin:$PATH"
   rehearsal_dir=$(mktemp -d "${TMPDIR:-/tmp}/stedra-rehearsal.XXXXXX")
   cp {README.md,DEMO.md,env.sh,config.yml,brief.md,design.md,setup.sh,serve.sh,reset.sh} "$rehearsal_dir/"
   printf 'Rehearsal folder: %s\n' "$rehearsal_dir"
   cd "$rehearsal_dir"
   ```

   Run the walkthrough there. Keep the printed path for later. Source the copy's `env.sh`
   to access its runs again; you still need `Stedra` on your PATH outside the checkout.

3. For the live demo, open two terminal tabs in this folder. In both, run:

   ```bash
   source ./env.sh
   ```

   - **A** is for the CLI.
   - **B** is for inspecting the worktree and, optionally, running the API server in Act 6.

4. Make the terminal font large and the window wide. The tables need about 100 columns.

### Act 0: The sample project (2 min)

In tab **A**:

```bash
./setup.sh
cd todo-lite
sted check
```

If you've already run setup, skip `./setup.sh`. It creates `todo-lite/`, a Git repo
with `docs/brief.md`, `docs/design.md` and the files installed by `sted init`,
all committed on `main`. Setup ends by printing `sted consolidation status`.

```bash
cat docs/brief.md
```

> **Say:** "This is all we start with: a one-page brief. Most of it is product intent, and
> the storage and interaction rules are explicit. There's no code yet. Intention Foundation
> turns this short brief into application rules and a testable constitution."

### Act 1: Without a foundation, Stedra warns (1 min)

Point at the end of the setup output: *Intention Foundation hasn't started here* and *sted build: ready*.

> **Say:** "Stedra doesn't force a process on you. If you never start consolidation,
> `sted build` still runs. It warns that it's building on a guessed constitution.
> Once you start consolidation, the gate closes until the foundation passes."

Don't run the build here, to save time.

### Act 2: Start Intention Foundation, and watch the gate close (5 min)

Start a mixed run in the background:

```bash
sted consolidation docs/ -d
```

While it drafts (that takes a few minutes), show that builds are now refused:

```bash
sted consolidation status
```

```bash
sted build "Create the single HTML page to-do list"
```

The build is refused with exit code 1, before any run exists. Its pre-run check
explains that Intention Foundation has not passed and how to continue.


> **Say:** "The foundation is being drafted on its own branch, `consolidation`, in its own
> worktree. Your checkout isn't touched. Until it passes, nothing gets built on a
> half-finished foundation. Every refusal says how to fix it."

You'll get a desktop notification when the run pauses for your answers, so you can keep
talking while it drafts.

Optionally, show what the draft is doing:

```bash
sted status
```

```bash
sted trace <run-id> --step draft
```

### Act 3: Answer only what's open (5 min)

When the run pauses, `sted status` shows it as `paused`. List its questions:

```bash
sted consolidation questions
```

The brief now settles the product, workaround, browser support, storage and success
criteria. Mixed consolidation may ask:

- a **setup** question, confirming the proposed mandatory documents and approvers;
- a final **review** of the whole foundation.

Review the listed IDs before answering: models may number questions differently between
runs. Confirm the proposed setup:

```bash
sted consolidation answer Q-001 confirm
```

After any remaining gap or setup round, confirm the foundation review using the pending
question ID shown by `sted consolidation questions`:

```bash
sted consolidation answer <review-question-id> confirm
```

Recording the last pending answer resumes the run; it applies the answers and either
asks the next round or carries on.

> **Say:** "The agent read the brief and drafted everything itself. It only asks what it
> can't settle from the material, and it gives a recommendation for each question.
> The answers are data, in `.consolidation/questions.yml`, so the same questions can be
> answered from the CLI, the API, or a Claude Code session."

**Shortcut:** if you'd rather answer interactively, run `sted consolidation docs/` without `-d` in act 2. The terminal then shows the run live: a `✎` line for each document the model writes, its commentary as `»` lines, and the step's time, turns and tokens read (its cost shows when it ends). It asks each question there, with its details as bullets: answer with a number, your own words, or Enter for the recommendation.

### Act 4: PASS, the constitution, and the merge (3 min)

When the review is confirmed, the run regenerates the constitution, validates and merges.

```bash
sted consolidation status
```

The output shows each document as `complete` or `n/a`, *Verdict: PASS, current*, *Constitution: current* and *sted build: ready*.

```bash
git log --oneline -3
```

The consolidation commit is now on `main`.

```bash
ls .consolidation && head -5 .stedra/memory/constitution.md
```

> **Say:** "The foundation is merged into `main`, fast-forward only, and never pushed. The
> constitution is generated from it. Its first line carries the fingerprint of the
> consolidation content it came from, and each principle cites its source, like `[NFR-001]`.
> If someone edits a foundation document, the fingerprint changes and builds stop until
> the foundation is validated again."

**Optional: show the gate reopening.** The pre-run check reads the default branch, so commit a small edit to a requirement first:

```bash
echo "- extra rule" >> .consolidation/goal/requirements.md && git commit -qam "edit a rule"
```

```bash
sted consolidation status
```

The last line now reads *sted build: refused*, because the foundation changed since it was validated. `status` checks this without starting a build. Undo the edit with a new commit (don't discard other changes):

```bash
git revert --no-edit HEAD
```

### Act 5: Build a feature on the foundation (5 min live + build time)

```bash
sted build "Create index.html: a single-page to-do list with add, numbered list and remove, persisted in browser localStorage" \
  -i allowed_tools="Bash(python3 -m unittest:*),Bash(chmod +x:*)" -i review_clarify_verdict=approve
```

`review_clarify_verdict=approve` pre-answers the build's one review gate, so the run is fully unattended. Leave it out to show the gate as a question in the terminal.

The run prints a line per step: specify, clarify, plan, tasks, analyze, implement, converge. While it works, open the spec in the feature worktree, from tab **B**:

```bash
cd todo-lite && sted feature list
```

```bash
cat "$STEDRA_HOME"/worktrees/todo-lite/001-*/specs/001-*/spec.md
```

Things to point at in the spec and the plan:

- the spec's **`Serves:`** line cites the foundation goals and rules (`G-001`, `NFR-001`);
- the spec has its own `FR-###`. The foundation holds the *rules*, Stedra is the *what*;
- the plan has a **Consolidation check** table, one row per rule, saying how the plan complies;
- the tasks cover the page's add, list, remove and persistence flows, including browser
  storage that is unavailable or invalid.

> **Say:** "Clarity is decided once, at the application level. Every feature is then
> specified and built inside it, autonomously, on its own branch."

**If time is short:** start the build with `-d`, then switch to the rehearsal copy for acts 5 and 7:

```bash
cd /path/to/stedra-rehearsal.XXXXXX    # use the path printed before the rehearsal
source ./env.sh
cd todo-lite
```

### Act 6 (optional): The same factory over HTTP (3 min)

Skip this act if you only want to demo the CLI. Clarity and build don't need an API server.

In tab **B**, from the demo folder (return there with `cd ..` if you're in `todo-lite/`):

```bash
./serve.sh
```

Back in tab **A**:

```bash
API_URL='http://127.0.0.1:PORT'  # replace PORT with the number printed by ./serve.sh
curl -s "$API_URL/repos/todo-lite/consolidation" | python3 -m json.tool | head -30
```

```bash
curl -s "$API_URL/repos/todo-lite/consolidation/questions"
```

```bash
curl -s -X POST "$API_URL/repos/todo-lite/builds" \
  -H 'content-type: application/json' \
  -d '{"spec": "Add an empty-state message when the HTML to-do list has no entries"}'
```

The build returns `202` with a `run_id` and an empty `warnings` list. In a repo whose foundation doesn't pass, the same call returns `409` with `problems: [{message, fix}]`.

Open `$API_URL/docs` to show the interactive API docs. Live progress is available at `/runs/<id>/events?stream=true`.

> **Say:** "The CLI and the API share one store. A run started from either can be followed,
> answered and resumed from the other. That makes it easy to wire into a portal, a
> chat bot or CI."

Abort the API build if you don't need it: `sted abort <run-id>`.

### Act 7: Traceability and cost (2 min)

```bash
sted status <build-run-id>
```

```bash
sted changes <build-run-id>
```

```bash
sted cost --by step --run <build-run-id>
```

```bash
sted cost --repo todo-lite --by run
```

> **Say:** "Every message, tool call, file change, token and cent is recorded per step,
> consolidation included. You can see exactly what the factory did and what it cost."

For a work item created through the app, open its detail page: the header's **Total cost**
and **Total diff** cover its run history, while **Run history** lets you select each retry's
own pipeline, step log, changes, trace and verification outcome. **Completed** describes
the execution; a **Blocked** or **Buggy** verification names unfinished tasks and what to
do next. The branch assessment checks current Git commits (not the selected historical
run): fast-forward eligibility, conflicts and excluded uncommitted changes. A clean
trial merge does not override the fast-forward-only merge policy. Blast radius and
production disruption remain **Unknown** without real service and deployment evidence.
With sample data on, the test matrix alone is marked **Placeholder**.

The `payments-api` sample also includes an idempotent-webhook feature paused at the skill-install
approval gate and two blocked features that need payment-processor sandbox credentials. The
suggested skill is not installed unless someone approves it.

In `billing-engine-v2`, **Review-ready invoice export** demonstrates the optional checklist,
clear review, PR-description preparation and the typed pull-request step. The local sample has
no GitHub origin, so PR publication is safely skipped. **Demonstrate the blocked code-review
gate** passes the clarify gate and pauses at review approval. Both reports are scripted demo
output, not independent code assessments. Open the completed invoice-export item to show its
four illustrative review scores. Scripted test steps run the sample's unittest command; in the
run's **Test execution matrix**, open **Unit tests** and point out the **Framework-generated ·
unittest** label, recorded summary and case results. This is saved test evidence from the actual
sample test run; the matrix counts remain placeholder data and are separate from this report.

The Audit trail also includes two clearly marked illustrative examples of Stedra switching from
the requested coding agent to another one. `./setup.sh` seeds them again after `./reset.sh`;
they are examples, not fallback events from real runs.

### Import and refine (2 min)

Open **New → Import from upstream** in either project. In `billing-engine-v2`, choose
**Azure DevOps Sample** for invoice filtering or **Planning API** for invoice CSV export.
In `payments-api`, choose **Jira Sample** for charge retries or **GitHub Sample** for
partial refunds. Each source provides four feature requests with acceptance criteria and four
bugs with clear repro steps. These local webhook fixtures need no provider credentials.

Select both example issues and choose **Review selected**. Every sample issue now includes a
material open question, so both should be marked **Needs discussion** and remain unimported.
Choose **Continue chat review**, answer the coding agent's question, review its proposed title
and specification, then confirm to import each issue. Skipping leaves it unimported. The
imported source key and original issue context are retained.

Readiness review and clarification use the configured Copilot engine rather than the scripted
workflow engine. Sign in to Copilot before the demo; these model calls may incur cost. If the
Copilot engine is unavailable, you can still inspect the sample backlog, but cannot complete
the readiness and clarification steps.

### Wrap-up (1 min)

- **Two required steps.** `sted consolidation` is the foundation: rules, why and how, settled with people in the loop only where needed. `sted build` is delivery: autonomous, one feature per branch. `sted brainstorming` is an optional design conversation first.
- **A real gate.** Once consolidation starts, nothing is built on a foundation that hasn't passed, or one that changed since it was validated.
- **Three modes.** `mixed` (the default), `auto` and `interactive`.
- **Two surfaces.** Both the CLI and the HTTP API, with full tracing and cost tracking.

### Troubleshooting during the demo

| Symptom | Fix |
|---|---|
| `Stedra: command not found` | You're in a tab that didn't `source ./env.sh` from this folder |
| The runs or the repo are missing | `STEDRA_HOME` isn't this folder's `home/`. Run `source ./env.sh` again |
| `setup.sh` says `todo-lite/ already exists` | It keeps that repo. Run `./reset.sh` first to start fresh |
| `sted consolidation` refuses: *another foundation run is active* | `sted consolidation status` shows it. Finish the Brainstorming handoff or answer the pending consolidation questions; abort a run only if you intend to stop it |
| The run ends with FAIL and only approvals are pending | An approver is configured. Answer as that person (`sted consolidation answer Q-00n approve --by "Name"`), then run `sted consolidation` again |
| *PASS — merge pending* | Your checkout has uncommitted changes under `.consolidation/` or `.stedra/memory/`. Commit or stash them, then run `sted consolidation merge` |
| The build is refused after PASS | Read the fix it prints. Usually it's `sted consolidation validate`, after a foundation document was edited |
| A run completed but a work item is Blocked or Buggy | Execution finished but verification found unchecked tasks. Read the item's reason and next action, then retry after fixing the reported blocker; Run history preserves the older attempt |
| A “merge danger” number or service count is missing | Those values were fabricated. The current-branch panel checks Git fast-forward eligibility; service reach and production impact remain Unknown without integrations |
| A step is slow | `sted trace <run> --step <id>` shows what it's doing. `sted status <run>` shows the running cost |

### Reset

```bash
./reset.sh
```

This removes `todo-lite/` and `home/` (with the sample projects), including worktrees, the demo's run history and runtime config. The root `config.yml` remains; run `./setup.sh` to copy it back into `home/` and start fresh.
