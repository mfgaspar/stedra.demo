# Web app demo

Complete the [one-time setup](./README.md#one-time-setup) to create the Todo Lite sample repo.

## 1. Start the Compose API

In the first terminal, from this folder:

```bash
./serve.sh
```

Leave it running and note the API URL it prints. If you already started the demo API for the
[desktop demo](./DESKTOP.md), reuse that URL instead of starting another instance.

## 2. Launch the web app

The web app is in the full Compose source checkout, which is separate from this demo
folder. In a second terminal, go to that checkout's `app/` directory (replace the
placeholder with the path to your checkout):

```bash
cd /path/to/compose.build.automate/app
npm install                                 # skip if already installed for desktop
VITE_COMPOSE_SERVER="http://127.0.0.1:PORT" npm run dev
```

Replace `PORT` with the API port printed by `./serve.sh`. Open `http://localhost:5173`.
The variable adds the demo server on first launch. If the browser already has saved servers,
add the printed API URL on the Connect screen.
The app opens on the **Projects** list with three projects:

- `todo-lite`: the demo's real project. Its runs use GitHub Copilot.
- `billing-engine-v2` (a credit and billing service) and `payments-api`: sample projects with
  22 work items: pending, needs attention at a gate or after a failure, stopped, completed and
  buggy. A scripted engine plays their runs, so starting one costs nothing; start one to see
  it running. `./setup.sh` makes them.

Nothing starts on its own: every item is manual.

Open one to view its work; the breadcrumb or the project switcher's
**All projects** brings you back to the list.

Open **Brainstorm again** on the project screen to revisit the design. Once the reviewed
summary is ready, **Start Fidelity Consolidation** records your approval and starts
the consolidation in the Foundation workspace. It shows the conversation, working and
published documents, and earlier sessions, including those started from the CLI or Desktop.

The demo serves **sample data**: **New / Import → Import from upstream** lists made-up Jira,
Azure DevOps and GitHub issues to import. Completed items show a placeholder **test
matrix**, not fake merge danger or service counts. Open an item with a branch to see its
current Git integration assessment, with blast radius and production disruption marked
Unknown. On a retried item (for example Todo Lite after a retry), choose an older run in
**Run history** to inspect its own pipeline, logs, verification outcome and trace.
It also lists **Web hooks · Planning API**, a local REST webhook fixture with two stable issues:
`PLN-1` (Add CSV export) and `PLN-2` (Fix duplicate invoice). The fixture runs on
an available local port while `./serve.sh` is running, so no external service or token is needed.

## Troubleshooting

The API allows browser requests from `http://localhost:5173` and `http://127.0.0.1:5173`.
If Vite selected another port and the browser reports a CORS error, add that origin to
`server.cors_origins` in `config.yml`. Copy the updated config with
`cp config.yml home/config.yml` from this folder and restart the API.

If the API can't start, see [shared troubleshooting](./README.md#shared-troubleshooting).
