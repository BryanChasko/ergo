import hashlib
import json

import pytest

from ergo_lab.context import Excerpt, build_context, context_prompt


def make_root(tmp_path):
    root = tmp_path / "root"
    root.mkdir()
    (root / "a.txt").write_text("alpha\nbeta\ngamma\n", encoding="utf-8")
    (root / "b.txt").write_text("one\ntwo\nthree\n", encoding="utf-8")
    return root


def test_excerpt_content_and_header(tmp_path):
    root = make_root(tmp_path)
    out_dir = tmp_path / "out"

    context = build_context(root, [Excerpt("a.txt", 1, 2, "intro")], out_dir)

    staged = out_dir / "1-a.txt.md"
    assert staged.read_text(encoding="utf-8").splitlines() == [
        "# a.txt lines 1-2 intro",
        "alpha",
        "beta",
    ]
    entry = context["files"][0]
    assert entry["path"] == "1-a.txt.md"
    assert entry["source"] == {"path": "a.txt", "start": 1, "end": 2, "label": "intro"}
    digest = hashlib.sha256(staged.read_bytes()).hexdigest()
    assert entry["sha256"] == digest


def test_clamped_end(tmp_path):
    root = make_root(tmp_path)
    out_dir = tmp_path / "out"

    context = build_context(root, [Excerpt("b.txt", 2, 99)], out_dir)

    staged = out_dir / "1-b.txt.md"
    assert staged.read_text(encoding="utf-8").splitlines() == [
        "# b.txt lines 2-3",
        "two",
        "three",
    ]
    assert context["files"][0]["source"]["end"] == 3


def test_escape_refused(tmp_path):
    root = make_root(tmp_path)
    outside = tmp_path / "outside.txt"
    outside.write_text("secret\n", encoding="utf-8")

    with pytest.raises(ValueError):
        build_context(root, [Excerpt("../outside.txt", 1, 1)], tmp_path / "out")
    with pytest.raises(ValueError):
        build_context(root, [Excerpt(str(outside), 1, 1)], tmp_path / "out")


def test_git_path_refused(tmp_path):
    root = make_root(tmp_path)
    git_dir = root / ".git"
    git_dir.mkdir()
    (git_dir / "config").write_text("key = value\n", encoding="utf-8")

    with pytest.raises(ValueError):
        build_context(root, [Excerpt(".git/config", 1, 1)], tmp_path / "out")


def test_deterministic_hashes_across_two_builds(tmp_path):
    root = make_root(tmp_path)
    excerpts = [Excerpt("a.txt", 1, 2, "intro"), Excerpt("b.txt", 2, 3, "tail")]
    facts = {"beta": "second", "alpha": "first"}
    out_one = tmp_path / "out_one"
    out_two = tmp_path / "out_two"

    first = build_context(root, excerpts, out_one, facts)
    second = build_context(root, excerpts, out_two, facts)

    assert first["files"] == second["files"]
    for entry in first["files"]:
        bytes_one = (out_one / entry["path"]).read_bytes()
        bytes_two = (out_two / entry["path"]).read_bytes()
        assert bytes_one == bytes_two
        assert hashlib.sha256(bytes_one).hexdigest() == entry["sha256"]
    manifest_one = json.loads((out_one / "context.json").read_text())
    manifest_two = json.loads((out_two / "context.json").read_text())
    # the staged dir differs by design; everything else is byte for byte the same
    assert manifest_one.pop("dir") == "../out_one"
    assert manifest_two.pop("dir") == "../out_two"
    assert manifest_one == manifest_two


def test_facts_file(tmp_path):
    root = make_root(tmp_path)
    out_dir = tmp_path / "out"

    context = build_context(
        root,
        [Excerpt("a.txt", 1, 1)],
        out_dir,
        facts={"beta": "second", "alpha": "first"},
    )

    text = (out_dir / "facts.md").read_text(encoding="utf-8")
    assert "# facts" in text
    assert "## alpha" in text
    assert "first" in text
    assert "## beta" in text
    assert "second" in text
    assert text.index("## alpha") < text.index("## beta")
    entry = context["files"][-1]
    assert entry["path"] == "facts.md"
    assert entry["sha256"] == hashlib.sha256((out_dir / "facts.md").read_bytes()).hexdigest()


def test_context_prompt_lists_files(tmp_path):
    root = make_root(tmp_path)
    out_dir = root / ".ergo"
    context = build_context(
        root,
        [Excerpt("a.txt", 1, 1), Excerpt("b.txt", 1, 1)],
        out_dir,
        facts={"key": "value"},
    )

    prompt = context_prompt(context)

    names = [entry["path"] for entry in context["files"]]
    assert names == ["1-a.txt.md", "2-b.txt.md", "facts.md"]
    assert context["dir"] == ".ergo"
    paths = [f"{context['dir']}/{name}" for name in names]
    assert paths == [".ergo/1-a.txt.md", ".ergo/2-b.txt.md", ".ergo/facts.md"]
    positions = [prompt.index(path) for path in paths]
    assert positions == sorted(positions)
