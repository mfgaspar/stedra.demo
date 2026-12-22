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
                "- Calls without a key keep the existing response.\n\n"
                "Open question: How long should keys remain valid?"
            ),
            "html_url": "https://jira.example.test/browse/JIRA-101",
        },
        {
            "key": "JIRA-102",
            "summary": "Unsupported payment methods are accepted",
            "kind": "bug",
            "description": (
                "Charge reports success for methods other than card or SEPA. "
                "Open question: Reject or support more?"
            ),
            "html_url": "https://jira.example.test/browse/JIRA-102",
        },
        {
            "key": "JIRA-103",
            "summary": "Retry transient charge failures with a fixed limit",
            "kind": "feature",
            "description": (
                "Add retry handling for transient failures returned by payments.api.charge.\n\n"
                "Acceptance criteria:\n"
                "- Retry timeouts and temporary gateway errors, but not hard declines.\n"
                "- Make at most three attempts for one charge request.\n"
                "- Return the final failure when all allowed attempts fail.\n\n"
                "Open question: Should retries wait between attempts?"
            ),
            "html_url": "https://jira.example.test/browse/JIRA-103",
        },
        {
            "key": "JIRA-104",
            "summary": "Store payment method update history",
            "kind": "feature",
            "description": (
                "Record changes to a customer's payment method for support investigations.\n\n"
                "Acceptance criteria:\n"
                "- Store the customer, change time, and payment method type.\n"
                "- Do not store card numbers, security codes, or other payment secrets.\n"
                "- Return history in chronological order.\n\n"
                "Open question: How long should support history be retained?"
            ),
            "html_url": "https://jira.example.test/browse/JIRA-104",
        },
        {
            "key": "JIRA-105",
            "summary": "Expire abandoned payment intents",
            "kind": "feature",
            "description": (
                "Add a helper that marks an unconfirmed payment intent as expired after its "
                "configured lifetime.\n\n"
                "Acceptance criteria:\n"
                "- Confirmed intents are never expired by this helper.\n"
                "- Expired intents cannot be charged.\n"
                "- Return the intent's updated status to the caller.\n\n"
                "Open question: How is the configured lifetime selected?"
            ),
            "html_url": "https://jira.example.test/browse/JIRA-105",
        },
        {
            "key": "JIRA-106",
            "summary": "Repeated charge webhook creates duplicate ledger entries",
            "kind": "bug",
            "description": (
                "Repro: process the same successful charge event twice. The payment is recorded "
                "twice in the ledger. Expected: handling a repeated event is idempotent and "
                "leaves exactly one ledger entry.\n\n"
                "Open question: Which event fields identify duplicates?"
            ),
            "html_url": "https://jira.example.test/browse/JIRA-106",
        },
        {
            "key": "JIRA-107",
            "summary": "Expired card failures are reported as gateway outages",
            "kind": "bug",
            "description": (
                "Repro: charge a card marked expired by the test fixture. The caller receives a "
                "temporary gateway error and retries it. Expected: return a non-retryable "
                "payment-method error.\n\n"
                "Open question: Should other invalid card states use the same error?"
            ),
            "html_url": "https://jira.example.test/browse/JIRA-107",
        },
        {
            "key": "JIRA-108",
            "summary": "Lowercase currency codes fail validation",
            "kind": "bug",
            "description": (
                "Repro: submit a charge with currency `eur`. The request is rejected even though "
                "`EUR` is supported. Expected: normalize supported currency codes before "
                "validation and preserve the existing response format.\n\n"
                "Open question: Should surrounding whitespace also be normalized?"
            ),
            "html_url": "https://jira.example.test/browse/JIRA-108",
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
                "- Matching invoices retain their input order; no matches returns an empty list.\n\n"
                "Open question: What should happen when an invoice has no final flag?"
            ),
            "html_url": "https://dev.azure.example.test/workitems/ADO-201",
        },
        {
            "key": "ADO-202",
            "summary": "Blank invoice numbers are accepted",
            "kind": "bug",
            "description": (
                "An invoice can be created with no usable number. "
                "Open question: Which number formats are valid?"
            ),
            "html_url": "https://dev.azure.example.test/workitems/ADO-202",
        },
        {
            "key": "ADO-203",
            "summary": "Calculate prorated charges for mid-cycle upgrades",
            "kind": "feature",
            "description": (
                "Add a billing helper that calculates the unused credit and new-plan charge "
                "when a subscription changes plans mid-cycle.\n\n"
                "Acceptance criteria:\n"
                "- Use integer cents for every calculation.\n"
                "- Use the same cycle start and end for both plans.\n"
                "- Return the credit and charge as separate invoice lines.\n\n"
                "Open question: How should partial-cycle cents be rounded?"
            ),
            "html_url": "https://dev.azure.example.test/workitems/ADO-203",
        },
        {
            "key": "ADO-204",
            "summary": "Apply customer tax exemptions to invoice lines",
            "kind": "feature",
            "description": (
                "Allow an eligible customer exemption to be applied when invoice tax is "
                "calculated.\n\n"
                "Acceptance criteria:\n"
                "- Require a valid exemption status and jurisdiction.\n"
                "- Exempt line items have zero tax while taxable lines keep their rate.\n"
                "- Include the exemption reference in the invoice calculation result.\n\n"
                "Open question: Which exemption statuses qualify?"
            ),
            "html_url": "https://dev.azure.example.test/workitems/ADO-204",
        },
        {
            "key": "ADO-205",
            "summary": "List overdue invoices by customer and due date",
            "kind": "feature",
            "description": (
                "Add a report helper that returns unpaid invoices whose due date is before a "
                "supplied date.\n\n"
                "Acceptance criteria:\n"
                "- Exclude paid and void invoices.\n"
                "- Sort results by due date, then invoice number.\n"
                "- Include customer ID, invoice number, due date, and balance in cents.\n\n"
                "Open question: How should invoices without a due date be handled?"
            ),
            "html_url": "https://dev.azure.example.test/workitems/ADO-205",
        },
        {
            "key": "ADO-206",
            "summary": "Invoice VAT uses the previous billing address",
            "kind": "bug",
            "description": (
                "Repro: update a customer's country, then generate an invoice. VAT is calculated "
                "with the old country's rate. Expected: use the address saved for the invoice "
                "being generated.\n\n"
                "Open question: Which address applies to a backdated invoice?"
            ),
            "html_url": "https://dev.azure.example.test/workitems/ADO-206",
        },
        {
            "key": "ADO-207",
            "summary": "Discount rounding makes invoice totals differ by one cent",
            "kind": "bug",
            "description": (
                "Repro: apply a percentage discount to several line items with fractional-cent "
                "results. The displayed total differs from the sum of the rounded lines. "
                "Expected: apply one documented rounding rule consistently.\n\n"
                "Open question: Should rounding use half-up or half-even?"
            ),
            "html_url": "https://dev.azure.example.test/workitems/ADO-207",
        },
        {
            "key": "ADO-208",
            "summary": "Cancelled subscriptions still receive renewal invoices",
            "kind": "bug",
            "description": (
                "Repro: cancel a subscription before its renewal date and run invoice "
                "generation. A renewal invoice is still created. Expected: cancellation effective "
                "before the cycle boundary prevents renewal billing.\n\n"
                "Open question: What if cancellation takes effect at the cycle boundary?"
            ),
            "html_url": "https://dev.azure.example.test/workitems/ADO-208",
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
                "- Return the validated amount in cents without modifying the charge result.\n\n"
                "Open question: How should currencies with non-cent units be handled?"
            ),
            "html_url": "https://github.example.test/issues/301",
        },
        {
            "key": "GH-302",
            "summary": "Charge accepts fractional cents",
            "kind": "bug",
            "description": (
                "Fractional cents pass validation. Open question: Should 1.00 be accepted?"
            ),
            "html_url": "https://github.example.test/issues/302",
        },
        {
            "key": "GH-303",
            "summary": "Attach safe metadata to charge results",
            "kind": "feature",
            "description": (
                "Allow callers to attach reconciliation metadata to a charge without changing "
                "payment processing.\n\n"
                "Acceptance criteria:\n"
                "- Accept a mapping of string keys and values.\n"
                "- Return the metadata with the charge result.\n"
                "- Reject keys or values above the documented length limit.\n\n"
                "Open question: What should the maximum key and value lengths be?"
            ),
            "html_url": "https://github.example.test/issues/303",
        },
        {
            "key": "GH-304",
            "summary": "Expose payment attempt history for a charge",
            "kind": "feature",
            "description": (
                "Add a read-only helper that lists attempts made for one charge.\n\n"
                "Acceptance criteria:\n"
                "- Return attempts in creation order with status and timestamp.\n"
                "- Do not include payment credentials or full card details.\n"
                "- Return an empty list when no attempts exist.\n\n"
                "Open question: Should pending attempts appear in the history?"
            ),
            "html_url": "https://github.example.test/issues/304",
        },
        {
            "key": "GH-305",
            "summary": "Support full refunds through the partial refund helper",
            "kind": "feature",
            "description": (
                "Extend the refund helper so a caller can request a full refund using the same "
                "validated amount interface.\n\n"
                "Acceptance criteria:\n"
                "- Accept an amount equal to the captured charge total.\n"
                "- Reject a second refund that exceeds the remaining refundable balance.\n"
                "- Preserve the existing partial-refund behavior.\n\n"
                "Open question: How should concurrent refund requests be resolved?"
            ),
            "html_url": "https://github.example.test/issues/305",
        },
        {
            "key": "GH-306",
            "summary": "Declined charges are returned with a successful status",
            "kind": "bug",
            "description": (
                "Repro: charge a payment method configured to decline. The result has a success "
                "status despite containing a decline reason. Expected: return the established "
                "declined status and keep the decline reason.\n\n"
                "Open question: Should declined attempts appear in retry history?"
            ),
            "html_url": "https://github.example.test/issues/306",
        },
        {
            "key": "GH-307",
            "summary": "Refund is accepted after a charge has been voided",
            "kind": "bug",
            "description": (
                "Repro: void a captured charge, then request a refund for it. The refund helper "
                "accepts the request. Expected: reject refunds for voided charges without "
                "changing their state.\n\n"
                "Open question: Should all void reasons use the same rejection?"
            ),
            "html_url": "https://github.example.test/issues/307",
        },
        {
            "key": "GH-308",
            "summary": "Idempotency keys collide between different customers",
            "kind": "bug",
            "description": (
                "Repro: two customers submit distinct charges with the same idempotency key. "
                "The second customer receives the first customer's result. Expected: scope key "
                "lookups to the customer as well as the request key.\n\n"
                "Open question: How should requests without a customer be scoped?"
            ),
            "html_url": "https://github.example.test/issues/308",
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
                "- Empty results produce a header-only file.\n\n"
                "Open question: Should invoice numbers with leading zeros stay text?"
            ),
            "html_url": "https://planning.example.test/issues/PLN-1",
        },
        {
            "key": "PLN-2",
            "summary": "Replayed payment events are handled twice",
            "kind": "bug",
            "description": (
                "Replayed events can run twice. Open question: Which fields define a replay?"
            ),
            "html_url": "https://planning.example.test/issues/PLN-2",
        },
        {
            "key": "PLN-3",
            "summary": "Export invoice due dates in the account timezone",
            "kind": "feature",
            "description": (
                "Include due dates in the invoice CSV using the billing account's configured "
                "timezone.\n\n"
                "Acceptance criteria:\n"
                "- Keep the existing CSV header and add `due_date` as the final column.\n"
                "- Format dates consistently as ISO 8601.\n"
                "- Leave the due date empty when an invoice has none.\n\n"
                "Open question: How should ambiguous local times be represented?"
            ),
            "html_url": "https://planning.example.test/issues/PLN-3",
        },
        {
            "key": "PLN-4",
            "summary": "Group overdue balances into aging buckets",
            "kind": "feature",
            "description": (
                "Add a helper that groups unpaid invoice balances by days past due.\n\n"
                "Acceptance criteria:\n"
                "- Return current, 1-30, 31-60, and over-60-day buckets.\n"
                "- Exclude paid and void invoices.\n"
                "- Report each bucket total in integer cents.\n\n"
                "Open question: How should mixed-currency balances be grouped?"
            ),
            "html_url": "https://planning.example.test/issues/PLN-4",
        },
        {
            "key": "PLN-5",
            "summary": "Filter invoice exports by issue date",
            "kind": "feature",
            "description": (
                "Allow the CSV export helper to include invoices within an optional inclusive "
                "date range.\n\n"
                "Acceptance criteria:\n"
                "- Accept either date bound independently.\n"
                "- Include invoices on both boundary dates.\n"
                "- Preserve the current output order when no filter is supplied.\n\n"
                "Open question: Which timezone defines the issue date?"
            ),
            "html_url": "https://planning.example.test/issues/PLN-5",
        },
        {
            "key": "PLN-6",
            "summary": "Draft invoices are included in finalized totals",
            "kind": "bug",
            "description": (
                "Repro: calculate a customer balance with one draft invoice and one finalized "
                "invoice. The draft amount is included in the total. Expected: only finalized, "
                "unpaid invoices contribute to the reported balance.\n\n"
                "Open question: Should finalized void invoices be excluded too?"
            ),
            "html_url": "https://planning.example.test/issues/PLN-6",
        },
        {
            "key": "PLN-7",
            "summary": "Duplicate invoice numbers are accepted for one customer",
            "kind": "bug",
            "description": (
                "Repro: create two invoices for the same customer with the same invoice number. "
                "Both are accepted. Expected: reject the duplicate while allowing different "
                "customers to use independent number sequences.\n\n"
                "Open question: Are invoice numbers case-sensitive?"
            ),
            "html_url": "https://planning.example.test/issues/PLN-7",
        },
        {
            "key": "PLN-8",
            "summary": "CSV export corrupts descriptions containing quotes",
            "kind": "bug",
            "description": (
                "Repro: export an invoice number containing a quote or comma. The generated row "
                "does not parse back into the original value. Expected: escape fields according "
                "to CSV rules while preserving their content.\n\n"
                "Open question: Should newlines be preserved inside quoted fields?"
            ),
            "html_url": "https://planning.example.test/issues/PLN-8",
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
