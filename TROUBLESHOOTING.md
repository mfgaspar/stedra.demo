# Troubleshooting

## Updating or resetting an existing demo

The latest Stedra release changed the package, CLI, home paths, and SQLite baseline. An old
`home/compose.db` cannot be migrated. Back up anything you need, stop the demo, then run
`./reset.sh && ./setup.sh` to recreate its disposable state. The scripts detect the old database
and stop without deleting it.

Reset removes `todo-lite/`, sample repositories, and `home/`, including local changes, generated
features, worktrees, and run history. Save anything you want to keep and stop active runs first.
Do not use the demo reset on a non-demo Stedra home.

## Common issues

| Symptom | Fix |
|---|---|
| Another demo API is already running | Reuse its printed URL in both apps, or stop the old instance before starting another against the same home. Ctrl-C stops the instance in that terminal. |
| Intention Foundation reports `Not Found`, but the project dashboard loads | The server may be using an older Stedra checkout. Run `uv sync` in the Stedra checkout and restart `./serve.sh`. |
| `todo-lite/` is missing | Run `./setup.sh` first. |
| The Import tab has no sample connections | Run `./setup.sh` to register the four local sample integrations, then restart `./serve.sh` with the same home. Confirm the server prints the local fixture URL. |
| `setup.sh` says `todo-lite/ already exists` | Skip setup to keep working, or run `./reset.sh` to start fresh. |
| Only `todo-lite` appears in the Projects list | Setup may have skipped the sample projects; read its output and run `./setup.sh` again. Use `./serve.sh` rather than plain `sted serve` to load the scripted samples. |
| `setup.sh` or `serve.sh` cannot find the Stedra checkout | Put the demo beside the checkout or set `STEDRA_CHECKOUT=/path/to/stedra-checkout`. |
| Setup reports a legacy `compose.db` | Back up anything needed, then run `./reset.sh && ./setup.sh`; the old database is unsupported and is not deleted automatically. |
