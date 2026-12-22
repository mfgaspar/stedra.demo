from __future__ import annotations

import importlib
import os
import re
import select
import signal
import socket
import subprocess
import sys
import time
from collections.abc import Iterator
from contextlib import contextmanager
from http.server import ThreadingHTTPServer
from pathlib import Path
from threading import Thread

import httpx
import pytest
import yaml

DEMO_DIR = Path(__file__).resolve().parents[1]
STEDRA_CHECKOUT = Path(os.environ.get("STEDRA_CHECKOUT", Path.cwd())).resolve()
sys.path.insert(0, str(DEMO_DIR / "server"))

write_config = importlib.import_module("demo.repos").write_config
webhook_integration = importlib.import_module("demo.repos").webhook_integration
Seeder = importlib.import_module("demo.seed").Seeder
create_fixture_server = importlib.import_module("demo.webhook_fixture").create_fixture_server
present_record = importlib.import_module("demo.integration_facade")._present_record


@contextmanager
def running_fixture(port: int = 0) -> Iterator[ThreadingHTTPServer]:
    server = create_fixture_server(port=port)
    thread = Thread(target=server.serve_forever, daemon=True)
    thread.start()
    try:
        yield server
    finally:
        server.shutdown()
        server.server_close()
        thread.join(timeout=2)


def test_demo_webhook_fixture_serves_provider_sample_issues() -> None:
    with running_fixture() as server:
        base = f"http://127.0.0.1:{server.server_port}"
        examples = {
            "/api/jira/issues": [f"JIRA-{number}" for number in range(101, 109)],
            "/api/azure-devops/issues": [f"ADO-{number}" for number in range(201, 209)],
            "/api/github/issues": [f"GH-{number}" for number in range(301, 309)],
            "/api/issues": [f"PLN-{number}" for number in range(1, 9)],
        }
        responses = {
            path: httpx.get(f"{base}{path}")
            for path in examples
        }

    for path, keys in examples.items():
        response = responses[path]
        assert response.status_code == 200
        issues = response.json()["issues"]
        assert [issue["key"] for issue in issues] == keys
        assert len({issue["key"] for issue in issues}) == 8
        assert sum(issue["kind"] == "feature" for issue in issues) == 4
        assert sum(issue["kind"] == "bug" for issue in issues) == 4
        assert all(issue["summary"] and issue["description"] for issue in issues)
        assert all("Open question:" in issue["description"] for issue in issues)
        assert all(issue["html_url"].startswith("https://") for issue in issues)
        assert all(
            "Acceptance criteria:" in issue["description"]
            for issue in issues
            if issue["kind"] == "feature"
        )
        assert len(issues[1]["description"]) < 100


def test_demo_webhook_fixture_rejects_unknown_paths_and_methods() -> None:
    with running_fixture() as server:
        url = f"http://127.0.0.1:{server.server_port}"
        unknown_path = httpx.get(f"{url}/unknown")
        unsupported_method = httpx.post(f"{url}/api/issues")

    assert unknown_path.status_code == 404
    assert unsupported_method.status_code == 405


def test_demo_webhook_fixture_rejects_an_occupied_port() -> None:
    server = create_fixture_server(port=0)
    try:
        with pytest.raises(OSError):
            create_fixture_server(port=server.server_port)
    finally:
        server.server_close()


def test_write_config_does_not_persist_a_webhook_port(tmp_path: Path) -> None:
    write_config(tmp_path)
    config = yaml.safe_load((tmp_path / "config.yml").read_text())

    assert "backlog_hooks" not in config["server"]
    assert "port" not in config["server"]


def test_demo_facade_leaves_non_fixture_integrations_unchanged() -> None:
    external_webhook = {
        "kind": "webhook",
        "name": "External backlog",
        "config": {"url": "https://backlog.example.test/issues"},
    }
    native_jira = {
        "kind": "jira",
        "name": "Live Jira",
        "config": {"base_url": "https://customer.atlassian.net", "project_key": "APP"},
    }

    assert present_record("payments-api", external_webhook.copy()) == external_webhook
    assert present_record("payments-api", native_jira.copy()) == native_jira


def test_seed_refresh_removes_duplicate_sample_webhooks(monkeypatch: pytest.MonkeyPatch) -> None:
    fixture_base_url = "http://127.0.0.1:43210"
    records: dict[str, list[dict[str, object]]] = {
        "billing-engine-v2": [
            {
                **webhook_integration(
                    "Azure DevOps Sample", "http://127.0.0.1:12345/api/azure-devops/issues"
                ),
                "secret_env": None,
                "id": "ado-current",
            },
            {
                **webhook_integration(
                    "Azure DevOps Sample", "http://127.0.0.1:23456/api/azure-devops/issues"
                ),
                "secret_env": None,
                "id": "ado-stale",
            },
        ],
        "payments-api": [],
    }

    def fake_call(self: Seeder, method: str, path: str, **kwargs: object) -> object:
        repo, _, suffix = path.removeprefix("/repos/").partition("/")
        if method == "GET" and suffix == "integrations":
            if kwargs.get("headers") == {"X-Stedra-Demo-Seed": "1"}:
                return [record.copy() for record in records[repo]]
            return [present_record(repo, record.copy()) for record in records[repo]]
        if method == "PUT":
            assert kwargs.get("headers") == {"X-Stedra-Demo-Seed": "1"}
            integration_id = suffix.removeprefix("integrations/")
            body = kwargs["json"]
            records[repo] = [
                {**body, "id": integration_id} if item["id"] == integration_id else item
                for item in records[repo]
            ]
        elif method == "DELETE":
            integration_id = suffix.removeprefix("integrations/")
            records[repo] = [item for item in records[repo] if item["id"] != integration_id]
        elif method == "POST":
            body = kwargs["json"]
            records[repo].append({**body, "id": f"created-{len(records[repo])}"})
        return None

    monkeypatch.setattr(Seeder, "call", fake_call)
    seeder = Seeder("http://demo.invalid", fixture_base_url)
    try:
        seeder.configure_sample_integrations()
    finally:
        seeder.http.close()

    azure_samples = [
        item for item in records["billing-engine-v2"] if item["name"] == "Azure DevOps Sample"
    ]
    assert len(azure_samples) == 1
    assert azure_samples[0]["config"]["url"] == (
        f"{fixture_base_url}/api/azure-devops/issues"
    )


def test_env_script_uses_stedra_cli_and_rejects_legacy_home(tmp_path: Path) -> None:
    checkout = tmp_path / "checkout"
    executable = checkout / ".venv" / "bin" / "sted"
    executable.parent.mkdir(parents=True)
    executable.write_text("#!/bin/sh\n")
    executable.chmod(0o755)
    home = tmp_path / "home"
    env = {
        **os.environ,
        "STEDRA_CHECKOUT": str(checkout),
        "STEDRA_HOME": str(home),
        "DEMO_ENV": str(DEMO_DIR / "env.sh"),
    }

    sourced = subprocess.run(
        [
            "bash",
            "-c",
            'source "$DEMO_ENV"; result=$?; printf "sted=%s\\n" "$(command -v sted)"; exit "$result"',
        ],
        capture_output=True,
        text=True,
        env=env,
        check=False,
    )
    assert sourced.returncode == 0, sourced.stderr
    assert f"sted={executable}" in sourced.stdout
    assert f"STEDRA_HOME={home}" in sourced.stdout

    home.mkdir()
    legacy_db = home / "compose.db"
    legacy_db.write_bytes(b"old demo store")
    rejected = subprocess.run(
        [
            "bash",
            "-c",
            'source "$DEMO_ENV"; exit $?',
        ],
        capture_output=True,
        text=True,
        env=env,
        check=False,
    )
    assert rejected.returncode != 0
    assert "run ./reset.sh and ./setup.sh" in rejected.stderr
    assert legacy_db.read_bytes() == b"old demo store"


def test_env_script_reports_missing_sted_cli(tmp_path: Path) -> None:
    checkout = tmp_path / "checkout"
    checkout.mkdir()
    home = tmp_path / "home"
    empty_bin = tmp_path / "bin"
    empty_bin.mkdir()
    env = {
        **os.environ,
        "PATH": f"{empty_bin}:/usr/bin:/bin",
        "STEDRA_CHECKOUT": str(checkout),
        "STEDRA_HOME": str(home),
        "DEMO_ENV": str(DEMO_DIR / "env.sh"),
    }

    result = subprocess.run(
        ["bash", "-c", 'source "$DEMO_ENV"; exit $?'],
        capture_output=True,
        text=True,
        env=env,
        check=False,
    )

    assert result.returncode != 0
    assert "sted not found" in result.stderr


def test_demo_server_rejects_legacy_compose_database(tmp_path: Path) -> None:
    legacy_db = tmp_path / "compose.db"
    legacy_db.write_bytes(b"old demo store")
    result = subprocess.run(
        [
            sys.executable,
            str(DEMO_DIR / "server" / "demo_server.py"),
            "--home",
            str(tmp_path),
            "--no-seed",
        ],
        cwd=STEDRA_CHECKOUT,
        capture_output=True,
        text=True,
        timeout=20,
        check=False,
    )

    assert result.returncode != 0
    assert "Legacy demo database found" in result.stderr
    assert "./reset.sh and ./setup.sh" in result.stderr
    assert legacy_db.read_bytes() == b"old demo store"
    assert not (tmp_path / "stedra.db").exists()


def test_demo_server_assigns_ports_and_serves_project_webhook_integration(
    tmp_path: Path,
) -> None:
    config_path = tmp_path / "config.yml"
    root = STEDRA_CHECKOUT
    preferred_port = socket.socket()
    try:
        preferred_port.bind(("127.0.0.1", 8765))
        preferred_port.listen()
    except OSError:
        preferred_port.close()
        preferred_port = None
    process = subprocess.Popen(
        [
            sys.executable,
            "-u",
            str(DEMO_DIR / "server" / "demo_server.py"),
            "--home",
            str(tmp_path),
            "--no-seed",
        ],
        cwd=root,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
    )
    api_port = fixture_port = None
    output = b""
    try:
        assert process.stdout is not None
        deadline = time.monotonic() + 15
        while (api_port is None or fixture_port is None) and time.monotonic() < deadline:
            ready, _, _ = select.select([process.stdout], [], [], 1)
            if not ready:
                continue
            chunk = os.read(process.stdout.fileno(), 4096)
            if not chunk:
                break
            output += chunk
            if match := re.search(rb"Stedra demo server on http://127\.0\.0\.1:(\d+)", output):
                api_port = int(match.group(1))
            if match := re.search(rb"Local backlog fixtures on http://127\.0\.0\.1:(\d+)", output):
                fixture_port = int(match.group(1))
        assert api_port and fixture_port and api_port != fixture_port, output[-500:]
        assert api_port != 8765
        assert b"Port 8765 is already in use" in output
        with httpx.Client(timeout=2) as client:
            for _ in range(50):
                try:
                    if client.get(f"http://127.0.0.1:{api_port}/health").status_code == 200:
                        break
                except httpx.ConnectError:
                    time.sleep(0.1)
            else:
                pytest.fail("Demo API never became ready")
            config = yaml.safe_load(config_path.read_text())
            assert config["defaults"]["engine"] == "copilot"
            assert "integrations" not in config
            billing_fixtures = {
                "Azure DevOps Sample": (
                    "/api/azure-devops/issues",
                    [f"ADO-{number}" for number in range(201, 209)],
                ),
                "Planning API": ("/api/issues", [f"PLN-{number}" for number in range(1, 9)]),
            }
            payments_fixtures = {
                "Jira Sample": ("/api/jira/issues", [f"JIRA-{number}" for number in range(101, 109)]),
                "GitHub Sample": ("/api/github/issues", [f"GH-{number}" for number in range(301, 309)]),
            }
            provider_presentations = {
                "Jira Sample": (
                    "jira",
                    {
                        "base_url": "https://jira.example.test",
                        "project_key": "DEMO",
                        "bug_issue_types": ["Bug"],
                    },
                ),
                "Azure DevOps Sample": (
                    "azure_devops",
                    {
                        "organization": "demo-org",
                        "project": "billing-engine-v2",
                        "bug_work_item_types": ["Bug"],
                    },
                ),
                "GitHub Sample": (
                    "github",
                    {
                        "owner": "demo-org",
                        "repo": "payments-api",
                        "state": "open",
                        "bug_labels": ["bug"],
                    },
                ),
            }
            projects = {"billing-engine-v2": billing_fixtures, "payments-api": payments_fixtures}
            registered = {}
            sample_imported_key = None
            for repo, fixtures in projects.items():
                repo_url = f"http://127.0.0.1:{api_port}/repos/{repo}"
                for _ in range(50):
                    response = client.get(f"{repo_url}/integrations")
                    if response.status_code == 200 and len(response.json()) >= 2:
                        break
                    time.sleep(0.1)
                response.raise_for_status()
                integrations = {
                    item["name"].removesuffix(" (demo webhook)"): item
                    for item in response.json()
                }
                assert set(integrations) == set(fixtures)
                registered[repo] = integrations
                for name, (route, keys) in fixtures.items():
                    integration = integrations[name]
                    if name in provider_presentations:
                        expected_kind, expected_config = provider_presentations[name]
                        assert integration["kind"] == expected_kind
                        assert integration["config"] == expected_config
                        assert "(demo webhook)" in integration["name"]
                        edited = client.put(
                            f"{repo_url}/integrations/{integration['id']}",
                            json={
                                "kind": expected_kind,
                                "name": (
                                    "Billing tracker"
                                    if name == "Jira Sample"
                                    else integration["name"]
                                ),
                                "config": expected_config,
                                "secret_env": None,
                            },
                        )
                        edited.raise_for_status()
                        assert edited.json()["kind"] == expected_kind
                        assert edited.json()["config"] == expected_config
                        assert edited.json()["name"] == (
                            "Billing tracker (demo webhook)"
                            if name == "Jira Sample"
                            else integration["name"]
                        )
                        if name == "Jira Sample":
                            rejected_edit = client.put(
                                f"{repo_url}/integrations/{integration['id']}",
                                json={
                                    "kind": expected_kind,
                                    "name": integration["name"],
                                    "config": {**expected_config, "project_key": "LIVE"},
                                    "secret_env": None,
                                },
                            )
                            assert rejected_edit.status_code == 422
                    else:
                        assert integration["kind"] == "webhook"
                        assert integration["config"]["url"] == (
                            f"http://127.0.0.1:{fixture_port}{route}"
                        )
                    params = {"provider": integration["id"]}
                    backlog = client.get(f"{repo_url}/backlog", params=params)
                    assert backlog.status_code == 200, backlog.text
                    assert [item["source_key"] for item in backlog.json()["items"]] == keys
                    tested = client.post(
                        f"{repo_url}/integrations/{integration['id']}/test"
                    )
                    tested.raise_for_status()
                    assert tested.json() == {"ok": True}
                    assert all(
                        item["source_url"].startswith("https://")
                        for item in backlog.json()["items"]
                    )
                    imported_keys = client.get(f"{repo_url}/backlog/imported", params=params)
                    imported_keys.raise_for_status()
                    assert imported_keys.json() == []
                    if name == "Jira Sample":
                        imported_sample = client.post(
                            f"{repo_url}/work-items/import",
                            json={
                                "provider": integration["id"],
                                "source_keys": ["JIRA-101"],
                            },
                        )
                        assert imported_sample.status_code == 201, imported_sample.text
                        sample_imported_key = imported_sample.json()[0]["key"]
            assert "backlog_hooks" not in yaml.safe_load(config_path.read_text())["server"]
            billing_url = f"http://127.0.0.1:{api_port}/repos/billing-engine-v2"
            legacy_ids = {}
            for name, (route, _) in payments_fixtures.items():
                legacy = client.post(
                    f"{billing_url}/integrations",
                    json=webhook_integration(name, f"http://127.0.0.1:{fixture_port}{route}"),
                )
                legacy.raise_for_status()
                legacy_ids[name] = legacy.json()["id"]
            custom_url = "https://backlog.example.test/api/issues"
            custom = client.post(
                f"{billing_url}/integrations",
                json=webhook_integration("Jira Sample", custom_url),
            )
            custom.raise_for_status()
            custom_id = custom.json()["id"]
            listed_custom = client.get(f"{billing_url}/integrations")
            listed_custom.raise_for_status()
            custom_record = next(item for item in listed_custom.json() if item["id"] == custom_id)
            assert custom_record["kind"] == "webhook"
            assert custom_record["config"]["url"] == custom_url
            imported = client.post(
                f"{billing_url}/work-items/import",
                json={"provider": legacy_ids["Jira Sample"], "source_keys": ["JIRA-101"]},
            )
            assert imported.status_code == 201, imported.text
            imported_key = imported.json()[0]["key"]

        process.terminate()
        process.wait(timeout=5)
        process = subprocess.Popen(
            [
                sys.executable,
                "-u",
                str(DEMO_DIR / "server" / "demo_server.py"),
                "--home",
                str(tmp_path),
                "--no-seed",
            ],
            cwd=root,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
        )
        api_port = fixture_port = None
        output = b""
        assert process.stdout is not None
        deadline = time.monotonic() + 15
        while (api_port is None or fixture_port is None) and time.monotonic() < deadline:
            ready, _, _ = select.select([process.stdout], [], [], 1)
            if not ready:
                continue
            chunk = os.read(process.stdout.fileno(), 4096)
            if not chunk:
                break
            output += chunk
            if match := re.search(rb"Stedra demo server on http://127\.0\.0\.1:(\d+)", output):
                api_port = int(match.group(1))
            if match := re.search(rb"Local backlog fixtures on http://127\.0\.0\.1:(\d+)", output):
                fixture_port = int(match.group(1))
        assert api_port and fixture_port, output[-500:]
        with httpx.Client(timeout=2) as client:
            expected_records = {}
            for repo, fixtures in projects.items():
                for name, (route, _) in fixtures.items():
                    if name in provider_presentations:
                        expected_records[registered[repo][name]["id"]] = provider_presentations[name]
                    else:
                        expected_records[registered[repo][name]["id"]] = (
                            "webhook",
                            {
                                "url": f"http://127.0.0.1:{fixture_port}{route}",
                                "items_path": "issues",
                                "fields": {
                                    "source_key": "key",
                                    "title": "summary",
                                    "type": "kind",
                                    "spec": "description",
                                    "source_url": "html_url",
                                },
                            },
                        )
            expected_records[custom_id] = ("webhook", None)
            for _ in range(50):
                try:
                    responses = {
                        repo: client.get(f"http://127.0.0.1:{api_port}/repos/{repo}/integrations")
                        for repo in projects
                    }
                    if all(response.status_code == 200 for response in responses.values()):
                        refreshed = {
                            item["id"]: item
                            for response in responses.values()
                            for item in response.json()
                        }
                        if all(
                            integration_id in refreshed
                            and refreshed[integration_id]["kind"] == expected_kind
                            and (
                                expected_config is None
                                or refreshed[integration_id]["config"] == expected_config
                            )
                            for integration_id, (expected_kind, expected_config)
                            in expected_records.items()
                        ):
                            break
                except httpx.ConnectError:
                    pass
                time.sleep(0.1)
            else:
                pytest.fail("The split sample integrations did not refresh and retire old copies")
            assert set(legacy_ids.values()).isdisjoint(refreshed)
            saved = client.get(
                f"http://127.0.0.1:{api_port}/repos/billing-engine-v2/work-items/{imported_key}"
            )
            saved.raise_for_status()
            assert saved.json()["source_key"] == "JIRA-101"
            assert sample_imported_key is not None
            sample_saved = client.get(
                f"http://127.0.0.1:{api_port}/repos/payments-api/work-items/{sample_imported_key}"
            )
            sample_saved.raise_for_status()
            assert sample_saved.json()["source_key"] == "JIRA-101"
    finally:
        if process.poll() is None:
            process.send_signal(signal.SIGINT)
        try:
            process.wait(timeout=10)
        except subprocess.TimeoutExpired:
            process.kill()
            process.wait(timeout=5)
            raise
        finally:
            if process.stdout is not None:
                process.stdout.close()
            if preferred_port is not None:
                preferred_port.close()
    assert process.returncode == 0
    for port in (api_port, fixture_port):
        assert port is not None
        with pytest.raises(OSError):
            socket.create_connection(("127.0.0.1", port), timeout=1)


def test_seed_only_does_not_bind_the_normal_api_port(tmp_path: Path) -> None:
    root = STEDRA_CHECKOUT
    result = subprocess.run(
        [
            sys.executable, "-u", str(DEMO_DIR / "server" / "demo_server.py"),
            "--home", str(tmp_path), "--seed-only", "--no-seed",
        ],
        cwd=root,
        capture_output=True,
        text=True,
        timeout=20,
        check=True,
    )

    match = re.search(r"Stedra demo server on http://127\.0\.0\.1:(\d+)", result.stdout)
    assert match, result.stdout
    assert int(match.group(1)) != 8765
    assert "Repos registered, no work items" in result.stdout
    assert "CancelledError" not in result.stderr
