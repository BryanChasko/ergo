from __future__ import annotations

import json
from unittest.mock import patch

import pytest

from ergo_lab import cli


def make_result(
    *,
    argv: tuple[str, ...] = ("kiro-cli",),
    returncode: int = 0,
    stdout: str = "",
    stderr: str = "",
) -> cli.CommandResult:
    return cli.CommandResult(
        argv=argv,
        returncode=returncode,
        stdout=stdout,
        stderr=stderr,
        elapsed_s=0.125,
    )


def test_find_model_returns_exact_id() -> None:
    payload = {
        "models": [
            {"model_id": "auto"},
            {"model_id": "amazon-ergo", "context_window_tokens": 1_000_000},
        ]
    }

    assert cli.find_model(payload, "amazon-ergo")["context_window_tokens"] == 1_000_000


def test_find_model_rejects_missing_id() -> None:
    with pytest.raises(cli.ProbeError, match="model not found"):
        cli.find_model({"models": []}, "amazon-ergo")


def test_load_models_rejects_invalid_json() -> None:
    with patch.object(cli, "run_command", return_value=make_result(stdout="not json")):
        with pytest.raises(cli.ProbeError, match="invalid model json"):
            cli.load_models("kiro-cli", 1.0)


def test_load_models_rejects_missing_models_list() -> None:
    with patch.object(cli, "run_command", return_value=make_result(stdout="{}")):
        with pytest.raises(cli.ProbeError, match="no models list"):
            cli.load_models("kiro-cli", 1.0)


def test_smoke_uses_no_tools_and_fixed_reasoning() -> None:
    with patch.object(cli, "run_command", return_value=make_result(stdout="ergo-ok")) as run:
        result = cli.smoke("amazon-ergo", "kiro-cli", 10.0)

    argv = run.call_args.args[0]
    assert result.returncode == 0
    assert "--trust-tools=" in argv
    assert "--trust-all-tools" not in argv
    assert "--effort" not in argv
    assert argv[argv.index("--model") + 1] == "amazon-ergo"
    assert argv[-1] == cli.DEFAULT_PROMPT


def test_smoke_rejects_empty_prompt() -> None:
    with pytest.raises(ValueError, match="prompt must not be empty"):
        cli.smoke("amazon-ergo", "kiro-cli", 10.0, "  ")


def test_run_command_rejects_invalid_limits() -> None:
    with pytest.raises(ValueError, match="argv must not be empty"):
        cli.run_command([])
    with pytest.raises(ValueError, match="timeout_s must be positive"):
        cli.run_command(["kiro-cli"], 0)


def test_main_models_prints_selected_model(capsys: pytest.CaptureFixture[str]) -> None:
    payload = {
        "default_model": "auto",
        "models": [{"model_id": "amazon-ergo", "rate_multiplier": 1.2}],
    }
    with patch.object(cli, "load_models", return_value=payload):
        assert cli.main(["models"]) == 0

    output = json.loads(capsys.readouterr().out)
    assert output["model"]["model_id"] == "amazon-ergo"
    assert output["model"]["rate_multiplier"] == 1.2


def test_main_smoke_returns_model_failure(capsys: pytest.CaptureFixture[str]) -> None:
    failed = make_result(returncode=7, stderr="model unavailable")
    with patch.object(cli, "smoke", return_value=failed):
        assert cli.main(["smoke"]) == 1

    output = json.loads(capsys.readouterr().out)
    assert output["returncode"] == 7
    assert output["stderr"] == "model unavailable"


def test_main_returns_two_for_local_probe_failure(capsys: pytest.CaptureFixture[str]) -> None:
    with patch.object(cli, "load_models", side_effect=cli.ProbeError("missing cli")):
        assert cli.main(["models"]) == 2

    assert "missing cli" in capsys.readouterr().err
