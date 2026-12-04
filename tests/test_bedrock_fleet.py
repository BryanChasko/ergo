from __future__ import annotations

import json
from pathlib import Path
from types import SimpleNamespace

import pytest

from ergo_lab import bedrock, fleet


def test_parse_reply_ignores_reasoning_and_prices_tokens():
    payload = {
        "output": {
            "message": {
                "content": [
                    {"reasoningContent": {"redactedContent": "not stored"}},
                    {"text": "Hello! How can I help you today?"},
                ]
            }
        },
        "stopReason": "end_turn",
        "usage": {"inputTokens": 68, "outputTokens": 67, "totalTokens": 135},
        "metrics": {"latencyMs": 841},
    }
    reply = bedrock.parse_reply(payload, seconds=0.841)
    assert reply.text == "Hello! How can I help you today?"
    assert reply.stop_reason == "end_turn"
    assert bedrock.cost_usd(reply.usage) == pytest.approx(0.0002959)


def test_invoke_names_profile_region_and_max_tokens():
    calls = []

    def runner(command, **kwargs):
        raw_request = command[command.index("--cli-input-json") + 1]
        request = json.loads(Path(raw_request[7:]).read_text())
        calls.append((command, kwargs, request))
        payload = {
            "output": {"message": {"content": [{"text": "ok"}]}},
            "usage": {"inputTokens": 1, "outputTokens": 1, "totalTokens": 2},
        }
        return SimpleNamespace(returncode=0, stdout=json.dumps(payload), stderr="")

    reply = bedrock.invoke(
        "hello friend",
        profile="jitsi-video-hosting",
        region="us-west-2",
        metadata={"task": "smoke"},
        runner=runner,
    )
    command, kwargs, request = calls[0]
    assert command[command.index("--cli-input-json") + 1].startswith("file://")
    assert command[command.index("--profile") + 1] == "jitsi-video-hosting"
    assert command[command.index("--region") + 1] == "us-west-2"
    assert request["inferenceConfig"]["maxTokens"] == 1024
    assert request["requestMetadata"] == {"task": "smoke"}
    assert kwargs == {"capture_output": True, "text": True, "check": False}
    assert reply.text == "ok"


def test_retryable_errors_are_limited_to_transient_failures():
    assert bedrock.retryable_stderr("ThrottlingException: slow down")
    assert bedrock.retryable_stderr("ServiceUnavailableException")
    assert not bedrock.retryable_stderr("AccessDeniedException")
    assert not bedrock.retryable_stderr("ValidationException")


def test_fleet_runs_parallel_tasks_and_audits_results(tmp_path):
    tasks = [{"id": "hello", "prompt": "hello"}, {"id": "friend", "prompt": "friend"}]

    def fake_invoke(prompt, **kwargs):
        return bedrock.Reply(
            text=f"answer for {prompt}",
            usage={"inputTokens": 10, "outputTokens": 5, "totalTokens": 15},
            metrics={"latencyMs": 1},
            stop_reason="end_turn",
            seconds=0.001,
        )

    report = fleet.run_fleet(
        tasks,
        out_dir=tmp_path,
        workers=2,
        profile="jitsi-video-hosting",
        region="us-west-2",
        model=bedrock.DEFAULT_MODEL,
        max_tokens=1024,
        max_total_tokens=1000,
        invoke=fake_invoke,
        sleep=lambda _: None,
    )
    assert report["ok"] is True
    assert report["tokens_used"] == 30
    assert json.loads((tmp_path / "out" / "hello.json").read_text())["text"] == "answer for hello"
    assert json.loads((tmp_path / "out" / "friend.json").read_text())["text"] == "answer for friend"
    assert (tmp_path / "api_usage" / "hello.jsonl").exists()
    assert (tmp_path / "api_usage" / "friend.jsonl").exists()


def test_fleet_retries_empty_replies_and_records_each_attempt(tmp_path):
    tasks = [{"id": "hello", "prompt": "hello"}]
    replies = [
        bedrock.Reply("", {"totalTokens": 2}, {}, "end_turn", 0.1),
        bedrock.Reply("usable", {"totalTokens": 3}, {}, "end_turn", 0.1),
    ]

    def fake_invoke(prompt, **kwargs):
        return replies.pop(0)

    report = fleet.run_fleet(
        tasks,
        out_dir=tmp_path,
        workers=1,
        profile="jitsi-video-hosting",
        region="us-west-2",
        model=bedrock.DEFAULT_MODEL,
        max_tokens=1024,
        max_total_tokens=1000,
        invoke=fake_invoke,
        sleep=lambda _: None,
    )
    assert report["ok"] is True
    usage = (tmp_path / "api_usage" / "hello.jsonl").read_text().splitlines()
    assert [json.loads(line)["reply_ok"] for line in usage] == [False, True]


def test_cache_tokens_use_cache_rates():
    usage = {
        "inputTokens": 4,
        "outputTokens": 100,
        "cacheReadInputTokens": 1000,
        "cacheWriteInputTokens": 1000,
    }
    assert bedrock.cost_usd(usage) == pytest.approx(0.0017424)


def test_truncated_output_stops_without_retry(tmp_path):
    calls = []

    def fake_invoke(prompt, **kwargs):
        calls.append(prompt)
        return bedrock.Reply(
            '{"partial":',
            {"inputTokens": 10, "outputTokens": 16384, "totalTokens": 16394},
            {},
            "max_tokens",
            0.1,
        )

    with pytest.raises(fleet.OutputTruncated, match="increase --max-tokens"):
        fleet.run_task(
            {"id": "hello", "prompt": "hello"},
            out_dir=tmp_path,
            profile="jitsi-video-hosting",
            region="us-west-2",
            model=bedrock.DEFAULT_MODEL,
            max_tokens=16384,
            budget=fleet.Budget(100000),
            invoke=fake_invoke,
            sleep=lambda _: None,
        )
    assert calls == ["hello"]
    assert not (tmp_path / "out" / "hello.json").exists()


def test_budget_stops_before_the_next_call(tmp_path):
    tasks = [{"id": "hello", "prompt": "hello"}, {"id": "friend", "prompt": "friend"}]
    budget = fleet.Budget(10)
    budget.add({"totalTokens": 10})
    with pytest.raises(fleet.BudgetExceeded):
        fleet.run_task(
            tasks[0],
            out_dir=tmp_path,
            profile="jitsi-video-hosting",
            region="us-west-2",
            model=bedrock.DEFAULT_MODEL,
            max_tokens=1024,
            budget=budget,
        )


def test_load_tasks_rejects_duplicate_and_unsafe_ids(tmp_path):
    path = tmp_path / "tasks.jsonl"
    path.write_text('{"id":"../bad","prompt":"x"}\n')
    with pytest.raises(ValueError, match="unsafe"):
        fleet.load_tasks(path)
    path.write_text('{"id":"same","prompt":"x"}\n{"id":"same","prompt":"y"}\n')
    with pytest.raises(ValueError, match="duplicate"):
        fleet.load_tasks(path)
