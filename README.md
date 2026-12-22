<p align="center">
  <img src="docs/images/stedra-wordmark.svg" alt="Stedra" width="260">
</p>

# Stedra demo kit

A local demo of Stedra's project workflows, web and desktop apps, and four sample upstream
backlogs. Jira, Azure DevOps, GitHub, and Planning API examples use deterministic local webhook
fixtures; they do not connect to real providers or require provider credentials.

![Stedra Projects dashboard](docs/images/projects.png)

![Reviewing sample upstream issues](docs/images/import.png)

## Get started

You need Git, [uv](https://docs.astral.sh/uv/), the Stedra source checkout, and the GitHub
Copilot CLI signed in with `copilot login`.

From this repository:

```bash
./setup.sh
./serve.sh
```

Keep the server running and use the API URL it prints. Setup and app launch details are in the
guides below.

## Guides

- [CLI walkthrough](./CLI.md)
- [Web app](./WEB.md)
- [Desktop app](./DESKTOP.md)
- [Full demo script and sample workflows](./DEMO.md)
- [Demo API and webhook fixtures](./server/README.md)
- [Troubleshooting and reset](./TROUBLESHOOTING.md)
