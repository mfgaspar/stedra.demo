# Desktop app demo

Complete the [one-time setup](./README.md#one-time-setup) to create the Todo Lite sample repo.

## 1. Start the Stedra API

In the first terminal, from this folder:

```bash
./serve.sh
```

Leave it running and note the API URL it prints. If you already started the demo API for the
[web demo](./WEB.md), reuse that URL instead of starting another instance.

## 2. Launch the desktop app

The desktop app is in the full Stedra source checkout, which is separate from this demo
folder. In a second terminal, go to that checkout's `app/` directory (replace the
placeholder with the path to your checkout):

```bash
cd /path/to/compose.build.automate/app
npm install                                 # first time only
npm run desktop:dev
```

In the Electron window, connect to the printed API URL. The app opens on the server's
**Projects** list with three projects:

- `todo-lite`: the demo's real project. Its runs use GitHub Copilot.
- `billing-engine-v2` (a credit and billing service) and `payments-api`: sample projects with
  26 scripted work items: pending, needs attention at a gate or after a failure, stopped,
  completed, buggy and blocked. A scripted engine plays their runs, so
  starting one costs nothing; start one to see
  it running. `./setup.sh` makes them.

Nothing starts on its own: every item is manual.

In `billing-engine-v2`, **Review-ready invoice export** demonstrates the optional checklist,
a clear code review and PR-description preparation; the typed PR step safely skips because
the sample repo has no GitHub origin. **Demonstrate the blocked code-review gate** pauses at
review approval. These review reports are scripted sample output, not live assessments.

The Import tab shows the current project's local sample backlogs: **Azure DevOps Sample**
and **Planning API** in `billing-engine-v2`; **Jira Sample** and **GitHub Sample** in
`payments-api`. Each has four features with acceptance criteria and four bugs with repro
details; every issue also raises a material open question. These are fixtures, not native
provider connections. Use **Review selected** to assess issues; all samples should enter **Needs
discussion** and wait for **Continue chat review** and explicit confirmation before import. This
review uses the configured Copilot engine, requires normal Copilot sign-in, and may incur model
cost.

Open one to view its work, or use **New project** to try Brainstorming
and Intention Foundation with a fresh project. The breadcrumb or the project switcher's **All projects**
brings you back to the list.

Open **Brainstorm again** on the project screen to revisit the design. Once the reviewed
summary is ready, **Start Intention Foundation** records your approval and starts
the consolidation in the Foundation workspace. It shows the conversation, working and
published documents, and earlier sessions, including those started from the CLI or Web.

Completed items show a placeholder **test matrix**, not fake merge danger or service counts.
Open an item with a branch to see its
current Git integration assessment, with blast radius and production disruption marked
Unknown. On a retried item (for example Todo Lite after a retry), choose an older run in
**Run history** to inspect its own pipeline, logs, verification outcome and trace.

If the API can't start, see [shared troubleshooting](./README.md#shared-troubleshooting).
