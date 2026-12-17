# Compose demo kit

This kit runs compose on a small sample project, `./todo-lite`, in three ways:

1. [CLI demo](./CLI.md): run Brainstorming, Fidelity Consolidation, and Build from a terminal. No API server needed.
2. [Desktop app demo](./DESKTOP.md): run Compose Build in an Electron window.
3. [Web app demo](./WEB.md): run Compose Build in a browser.

## Start the demo

From this repository, run setup once, then start the API whenever you want to use the Web or
Desktop app:

```bash
./setup.sh
./serve.sh
```

Keep the server running and use the API URL it prints. The Web and Desktop apps are still in
the sibling Compose checkout's `app/` directory; see the [Web](./WEB.md) and
[Desktop](./DESKTOP.md) guides for launch instructions. For the CLI, start at the
[CLI guide](./CLI.md); it does not need the API.

## One-time setup

Run the commands below from this folder. You need Git and Compose. Run `uv sync` in
the Compose checkout to use its virtual environment; `env.sh` prefers that checkout over
an older global Compose install when it is available.
The demo uses GitHub Copilot for Brainstorming, Fidelity Consolidation and Build, so install the Copilot CLI
and sign in with `copilot login` before running those workflows.

```bash
./setup.sh
```

Setup creates `todo-lite/`, runs `compose init --engine copilot` for you, registers it with
the demo's server, and copies `config.yml` into `home/`. It also makes two sample projects for
the Desktop and Web demos (below), which takes about 40 seconds. Both generated directories are
ignored by Git. Running setup again makes the sample projects again and keeps `todo-lite/`.
Fresh setup intentionally leaves Todo Lite at its brief-only starting point: Fidelity
Consolidation and Build have not run yet. The sample projects' completed items do not
represent Todo Lite's run history. Reset deletes the previous Todo Lite files and records;
setup cannot recreate them without a separate backup.
To apply a config edit without losing work, copy it with
`cp config.yml home/config.yml` and restart the API if it's running.

The demo turns on **sample data** (`server.sample_data: true` in `config.yml`, and
`./serve.sh` passes `--sample-data`): the app's Import lists made-up Jira, Azure DevOps and
GitHub issues, and completed items get a **placeholder test matrix**. No real test results
or service counts are inferred from those samples. Items with a branch show a separate,
current Git integration assessment; blast radius and production disruption remain
**Unknown** without deployment mapping and telemetry. Nothing is read from those
external services. The server also configures a local **Planning API** webhook with two deterministic
issues (`PLN-1` and `PLN-2`); its fixture uses an available port while `./serve.sh` is running.
The API and fixture URLs are printed when the server starts. Ctrl-C stops both; any other
server that was already running is left alone. Neither URL is written to `home/config.yml`.
Set sample data to `false` (and drop the flag from `serve.sh`) to see the app as a real server
without the built-in Jira, Azure DevOps and GitHub samples.

So the dashboards have plenty to show, `./serve.sh` also serves two sample projects next to
`todo-lite`: `billing-engine-v2` (a credit and billing service) and `payments-api`, with 22
work items (pending, needs attention, stopped, completed and buggy). Setup made them, under
`home/demo-repos/`, by running their pipelines once with a scripted engine and leaving nothing
running. **Nothing starts on its own:** every item is manual, and a run starts only when you
start it from the app. A sample project's run is scripted (free); `todo-lite`'s use Copilot for
real. Setup and `./serve.sh` run this checkout's `server/demo_server.py`; the product Compose
checkout defaults to `../compose.build.automate`. Put the two checkouts beside each other or set
`COMPOSE_CHECKOUT=/path/to/compose.build.automate`. The scripts also need `uv`.

**Updating an existing demo:** keep `todo-lite/` and `home/` if you want its feature branches,
retries and run history. The current server code migrates earlier foundation names when
restarted; older CLI names still work as deprecated aliases. Restart `./serve.sh` to pick up
backend changes, and restart/reload the app for frontend changes. Do not run `./reset.sh`
or `./setup.sh` just to upgrade: setup recreates the two scripted sample projects and
their histories. New projects initialized with current Compose use the new names.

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
| Fidelity Consolidation reports `Not Found`, but the project dashboard loads | The server may be using an older Compose checkout. Run `uv sync` in the Compose checkout and restart `./serve.sh` from this folder. |
| `todo-lite/ is missing` | Run `./setup.sh` first. |
| Import says **No backlog integration is connected** | The server is running without sample data: copy the config with `cp config.yml home/config.yml` and restart `./serve.sh`. If it still shows, or `compose serve` rejects `--sample-data` / `sample_data`, your `compose` is older: run `uv tool install --reinstall /path/to/compose.build.automate` (or `uv sync` in the checkout) and restart. |
| `setup.sh` says `todo-lite/ already exists` | Skip setup to keep working, or [reset the demo](#reset-the-demo) to start fresh. |
| Setup says Fidelity Consolidation has not run | Expected for a new brief-only Todo Lite. Follow the [demo script](./DEMO.md) to start it. |
| Only `todo-lite` shows in the Projects list | Setup skipped or failed the sample projects (it says why): run `./setup.sh` again. A server started with plain `compose serve` runs the sample projects' items with real engines: use `./serve.sh`. |
| `setup.sh` or `serve.sh` can't find the Compose checkout | Put this folder next to the checkout, or set `COMPOSE_CHECKOUT=/path/to/compose.build.automate`. |
