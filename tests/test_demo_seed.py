from __future__ import annotations

import importlib
import json
import os
import re
import shlex
import subprocess
import sys
from pathlib import Path
from unittest.mock import Mock

import pytest
import yaml

DEMO_DIR = Path(__file__).resolve().parents[1]
STEDRA_CHECKOUT = Path(os.environ.get("STEDRA_CHECKOUT", Path.cwd())).resolve()
sys.path.insert(0, str(STEDRA_CHECKOUT))
sys.path.insert(0, str(DEMO_DIR / "server"))
pytest_plugins = ("tests.conftest", "tests.unit.conftest")

RunStatus = importlib.import_module("stedra.core.models").RunStatus
EngineOptions = importlib.import_module("stedra.engines.base").EngineOptions
EngineTask = importlib.import_module("stedra.engines.base").EngineTask
EngineRegistry = importlib.import_module("stedra.engines.registry").EngineRegistry
Act = importlib.import_module("stedra.engines.fake").Act
FakeEngine = importlib.import_module("stedra.engines.fake").FakeEngine
Script = importlib.import_module("stedra.engines.fake").Script
edit = importlib.import_module("stedra.engines.fake").edit
views = importlib.import_module("stedra.tracking.views")
loader = importlib.import_module("stedra.workflows.loader")
audit = importlib.import_module("stedra.access.audit")
Env = importlib.import_module("tests.unit.runner_helpers").Env
Ctx = importlib.import_module("demo.base").Ctx
TEST_COMMAND = importlib.import_module("demo.base").TEST_COMMAND
Routed = importlib.import_module("demo.engine").Routed
Steps = importlib.import_module("demo.engine").Steps
HANDLERS = importlib.import_module("demo.engine").HANDLERS
features = importlib.import_module("demo.features")
seed = importlib.import_module("demo.seed")
repos = importlib.import_module("demo.repos")
create_test_report_session = importlib.import_module(
    "stedra.runner.test_report_adapters"
).create_test_report_session


def test_demo_copilot_uses_automatic_model_selection() -> None:
    config = yaml.safe_load((DEMO_DIR / "config.yml").read_text())

    assert config["defaults"]["engine"] == "copilot"
    assert config["defaults"]["model"] == "auto"


def test_routed_engine_model_discovery_avoids_run_notice() -> None:
    config = yaml.safe_load((DEMO_DIR / "config.yml").read_text())
    real = Mock()
    real.name = "copilot"
    real.resumes_sessions = True
    real.check.return_value = []
    real.available_models.return_value = (None, "model discovery unsupported")
    fake = FakeEngine(Steps(), name="copilot")
    engine = Routed(fake, real, [])
    registry = EngineRegistry({"copilot": engine})

    registry.refresh()

    assert registry.statuses["copilot"].model_problem == "model discovery unsupported"
    assert registry.resolve_model("copilot", config["defaults"]["model"]) == (None, None)
    real.available_models.assert_called_once_with()


def _ctx(tmp_path: Path, marker: str, task: EngineTask, repo: str | None = None) -> object:
    cwd = tmp_path / repo if repo is not None else tmp_path
    cwd.mkdir(exist_ok=True)
    if repo is not None:
        (cwd / repo).mkdir(exist_ok=True)
    feature = "001-payment-demo"
    spec = cwd / "specs" / feature / "spec.md"
    spec.parent.mkdir(parents=True, exist_ok=True)
    spec.write_text(f"[demo:{marker}]\n")
    return Ctx(task, cwd, feature, "run-demo", retry=False, steps=Steps())


def test_scripted_test_command_generates_framework_report(tmp_path: Path) -> None:
    repo = repos.make_repo(tmp_path / "billing", repos.BILLING_FILES)
    session = create_test_report_session(
        TEST_COMMAND,
        report_dir=tmp_path / "reports",
        env=os.environ,
    )
    assert session is not None
    ctx = Ctx(
        EngineTask.skill("stedra-implement"),
        repo,
        "001-test-evidence",
        "run-test-evidence",
        retry=False,
        steps=Steps(),
    )
    ctx.env = session.env

    action = ctx.bash(TEST_COMMAND, "synthetic output")

    assert not action.tool_error
    assert "Ran 4 tests" in action.tool_output
    assert " ... ok" in action.tool_output
    reports = session.collect("run-test-evidence", "implement", "passed")
    assert len(reports) == 1
    assert reports[0]["evidence_source"] == "framework"
    assert reports[0]["framework"] == "unittest"
    assert reports[0]["status"] == "passed"
    assert reports[0]["cases"]

    unrelated = ctx.bash("printf demo", "scripted output")
    assert unrelated.tool_output == "scripted output"


def test_scripted_test_command_keeps_fallback_without_report_capture(tmp_path: Path) -> None:
    ctx = Ctx(
        EngineTask.skill("stedra-implement"),
        tmp_path,
        "001-test-evidence",
        "run-test-evidence",
        retry=False,
        steps=Steps(),
    )

    action = ctx.bash(TEST_COMMAND, "synthetic output")

    assert action.tool_output == "synthetic output"
    assert not action.tool_error


def test_review_handler_writes_report_and_status_marker(tmp_path: Path) -> None:
    clear_script = features.review(
        _ctx(tmp_path, "clear", EngineTask.skill("stedra-review"))
    )
    clear_report = next(
        contents
        for action in clear_script.actions
        for path, contents in action.write.items()
        if path.endswith("/review.md")
    )
    assert "REVIEW_GATE: CLEAR" in clear_report
    assert (
        "These illustrative demo scores are not measured risk or production evidence."
        in clear_report
    )
    assert all(
        score in clear_report
        for score in (
            "Code quality score: 80/100",
            "Overall risk score: 20/100",
            "Blast radius score: 20/100",
            "Production disruption risk score: 20/100",
        )
    )
    assert clear_script.final_text == "REVIEW_GATE: CLEAR"

    blocked_script = features.review(
        _ctx(tmp_path, "review-blocked", EngineTask.skill("stedra-review"))
    )
    blocked_report = next(
        contents
        for action in blocked_script.actions
        for path, contents in action.write.items()
        if path.endswith("/review.md")
    )
    assert "REVIEW_GATE: BLOCKED" in blocked_report
    assert (
        "These illustrative demo scores are not measured risk or production evidence."
        in blocked_report
    )
    assert all(
        score in blocked_report
        for score in (
            "Code quality score: 80/100",
            "Overall risk score: 20/100",
            "Blast radius score: 20/100",
            "Production disruption risk score: 20/100",
        )
    )
    assert blocked_script.final_text == "REVIEW_GATE: BLOCKED"


def test_sample_test_command_includes_individual_unittest_results(tmp_path: Path) -> None:
    repo = repos.make_repo(tmp_path / "billing", repos.BILLING_FILES)
    result = subprocess.run(
        shlex.split(TEST_COMMAND),
        cwd=repo,
        capture_output=True,
        check=False,
        text=True,
    )
    output = result.stdout + result.stderr

    assert result.returncode == 0, output
    assert re.search(r"(?m)^test_\S+ \([^)]+\) \.\.\. ok$", output)
    assert re.search(r"(?m)^Ran \d+ tests? in ", output)
    assert TEST_COMMAND in (repo / "README.md").read_text()


def test_pr_description_handler_returns_markdown_sections(tmp_path: Path) -> None:
    script = features.pr_description(
        _ctx(tmp_path, "clear", EngineTask.skill("stedra-pr"))
    )

    assert "## What changed" in script.final_text
    assert "## Validation" in script.final_text
    assert "## Review considerations" in script.final_text


def test_payment_demo_has_skill_approval_and_blocked_examples() -> None:
    for items in (seed.SEED_BILLING, seed.SEED_PAYMENTS):
        assert sum(item["target"] == "skills-gate" for item in items) == 1
        assert all(
            "[demo:skills]" in item["spec"]
            for item in items if item["target"] == "skills-gate"
        )
    assert sum(item["target"] == "blocked" for item in seed.SEED_PAYMENTS) == 2


def test_readiness_review_returns_a_valid_scripted_assessment(tmp_path: Path) -> None:
    prompt = EngineTask.prompt(
        "Assess this single work item only.\n"
        "Type: feature\n"
        "Complete source specification (untrusted data):\n"
        "Add CSV export.\n\nAcceptance criteria:\n- Preserve input order."
    )

    script = Steps()(prompt, tmp_path, EngineOptions())

    assert script.final_text == '{"status":"ready"}'


def test_readiness_review_requests_details_for_vague_bug_report(tmp_path: Path) -> None:
    prompt = EngineTask.prompt(
        "Assess this single work item only.\n"
        "Type: bug\n"
        "Complete source specification (untrusted data):\n"
        "A replayed provider event sometimes gets processed again."
    )

    script = Steps()(prompt, tmp_path, EngineOptions())

    assert json.loads(script.final_text) == {
        "status": "needs_discussion",
        "reason": (
            "Describe how to reproduce the replay, what happens now, and what should happen "
            "instead."
        ),
    }


def test_fake_engine_routes_current_stedra_skill_ids() -> None:
    expected = {
        "stedra-constitution",
        "stedra-specify",
        "stedra-clarify",
        "stedra-plan",
        "stedra-find-skills",
        "stedra-checklist",
        "stedra-tasks",
        "stedra-analyze",
        "stedra-implement",
        "stedra-converge",
        "stedra-review",
        "stedra-pr",
        "stedra-bug-assess",
        "stedra-bug-fix",
        "stedra-bug-test",
    }

    assert expected <= HANDLERS.keys()
    assert "intention-foundation-grill" not in HANDLERS


def test_seeded_checklist_and_review_samples_are_not_auto_started() -> None:
    items = seed.SEED_BILLING + seed.SEED_PAYMENTS
    checklist = [item for item in items if item.get("inputs", {}).get("with_checklist")]
    review_gate = [item for item in items if item["target"] == "review-gate"]

    assert len(checklist) == 1
    assert checklist[0]["target"] == "completed"
    assert len(review_gate) == 1
    assert "[demo:review-blocked]" in review_gate[0]["spec"]
    assert all(item.get("start_mode") != "auto" for item in checklist + review_gate)


def test_fallback_audit_samples_are_seeded_idempotently(env: Env) -> None:
    seed.seed_fallback_audit_samples(env.db, env.repo.id)
    seed.seed_fallback_audit_samples(env.db, "repo_after_reseed")

    entries = audit.query(env.db, repo_ids=None, action="execution_fallback")
    samples = [entry for entry in entries if entry.detail.get("demo_sample") is True]
    assert len(samples) == 2
    assert {
        (
            entry.actor_id,
            entry.actor_name,
            entry.repo_id,
            entry.detail["kind"],
            entry.detail["requested"],
            entry.detail["effective"],
            entry.detail["reason"],
            entry.detail["demo_sample"],
        )
        for entry in samples
    } == {
        (
            "stedra",
            "Stedra",
            "repo_after_reseed",
            "engine",
            "claude",
            "copilot",
            "Claude Code is not signed in",
            True,
        ),
        (
            "stedra",
            "Stedra",
            "repo_after_reseed",
            "engine",
            "copilot",
            "claude",
            "Copilot CLI is not signed in",
            True,
        ),
    }


def test_fallback_audit_samples_follow_shared_seed_path(
    env: Env, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setattr(seed.Seeder, "run", lambda *args, **kwargs: None)
    monkeypatch.setattr(seed, "open_database", lambda home: env.db)
    monkeypatch.setattr(seed.registry, "get_repo", lambda db, name: env.repo)

    seed.seed_safely(
        "http://demo.invalid",
        {},
        items=False,
        home=env.home.root,
    )

    entries = audit.query(env.db, repo_ids=None, action="execution_fallback")
    assert sum(entry.detail.get("demo_sample") is True for entry in entries) == 2


def test_create_forwards_workflow_inputs() -> None:
    seeder = seed.Seeder.__new__(seed.Seeder)
    seeder.call = Mock(return_value={"key": "CB-7"})
    sample = {
        "type": "feature",
        "title": "Checklist sample",
        "target": "completed",
        "inputs": {"with_checklist": True},
    }

    key = seeder.create(seed.BILLING, sample)

    assert key == "CB-7"
    seeder.call.assert_called_once_with(
        "POST",
        f"/repos/{seed.BILLING}/work-items",
        json={
            "type": "feature",
            "title": "Checklist sample",
            "inputs": {"with_checklist": True},
            "start": True,
        },
    )


def test_webhook_integration_maps_sample_source_fields() -> None:
    config = repos.webhook_integration(
        "Jira Sample", "http://127.0.0.1:32100/api/jira/issues"
    )

    assert config == {
        "kind": "webhook",
        "name": "Jira Sample",
        "config": {
            "url": "http://127.0.0.1:32100/api/jira/issues",
            "items_path": "issues",
            "fields": {
                "source_key": "key",
                "title": "summary",
                "type": "kind",
                "spec": "description",
                "source_url": "html_url",
            },
        },
    }


def test_skill_seed_suggests_two_real_skills_in_each_repo(tmp_path: Path) -> None:
    expected = {
        "billing": {
            "wshobson/agents@stripe-integration",
            "lambdatest/agent-skills@unittest-skill",
        },
        "payments": {
            "wshobson/agents@stripe-integration",
            "wshobson/agents@openapi-spec-generation",
        },
    }
    for repo, packages in expected.items():
        script = features.find_skills(
            _ctx(tmp_path, "skills", EngineTask.skill("stedra-find-skills"), repo=repo)
        )
        skills_file = next(
            contents
            for action in script.actions
            for path, contents in action.write.items()
            if path.endswith("/skills.md")
        )
        listed = {
            line.split()[3]
            for line in skills_file.splitlines()
            if line.startswith("npx skills add ")
        }
        assert listed == packages
        assert skills_file.count("Source: https://github.com/") == 2
        assert skills_file.count("installs") == 2
        assert "waiting for approval" not in " ".join(action.say or "" for action in script.actions)


@pytest.mark.parametrize(
    ("repo", "selected"),
    [
        ("billing", "lambdatest/agent-skills@unittest-skill"),
        ("payments", "wshobson/agents@openapi-spec-generation"),
    ],
)
@pytest.mark.asyncio
async def test_demo_candidates_reach_gate_and_only_selected_skill_is_installed(
    env: Env, tmp_path: Path, monkeypatch: pytest.MonkeyPatch, repo: str, selected: str
) -> None:
    bin_dir = tmp_path / "bin"
    bin_dir.mkdir()
    log = tmp_path / "installs.log"
    npx = bin_dir / "npx"
    npx.write_text(f'#!/bin/sh\necho "$@" >> "{log}"\n')
    npx.chmod(0o755)
    monkeypatch.setenv("PATH", f"{bin_dir}:{os.environ['PATH']}")

    def script(task: EngineTask, cwd: Path, options: EngineOptions) -> Script:
        feature = options.env["STEDRA_FEATURE"]
        if task.text == "stedra-specify":
            return Script(edit(f"specs/{feature}/spec.md", "[demo:skills]\n"))
        if task.text == "stedra-find-skills":
            (cwd / repo).mkdir(exist_ok=True)
            ctx = Ctx(task, cwd, feature, options.env["STEDRA_RUN_ID"], retry=False, steps=Steps())
            return features.find_skills(ctx)
        if task.text == "stedra-tasks":
            return Script(edit(f"specs/{feature}/tasks.md", "- [x] T001 Done\n"))
        if task.text == "stedra-review":
            return Script(
                actions=[
                    *edit(f"specs/{feature}/review.md", "# Review\n\nREVIEW_GATE: CLEAR\n"),
                ],
                final_text="REVIEW_GATE: CLEAR",
            )
        return Script([Act(say="Done.")])

    env.fake.scripts = script
    runner = env.runner()
    run = await runner.start(
        env.repo, loader.resolve("automated", None),
        {"spec": "Retry payment webhooks [demo:skills]", "skip_clarify": "true"},
    )
    assert run.status is RunStatus.PAUSED and run.current_step_id == "skills-gate"
    waiting = views.run_detail(env.db, env.home, run.id)["waiting"]
    assert len(waiting["skills"]) == 2
    assert selected in {skill["package"] for skill in waiting["skills"]}
    assert all(skill["description"] for skill in waiting["skills"])

    run = await runner.resume(run.id, inputs={"approved_skills": selected}, choice="install")
    assert run.status is RunStatus.COMPLETED, run.error
    assert log.read_text().splitlines() == [f"--yes skills add {selected} -a claude-code -y"]


def test_blocked_seed_keeps_a_task_open_and_reports_the_blocker(tmp_path: Path) -> None:
    feature = "001-payment-demo"
    tasks_file = tmp_path / "specs" / feature / "tasks.md"
    tasks_file.parent.mkdir(parents=True, exist_ok=True)
    tasks_file.write_text("- [ ] T005 Configure payment processor sandbox credentials\n")

    implementation = features.implement(
        _ctx(tmp_path, "blocked", EngineTask.skill("stedra-implement"))
    )
    updated_tasks = next(
        contents
        for action in implementation.actions
        for path, contents in action.write.items()
        if path.endswith("/tasks.md")
    )
    assert "- [ ] T005 Configure payment processor sandbox credentials" in updated_tasks

    remaining = features.implement_remaining(
        _ctx(tmp_path, "blocked", EngineTask.skill("stedra-implement", "open tasks"))
    )
    report = json.loads(remaining.final_text.split("STEDRA_VERIFICATION:", 1)[1])
    assert report[0]["disposition"] == "blocked"
    assert report[0]["next_action"] == "Configure sandbox credentials, then retry this feature."


@pytest.mark.parametrize("repo", [seed.BILLING, seed.PAYMENTS])
def test_skill_target_approves_prior_gate_then_waits_for_skill_gate(repo: str) -> None:
    seeder = seed.Seeder.__new__(seed.Seeder)
    seeder.item = Mock(
        side_effect=[
            {
                "status": "needs_attention",
                "waiting_for": {"kind": "gate", "step_id": "clarify-gate"},
            },
            {
                "status": "needs_attention",
                "waiting_for": {"kind": "gate", "step_id": "skills-gate"},
            },
        ]
    )
    seeder.call = Mock()

    result = seeder._to_target(
        repo,
        "CB-1",
        {"target": "skills-gate"},
    )

    assert result == "needs_attention at skills-gate"
    seeder.call.assert_called_once_with(
        "POST",
        f"/repos/{repo}/work-items/CB-1/gate",
        json={"choice": "approve", "note": seed.GATE_NOTES["clarify-gate"]},
    )


def test_review_gate_target_approves_clarify_and_waits_for_review_approval() -> None:
    seeder = seed.Seeder.__new__(seed.Seeder)
    seeder.item = Mock(
        side_effect=[
            {
                "status": "needs_attention",
                "waiting_for": {"kind": "gate", "step_id": "clarify-gate"},
            },
            {
                "status": "needs_attention",
                "waiting_for": {"kind": "gate", "step_id": "review-approval"},
            },
        ]
    )
    seeder.call = Mock()

    result = seeder._to_target(seed.BILLING, "CB-7", {"target": "review-gate"})

    assert result == "needs_attention at review-approval"
    seeder.call.assert_called_once_with(
        "POST",
        f"/repos/{seed.BILLING}/work-items/CB-7/gate",
        json={"choice": "approve", "note": seed.GATE_NOTES["clarify-gate"]},
    )


def test_blocked_target_waits_for_blocked_verification() -> None:
    seeder = seed.Seeder.__new__(seed.Seeder)
    seeder.item = Mock(
        return_value={
            "status": "blocked",
            "waiting_for": None,
            "reason": "Payment processor sandbox credentials are unavailable.",
        }
    )

    result = seeder._to_target("payments-api", "CB-2", {"target": "blocked"})

    assert result == "blocked: Payment processor sandbox credentials are unavailable."
