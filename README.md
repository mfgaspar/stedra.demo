# Stedra demo kit

This kit runs Stedra on a small sample project, `./todo-lite`, in three ways:

1. [CLI demo](./CLI.md): run Brainstorming, Intention Foundation, and Build from a terminal. No API server needed.
2. [Desktop app demo](./DESKTOP.md): run Stedra Build in an Electron window.
3. [Web app demo](./WEB.md): run Stedra Build in a browser.

## Start the demo

From this repository, run setup once, then start the API whenever you want to use the Web or
Desktop app:

```bash
./setup.sh
./serve.sh
```

Keep the server running and use the API URL it prints. The Web and Desktop apps are in
the sibling Stedra checkout's `app/` directory; see the [Web](./WEB.md) and
[Desktop](./DESKTOP.md) guides for launch instructions. For the CLI, start at the
[CLI guide](./CLI.md); it does not need the API.

## One-time setup

Run the commands below from this folder. You need Git, uv, and the Stedra checkout. Run `uv sync` there;
`env.sh` prefers its virtual environment over an older global Stedra install when available.
The demo uses GitHub Copilot for Brainstorming, Intention Foundation, and Build, so install the Copilot CLI
and sign in with `copilot login` before running those workflows.

```bash
./setup.sh
```

Setup creates `todo-lite/`, runs `sted init --engine copilot` for you, registers it with
the demo's server, and copies `config.yml` into `home/`. It also makes two sample projects for
the Desktop and Web demos (below), which takes about 40 seconds. Both generated directories are
ignored by Git. Running setup again makes the sample projects again and keeps `todo-lite/`.
Fresh setup intentionally leaves Todo Lite at its brief-only starting point: Intention
Foundation and Build have not run yet. The sample projects' completed items do not
represent Todo Lite's run history. Reset deletes the previous Todo Lite files and records;
setup cannot recreate them without a separate backup.
To apply a config edit without losing work, copy it with
`cp config.yml home/config.yml` and restart the API if it's running.

The demo has four deterministic, project-owned sample backlogs:

| Demo project | Sample backlogs | Example topics |
|---|---|---|
| `billing-engine-v2` | **Azure DevOps Sample**, **Planning API** | Invoice filtering, CSV export, and payment-event replay |
| `payments-api` | **Jira Sample**, **GitHub Sample** | Charge retries, supported payment methods, and refund amounts |

The three Jira/Azure DevOps/GitHub sample connections are displayed with provider-style
configuration and a **(demo webhook)** label. Their records remain webhooks, and their Test,
backlog, review, and import requests go to the local fixture server; the displayed provider
values are reserved examples, not real sites, projects, repositories, or credentials. Editing
those provider values is rejected; you can still rename a sample. **Planning API** remains
visibly identified as a webhook. No provider credentials are needed. The fixture binds to an
available loopback port, and setup registers or refreshes the two integrations per project.
Restarting an existing demo retires matching copies of the payments fixtures from billing
without removing imported work items. Issues remain unimported so you can try **Review selected**
and the clarification flow. Readiness review and clarification use the server's Copilot
drafting engine, so they require its normal local authentication and may incur model cost. The
API and fixture URLs are printed when the server starts. Ctrl-C stops both; neither URL nor
integration records are written to `home/config.yml`.

These fixtures do not exercise the native Jira, Azure DevOps, or GitHub adapters. To demo a live
provider connection instead, add it in Project settings.
Stedra prefers authenticated `acli`, `az`, or `gh` sessions available on the server host;
otherwise configure a `secret_env` reference in the server environment. A CLI login on your
desktop is not available to a remote server. Jira's account email is needed only when using
an API token.

`server.sample_data: true` (also passed by `./serve.sh`) enables only the **placeholder test
matrix** on completed work items; it does not control the four backlog fixtures. No real test
results or service counts are inferred from that matrix. Items with a branch show a separate,
current Git integration assessment; blast radius and production disruption remain **Unknown**
without deployment mapping and telemetry. Nothing is read from those external services.

So the dashboards have plenty to show, `./serve.sh` also serves two sample projects next to
`todo-lite`: `billing-engine-v2` (a credit and billing service) and `payments-api`, with 26
scripted work items (pending, needs attention, stopped, completed, buggy and blocked). The four
sample backlogs are available separately in the Import tab and are not part of this count.
Setup makes the projects under
`home/demo-repos/`, by running their pipelines once with a scripted engine and leaving nothing
running. **Nothing starts on its own:** every item is manual, and a run starts only when you
start it from the app. A sample project's run is scripted (free); `todo-lite`'s use Copilot for
real. Setup and `./serve.sh` run this checkout's `server/demo_server.py`; the Stedra source
checkout defaults to `../compose.build.automate`. Put the two checkouts beside each other or set
`STEDRA_CHECKOUT=/path/to/compose.build.automate`.

The billing samples include a checklist-enabled feature that runs through clear code review,
PR-description preparation and the typed pull-request step. Its local repository has no GitHub
origin, so publication is safely skipped. A second feature pauses at the review-approval gate
to demonstrate a blocked review. Both review reports are labeled as scripted demo output.

Each sample backlog has a feature with acceptance criteria and a deliberately brief bug
report. In **New → Import from upstream**, review the feature and bug together: the feature
should be Ready and import immediately, while the bug should need discussion. Use **Continue
clarification** to discuss that imported issue with the coding agent, answer questions, and
confirm the revised proposal before it is imported. This differs from **New → Create**, which
starts a conversation about a new feature or bug idea.

**Updating an existing demo:** the latest Stedra release changed the package, CLI, home paths,
and SQLite baseline; the old `home/compose.db` cannot be migrated. Back up anything you need,
stop the demo, then run `./reset.sh && ./setup.sh` to recreate its disposable demo state.
The scripts detect the old database and stop without deleting it. Reset also removes `todo-lite/`
and the sample repositories, so save any changes you want to keep. Do not use this reset on a
non-demo Stedra home. Restart `./serve.sh` to pick up backend changes, and restart/reload the app
for frontend changes.

## Reset the demo

Skip this if you want to continue an existing demo. **Reset deletes `todo-lite/`
and `home/`**, including any local changes, generated features, worktrees, and run
history. Save anything you want to keep, finish or stop active runs, and stop the demo API
if it's running.

To start fresh, run from this folder:

```bash
./reset.sh && ./setup.sh
```

Then follow your demo guide again. For Desktop or Web, restart the demo API.

## Shared troubleshooting

| Symptom | Fix |
|---|---|
| Another demo API is already running | Reuse its printed URL in both apps, or run `./serve.sh` for a new instance on available ports. Stop the old instance before working on the same demo home to avoid concurrent runs. Ctrl-C stops only the instance in that terminal. |
| Intention Foundation reports `Not Found`, but the project dashboard loads | The server may be using an older Stedra checkout. Run `uv sync` in the Stedra checkout and restart `./serve.sh` from this folder. |
| `todo-lite/ is missing` | Run `./setup.sh` first. |
| The Import tab has no sample connections | Run `./setup.sh` to register the four local sample integrations, then restart `./serve.sh` with the same `home/`. If they still do not appear, verify that the demo and Stedra checkouts are current and that the server prints the local fixture URL. |
| `setup.sh` says `todo-lite/ already exists` | Skip setup to keep working, or [reset the demo](#reset-the-demo) to start fresh. |
| Setup says Intention Foundation has not run | Expected for a new brief-only Todo Lite. Follow the [demo script](./DEMO.md) to start it. |
| Only `todo-lite` shows in the Projects list | Setup skipped or failed the sample projects (it says why): run `./setup.sh` again. A server started with plain `sted serve` runs the sample projects' items with real engines: use `./serve.sh`. |
| `setup.sh` or `serve.sh` can't find the Stedra checkout | Put this folder next to the checkout, or set `STEDRA_CHECKOUT=/path/to/compose.build.automate`. |
| Setup reports a legacy `compose.db` | Back up anything you need, then run `./reset.sh && ./setup.sh`; the old database cannot be migrated. |
