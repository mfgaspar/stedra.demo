"""A deterministic local REST endpoint for the development demo's webhook provider."""

from __future__ import annotations

import json
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

DEMO_WEBHOOK_HOST = "127.0.0.1"

_BACKLOGS = {
    "/api/jira/issues": [
        {
            "key": "JIRA-101",
            "summary": "Make charge retries idempotent",
            "kind": "feature",
            "description": (
                "Add an optional idempotency key to payments.api.charge. For this sample, "
                "keep the keys in memory; no payment provider or database is required.\n\n"
                "Acceptance criteria:\n"
                "- Reusing a key with the same amount and method returns the original result.\n"
                "- Reusing a key with a different amount or method raises ValueError.\n"
                "- Calls without a key keep the existing response."
            ),
            "html_url": "https://jira.example.test/browse/JIRA-101",
        },
        {
            "key": "JIRA-102",
            "summary": "Unsupported payment methods are accepted",
            "kind": "bug",
            "description": "Charge reports success for methods other than card or SEPA.",
            "html_url": "https://jira.example.test/browse/JIRA-102",
        },
    ],
    "/api/azure-devops/issues": [
        {
            "key": "ADO-201",
            "summary": "Filter draft and finalized invoices",
            "kind": "feature",
            "description": (
                "Add a helper in billing.invoice that filters an iterable of Invoice objects "
                "by their final flag. The sample has no invoice UI or database.\n\n"
                "Acceptance criteria:\n"
                "- The draft filter returns only invoices with final=False.\n"
                "- The finalized filter returns only invoices with final=True.\n"
                "- Matching invoices retain their input order; no matches returns an empty list."
            ),
            "html_url": "https://dev.azure.example.test/workitems/ADO-201",
        },
        {
            "key": "ADO-202",
            "summary": "Blank invoice numbers are accepted",
            "kind": "bug",
            "description": "An invoice can be created with no usable number.",
            "html_url": "https://dev.azure.example.test/workitems/ADO-202",
        },
    ],
    "/api/github/issues": [
        {
            "key": "GH-301",
            "summary": "Validate partial refund amounts",
            "kind": "feature",
            "description": (
                "Add a refund validation helper in payments.api for amounts in integer cents. "
                "It should validate the amount against a successful charge result without "
                "calling a payment provider or changing the charge response.\n\n"
                "Acceptance criteria:\n"
                "- Accept positive partial and full refunds up to the original charge amount.\n"
                "- Reject zero, negative amounts, and amounts above the original charge.\n"
                "- Return the validated amount in cents without modifying the charge result."
            ),
            "html_url": "https://github.example.test/issues/301",
        },
        {
            "key": "GH-302",
            "summary": "Charge accepts fractional cents",
            "kind": "bug",
            "description": "Some non-integer amounts get through the charge validation.",
            "html_url": "https://github.example.test/issues/302",
        },
    ],
    "/api/issues": [
        {
            "key": "PLN-1",
            "summary": "Add CSV export for invoices",
            "kind": "feature",
            "description": (
                "Add a helper in billing.invoice that returns a CSV string for a sequence "
                "of Invoice objects. Use their number, currency, total in cents, and final flag.\n\n"
                "Acceptance criteria:\n"
                "- Write number,currency,total_cents,final as the header and preserve input order.\n"
                "- Quote invoice numbers with commas or quotes so they round-trip.\n"
                "- Empty results produce a header-only file."
            ),
            "html_url": "https://planning.example.test/issues/PLN-1",
        },
        {
            "key": "PLN-2",
            "summary": "Replayed payment events are handled twice",
            "kind": "bug",
            "description": "A replayed provider event sometimes gets processed again.",
            "html_url": "https://planning.example.test/issues/PLN-2",
        },
    ],
}


class _Handler(BaseHTTPRequestHandler):
    def do_GET(self) -> None:
        issues = _BACKLOGS.get(self.path)
        if issues is None:
            self.send_error(404)
            return
        body = json.dumps({"issues": issues}).encode()
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_POST(self) -> None:
        self.send_error(405)

    def log_message(self, format: str, *args: object) -> None:
        return


class _FixtureServer(ThreadingHTTPServer):
    allow_reuse_address = True
    daemon_threads = True


def create_fixture_server(host: str = DEMO_WEBHOOK_HOST, port: int = 0) -> ThreadingHTTPServer:
    """Create the local fixture server, binding its address immediately."""
    return _FixtureServer((host, port), _Handler)
