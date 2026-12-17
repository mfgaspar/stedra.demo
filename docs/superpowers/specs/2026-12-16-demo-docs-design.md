# Demo documentation design

- **Intent:** Make it clear that this repository now contains the demo kit and its API server, and make starting the demo straightforward.
- **Goal:** Lead with a short two-step flow: run `./setup.sh` once, then `./serve.sh` whenever the API is needed. Point readers to the correct app checkout for Web and Desktop, while keeping the existing detailed guides.
- **Non-goals:** Do not add a combined launcher or change script behavior, the demo implementation, or app locations.
- **Constraints:** Setup and serving still depend on the Compose source checkout; Web and Desktop clients are launched from its `app/` directory. CLI does not need the API.
- **Approaches:** Keep the existing setup/start separation and clarify it in the docs (**selected**; setup is a one-time operation and should not run implicitly on every start). Alternatively, add a one-command wrapper, which hides setup side effects and adds another entry point without removing the separate client launch steps.
- **Implementation:** Update the top-level README to identify this repository as the demo kit, provide the minimal setup/API startup steps, and link to the CLI, Web, Desktop, and presenter guides. Align platform guides only where their startup instructions conflict with this flow.
