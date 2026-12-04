from __future__ import annotations

import os
import shutil
import subprocess
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]


def run(command: list[str], cwd: Path, env: dict[str, str]) -> subprocess.CompletedProcess[str]:
    return subprocess.run(command, cwd=cwd, env=env, capture_output=True, text=True, check=False)


def test_install_hooks_ignores_core_hooks_path(tmp_path: Path) -> None:
    repo = tmp_path / "repo"
    (repo / "bin").mkdir(parents=True)
    (repo / ".githooks").mkdir()
    shutil.copy2(REPO_ROOT / "bin" / "install-hooks", repo / "bin" / "install-hooks")
    shutil.copy2(REPO_ROOT / ".githooks" / "pre-push", repo / ".githooks" / "pre-push")

    global_hooks = tmp_path / "global-hooks"
    global_hooks.mkdir()
    global_hook = global_hooks / "pre-push"
    global_hook.write_text("#!/bin/sh\necho global hook\n")
    global_hook.chmod(0o755)

    # a pre-push hook runs with GIT_DIR and friends set; drop them so the temp repo stays separate
    env = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}
    env["HOME"] = str(tmp_path)
    env["GIT_CONFIG_NOSYSTEM"] = "1"

    assert run(["git", "init", "-q"], repo, env).returncode == 0
    assert (
        run(
            ["git", "config", "--global", "core.hooksPath", str(global_hooks)], repo, env
        ).returncode
        == 0
    )

    result = run(["bin/install-hooks"], repo, env)

    assert result.returncode == 0, result.stderr
    assert global_hook.read_text() == "#!/bin/sh\necho global hook\n"
    installed = repo / ".git" / "hooks" / "pre-push"
    assert installed.read_text() == (repo / ".githooks" / "pre-push").read_text()
    assert installed.stat().st_mode & 0o111
