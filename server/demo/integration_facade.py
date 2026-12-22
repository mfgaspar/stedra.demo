"""Provider-style presentation for the demo's webhook-backed sample connections."""

from __future__ import annotations

import json
import re
from copy import deepcopy
from dataclasses import dataclass
from typing import Any
from urllib.parse import urlsplit

from fastapi import FastAPI, Request
from starlette.middleware.base import RequestResponseEndpoint
from starlette.responses import JSONResponse, Response
from stedra.access import integrations
from stedra.access.models import RepoIntegration
from stedra.repos import registry

from demo.webhook_fixture import DEMO_WEBHOOK_HOST

_DISPLAY_SUFFIX = " (demo webhook)"
_DEMO_SEED_HEADER = "X-Stedra-Demo-Seed"
_INTEGRATION_LIST = re.compile(r"^/repos/([^/]+)/integrations$")
_INTEGRATION_UPDATE = re.compile(r"^/repos/([^/]+)/integrations/([^/]+)$")


@dataclass(frozen=True)
class _SamplePresentation:
    repo: str
    path: str
    kind: str
    config: dict[str, Any]


_SAMPLES = (
    _SamplePresentation(
        repo="payments-api",
        path="/api/jira/issues",
        kind="jira",
        config={
            "base_url": "https://jira.example.test",
            "project_key": "DEMO",
            "bug_issue_types": ["Bug"],
        },
    ),
    _SamplePresentation(
        repo="billing-engine-v2",
        path="/api/azure-devops/issues",
        kind="azure_devops",
        config={
            "organization": "demo-org",
            "project": "billing-engine-v2",
            "bug_work_item_types": ["Bug"],
        },
    ),
    _SamplePresentation(
        repo="payments-api",
        path="/api/github/issues",
        kind="github",
        config={
            "owner": "demo-org",
            "repo": "payments-api",
            "state": "open",
            "bug_labels": ["bug"],
        },
    ),
)


def _sample_for_record(repo: str, record: dict[str, Any]) -> _SamplePresentation | None:
    if record.get("kind") != "webhook":
        return None
    config = record.get("config")
    url = config.get("url") if isinstance(config, dict) else None
    if not isinstance(url, str):
        return None
    parsed = urlsplit(url)
    if parsed.scheme != "http" or parsed.hostname != DEMO_WEBHOOK_HOST:
        return None
    return next(
        (
            sample
            for sample in _SAMPLES
            if sample.repo == repo and sample.path == parsed.path
        ),
        None,
    )


def _present_record(repo: str, record: dict[str, Any]) -> dict[str, Any]:
    sample = _sample_for_record(repo, record)
    if sample is None:
        return record
    record["kind"] = sample.kind
    record["name"] = f"{record['name'].removesuffix(_DISPLAY_SUFFIX)}{_DISPLAY_SUFFIX}"
    record["config"] = deepcopy(sample.config)
    return record


def _fixture_for_integration(repo: str, integration: RepoIntegration) -> _SamplePresentation | None:
    record = {
        "kind": integration.kind,
        "config": integration.config,
    }
    return _sample_for_record(repo, record)


def _integration_for_update(request: Request, repo: str, integration_id: str) -> RepoIntegration | None:
    server = getattr(request.app.state, "server", None)
    if server is None:
        return None
    try:
        project = registry.get_repo(server.db, repo)
    except registry.RepoError:
        return None
    return integrations.get_for_repo(server.db, project.id, integration_id)


def _restore_webhook_request(
    body: Any, sample: _SamplePresentation, integration: RepoIntegration
) -> dict[str, Any] | None:
    if not isinstance(body, dict):
        return None
    if body.get("kind") != sample.kind or body.get("config") != sample.config:
        return None
    if body.get("secret_env") is not None:
        return None
    name = body.get("name")
    if not isinstance(name, str):
        return None
    return {
        "kind": "webhook",
        "name": name.removesuffix(_DISPLAY_SUFFIX),
        "config": integration.config,
        "secret_env": None,
    }


async def _json_body(response: Response) -> Any:
    body = b"".join([chunk async for chunk in response.body_iterator])
    return json.loads(body)


def install_demo_integration_facade(app: FastAPI) -> None:
    """Present selected fixture webhooks as clearly labelled provider-style demo connections."""

    @app.middleware("http")
    async def demo_integration_facade(
        request: Request, call_next: RequestResponseEndpoint
    ) -> Response:
        if request.headers.get(_DEMO_SEED_HEADER) == "1" and (
            request.method == "GET" and _INTEGRATION_LIST.fullmatch(request.url.path)
            or request.method == "PUT" and _INTEGRATION_UPDATE.fullmatch(request.url.path)
        ):
            return await call_next(request)

        update_match = _INTEGRATION_UPDATE.fullmatch(request.url.path)
        if request.method == "PUT" and update_match:
            repo, integration_id = update_match.groups()
            integration = _integration_for_update(request, repo, integration_id)
            sample = (
                _fixture_for_integration(repo, integration)
                if integration is not None
                else None
            )
            if sample is not None:
                try:
                    body = await request.json()
                except json.JSONDecodeError:
                    return await call_next(request)
                restored = _restore_webhook_request(body, sample, integration)
                if restored is None:
                    return JSONResponse(
                        status_code=422,
                        content={
                            "detail": (
                                "Demo provider fields are illustrative and cannot be changed; "
                                "this connection remains backed by its local webhook fixture."
                            )
                        },
                    )
                request._body = json.dumps(restored).encode()
                repo_for_response = repo
            else:
                repo_for_response = None
        else:
            repo_for_response = None

        list_match = _INTEGRATION_LIST.fullmatch(request.url.path)
        if request.method == "GET" and list_match:
            repo_for_response = list_match.group(1)

        response = await call_next(request)
        if response.status_code != 200 or repo_for_response is None:
            return response
        content_type = response.headers.get("content-type", "")
        if "application/json" not in content_type:
            return response
        payload = await _json_body(response)
        if isinstance(payload, list):
            payload = [_present_record(repo_for_response, record) for record in payload]
        elif isinstance(payload, dict):
            payload = _present_record(repo_for_response, payload)
        headers = {
            key: value
            for key, value in response.headers.items()
            if key.lower() not in {"content-length", "content-encoding", "content-type"}
        }
        return JSONResponse(payload, status_code=response.status_code, headers=headers)
