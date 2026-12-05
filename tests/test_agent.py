from __future__ import annotations

import json
from pathlib import Path
from types import SimpleNamespace

import pytest

from ergo_lab import agent, bedrock, fleet


def test_invoke_messages_sends_tool_config_and_preserves_tool_use():
    calls = []

    def runner(command, **kwargs):
        raw_request = command[command.index("--cli-input-json") + 1]
        request = json.loads(Path(raw_request[7:]).read_text())
        calls.append((command, kwargs, request))
        payload = {
            "output": {
                "message": {
                    "role": "assistant",
                    "content": [
                        {
                            "toolUse": {
                                "toolUseId": "call_1",
                                "name": "read_file",
                                "input": {"path": "scripts/blender/sign_keys.py"},
                            }
                        }
                    ],
                }
            },
            "stopReason": "tool_use",
            "usage": {"inputTokens": 10, "outputTokens": 5, "totalTokens": 15},
        }
        return SimpleNamespace(returncode=0, stdout=json.dumps(payload), stderr="")

    messages = [{"role": "user", "content": [{"text": "inspect the sign"}]}]
    reply = bedrock.invoke_messages(
        messages,
        profile="jitsi-video-hosting",
        region="us-west-2",
        tools=agent.TOOL_CONFIG,
        runner=runner,
    )
    command, _kwargs, request = calls[0]
    assert command[command.index("--cli-input-json") + 1].startswith("file://")
    assert request["messages"] == messages
    assert request["toolConfig"]["tools"][0]["toolSpec"]["name"] == "list_files"
    assert reply.text == ""
    assert reply.stop_reason == "tool_use"
    assert reply.message["content"][0]["toolUse"]["toolUseId"] == "call_1"


def make_tools(tmp_path, runner=None):
    root = tmp_path / "signs"
    (root / "scripts/blender").mkdir(parents=True)
    (root / "scripts/reference").mkdir(parents=True)
    (root / "data/reference").mkdir(parents=True)
    (root / "tests").mkdir()
    (root / ".ergo").mkdir()
    (root / ".ergo/ref.json").write_text('{"sign": "friend"}\n')
    (root / ".ergo/reference-map.json").write_text(
        json.dumps({"signs": {"friend": {"tokens": [{"id": "token"}]}}})
    )
    (root / "data/reference/asllvd-map.json").write_text('{"signs": {}}\n')
    (root / "scripts/blender/render_host_shots.py").write_text(
        "SIGNS = {\n"
        '    "hello": {"hand": "b", "sh": (0.1, 0.2, 0.3), '
        '"el": (0.4, 0.5, 0.6), "wr": (0.7, 0.8, 0.9)},\n'
        "}\n"
        "SIGNS_END = {\n"
        '    "hello": {"sh": (1.1, 1.2, 1.3), "el": (1.4, 1.5, 1.6), '
        '"wr": (1.7, 1.8, 1.9)},\n'
        "}\n"
    )
    (root / "scripts/blender/sign_keys.py").write_text(
        "SIGN_LAYOUT = {\n"
        '    "hello": {"start": 8, "start_hold": 12, "end": 16, '
        '"end_hold": 20, "rest": 36},\n'
        "}\n"
        "SIGN_KEYS = {\n}\n"
    )
    return agent.SignTools(
        root=root,
        sign="friend",
        out_dir=tmp_path / "out",
        remote_runner=tmp_path / "remote.sh",
        rig_dir=tmp_path / "rigs",
        state_dir=tmp_path / "state",
        bwrap=tmp_path / "bwrap",
        runner=runner,
    )


def test_sign_tools_add_two_handed_row_layout_and_reference_map(tmp_path):
    tools = make_tools(tmp_path)
    message = tools.add_sign_row("hello", "X", "X")
    assert "added friend" in message
    source = (tools.root / "scripts/blender/render_host_shots.py").read_text()
    assert '"friend": {"hand": "X"' in source
    assert source.count('"lhand": "X"') == 2
    compile(source, "render_host_shots.py", "exec")
    assert agent.table_row(source, "SIGNS", "friend") is not None
    assert agent.table_row(source, "SIGNS_END", "friend") is not None

    layout = tools.set_layout(start=8, start_hold=12, end=20, end_hold=24, rest=36)
    assert "rest" in layout
    keys = (tools.root / "scripts/blender/sign_keys.py").read_text()
    assert '"friend": {"start": 8, "start_hold": 12, "end": 20' in keys

    merged = tools.merge_reference_map()
    assert "1 tokens" in merged
    mapped = json.loads((tools.root / "data/reference/asllvd-map.json").read_text())
    assert mapped["signs"]["friend"]["tokens"] == [{"id": "token"}]


def test_finish_rejects_stale_verification_and_accepts_complete_state(tmp_path):
    tools = make_tools(tmp_path)
    output, is_error = tools.execute("finish", {"summary": "done"})
    assert is_error
    assert "missing=" in output

    tools.state.update(
        dirty=False,
        tests_ok=True,
        checks_ok=True,
        gate_ok=True,
        export=".ergo/export/sign-friend.glb",
        verify_ok=True,
    )
    output, is_error = tools.execute("finish", {"summary": "done"})
    assert not is_error
    assert output.startswith("accepted:")
    assert tools.state["finished"]


def test_run_tests_clears_dirty_after_success(tmp_path):
    def runner(command, **kwargs):
        assert "--unshare-net" in command
        return SimpleNamespace(returncode=0, stdout="1 passed", stderr="")

    tools = make_tools(tmp_path, runner=runner)
    result = tools.run_tests()
    assert result["exit_code"] == 0
    assert tools.state["tests_ok"]
    assert not tools.state["dirty"]


def test_safe_path_rejects_escape(tmp_path):
    tools = make_tools(tmp_path)
    with pytest.raises(agent.ToolFailure, match="escapes"):
        tools.read_file("../outside.py")


def test_search_text_finds_exact_sign_row(tmp_path):
    tools = make_tools(tmp_path)
    result = tools.search_text(r'"hello": \{', "scripts/blender/render_host_shots.py")
    assert "scripts/blender/render_host_shots.py:2:" in result
    assert "SIGNS_END" not in result


def test_agent_loop_executes_tool_and_writes_evidence(tmp_path, monkeypatch):
    class FakeTools:
        def __init__(self, **kwargs):
            self.state = {"finished": False}

        def execute(self, name, arguments):
            assert name == "finish"
            self.state["finished"] = True
            self.state["summary"] = arguments["summary"]
            return "accepted", False

    monkeypatch.setattr(agent, "SignTools", FakeTools)
    replies = [
        bedrock.Reply(
            text="",
            usage={"inputTokens": 10, "outputTokens": 4, "totalTokens": 14},
            metrics={"latencyMs": 1},
            stop_reason="tool_use",
            seconds=0.1,
            message={
                "role": "assistant",
                "content": [
                    {
                        "toolUse": {
                            "toolUseId": "call_finish",
                            "name": "finish",
                            "input": {"summary": "gate passed"},
                        }
                    }
                ],
            },
        )
    ]

    def fake_invoke(messages, **kwargs):
        assert kwargs["tools"]["tools"]
        return replies.pop(0)

    worktree = tmp_path / "worktree"
    worktree.mkdir()
    report = agent.run_agent(
        {"id": "friend", "sign": "friend", "worktree": str(worktree)},
        out_dir=tmp_path / "run",
        profile="jitsi-video-hosting",
        region="us-west-2",
        model=bedrock.DEFAULT_MODEL,
        max_tokens=8192,
        budget=fleet.Budget(1000),
        remote_runner=tmp_path / "remote.sh",
        rig_dir=tmp_path / "rigs",
        state_dir=tmp_path / "state",
        bwrap=tmp_path / "bwrap",
        invoke=fake_invoke,
        sleep=lambda _: None,
    )
    assert report["status"] == "done"
    assert report["finish_summary"] == "gate passed"
    assert report["tool_calls"] == 1
    transcript = (tmp_path / "run/friend/transcript.jsonl").read_text()
    assert '"tool": "finish"' in transcript
    assert (tmp_path / "run/friend/api.jsonl").exists()


def test_docs_mode_limits_writes_and_finish(tmp_path):
    from ergo_lab import agent

    (tmp_path / "README.md").write_text("hello\n")
    tools = agent.SignTools(
        root=tmp_path,
        sign="docs",
        out_dir=tmp_path / "out",
        remote_runner=tmp_path / "none",
        rig_dir=tmp_path,
        state_dir=tmp_path,
        bwrap=tmp_path / "none",
        write_paths=("report.md",),
    )
    _, err = tools.execute("edit_file", {"path": "README.md", "old": "hello", "new": "x"})
    assert err
    _, err = tools.execute("finish", {"summary": "s"})
    assert err
    _, err = tools.execute("write_file", {"path": "report.md", "content": "r"})
    assert not err
    _, err = tools.execute("finish", {"summary": "s"})
    assert not err
    names = {t["toolSpec"]["name"] for t in agent.docs_tool_config()["tools"]}
    assert "run_gate" not in names and "write_file" in names
    prompt = agent.agent_prompt(
        {"mode": "docs", "prompt": "do x", "write_paths": ["report.md"], "max_turns": 5}
    )
    assert "report.md" in prompt and "5 model turns" in prompt


def test_docs_finish_needs_a_write_in_this_run(tmp_path):
    from ergo_lab import agent

    (tmp_path / "README.md").write_text("hello\n")
    tools = agent.SignTools(
        root=tmp_path,
        sign="docs",
        out_dir=tmp_path / "out",
        remote_runner=tmp_path / "none",
        rig_dir=tmp_path,
        state_dir=tmp_path,
        bwrap=tmp_path / "none",
        write_paths=("README.md",),
    )
    _, err = tools.execute("finish", {"summary": "s"})
    assert err
    _, err = tools.execute("edit_file", {"path": "README.md", "old": "hello", "new": "hi"})
    assert not err
    _, err = tools.execute("finish", {"summary": "s"})
    assert not err


def test_max_tokens_retry_doubles_budget_and_continues(tmp_path):
    seen_max_tokens = []
    replies = [
        bedrock.Reply(
            text="",
            usage={"inputTokens": 10, "outputTokens": 4, "totalTokens": 14},
            metrics={"latencyMs": 1},
            stop_reason="max_tokens",
            seconds=0.1,
        ),
        bedrock.Reply(
            text="",
            usage={"inputTokens": 10, "outputTokens": 4, "totalTokens": 14},
            metrics={"latencyMs": 1},
            stop_reason="tool_use",
            seconds=0.1,
            message={
                "role": "assistant",
                "content": [
                    {
                        "toolUse": {
                            "toolUseId": "call_finish",
                            "name": "finish",
                            "input": {"summary": "done"},
                        }
                    }
                ],
            },
        ),
        bedrock.Reply(
            text="continuing",
            usage={"inputTokens": 10, "outputTokens": 4, "totalTokens": 14},
            metrics={"latencyMs": 1},
            stop_reason="end_turn",
            seconds=0.1,
            message={"role": "assistant", "content": [{"text": "continuing"}]},
        ),
    ]

    def fake_invoke(messages, **kwargs):
        seen_max_tokens.append(kwargs["max_tokens"])
        return replies.pop(0)

    worktree = tmp_path / "worktree"
    worktree.mkdir()
    (worktree / "README.md").write_text("hello\n")
    report = agent.run_agent(
        {
            "id": "docs",
            "sign": "docs",
            "mode": "docs",
            "prompt": "write the report",
            "write_paths": ["README.md"],
            "worktree": str(worktree),
            "max_turns": 2,
        },
        out_dir=tmp_path / "run",
        profile="jitsi-video-hosting",
        region="us-west-2",
        model=bedrock.DEFAULT_MODEL,
        max_tokens=8192,
        budget=fleet.Budget(1000),
        remote_runner=tmp_path / "remote.sh",
        rig_dir=tmp_path / "rigs",
        state_dir=tmp_path / "state",
        bwrap=tmp_path / "bwrap",
        invoke=fake_invoke,
        sleep=lambda _: None,
    )
    assert seen_max_tokens[1] > seen_max_tokens[0]
    assert report["max_tokens_retries"] == 1


def test_max_tokens_at_cap_blocks(tmp_path):
    def fake_invoke(messages, **kwargs):
        return bedrock.Reply(
            text="",
            usage={"inputTokens": 10, "outputTokens": 4, "totalTokens": 14},
            metrics={"latencyMs": 1},
            stop_reason="max_tokens",
            seconds=0.1,
        )

    worktree = tmp_path / "worktree"
    worktree.mkdir()
    report = agent.run_agent(
        {"id": "friend", "sign": "friend", "worktree": str(worktree)},
        out_dir=tmp_path / "run",
        profile="jitsi-video-hosting",
        region="us-west-2",
        model=bedrock.DEFAULT_MODEL,
        max_tokens=32768,
        budget=fleet.Budget(1000),
        remote_runner=tmp_path / "remote.sh",
        rig_dir=tmp_path / "rigs",
        state_dir=tmp_path / "state",
        bwrap=tmp_path / "bwrap",
        invoke=fake_invoke,
        sleep=lambda _: None,
    )
    assert report["status"] == "blocked"
    assert "max_tokens" in report["blocked_reason"]
