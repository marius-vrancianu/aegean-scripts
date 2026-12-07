import importlib.util
from pathlib import Path

spec = importlib.util.spec_from_file_location(
    "check_guardrails", Path(__file__).resolve().parents[1] / "tools" / "check_guardrails.py"
)
cg = importlib.util.module_from_spec(spec)
spec.loader.exec_module(cg)


def test_heldout_regex_matches_common_spellings():
    for s in ("KN Zg 57", "KNZg57a", "kn zg 58", "KN Zg 057"):
        assert cg.HELDOUT_RE.search(s), s


def test_heldout_regex_ignores_other_documents():
    for s in ("KN Zg 55", "KNZg5", "HT 57"):
        assert not cg.HELDOUT_RE.search(s), s


APPROVE = "# Review\n\nfindings fine\n\nVerdict: APPROVE\n"
CHANGES = "# Review\n\nVerdict: CHANGES REQUESTED\n"


def test_review_gate_not_triggered_by_code():
    assert cg.review_gate(["src/aegean/x.py", "tests/t.py"], {}) == []


def test_review_gate_requires_a_review():
    assert cg.review_gate(["findings/003-x.md"], {})


def test_review_gate_uses_last_verdict():
    rereview = CHANGES + "\n## Re-review\n\nVerdict: APPROVE\n"
    assert cg.review_gate(["hypotheses/H-A1-01.md"], {"docs/reviews/h.md": rereview}) == []
    flipped = APPROVE + "\n## Re-review\n\nVerdict: CHANGES REQUESTED\n"
    assert cg.review_gate(["hypotheses/H-A1-01.md"], {"docs/reviews/h.md": flipped})


def test_review_gate_bold_verdict_and_no_verdict():
    assert cg.last_verdict("**Verdict: APPROVE**") == "APPROVE"
    assert cg.review_gate(["findings/x.md"], {"docs/reviews/x.md": "no verdict here"})


def test_rule_files_are_review_gated():
    for path in ("CLAUDE.md", "AGENTS.md", "GEMINI.md", "src/AGENTS.md", "docs/GEMINI.md", "src/aegean/CLAUDE.md",
                 ".agents/rules/x.md", ".agents/environment.json", ".agent/workflows/y.md", "_agents/hooks.json",
                 "_agents/rules/x.md", "_agent/rules/x.md", ".gemini/config.json",
                 "people/antigravity/.agents/rules/x.md", ".claude/settings.json", ".mcp.json", "CLAUDE.local.md",
                 "tools/check_guardrails.py", ".github/workflows/ci.yml", "data/heldout.txt"):
        assert cg.is_gated(path), path
        assert cg.review_gate([path], {})
        assert cg.review_gate([path], {"docs/reviews/r.md": APPROVE}) == []
        assert cg.review_gate([path], {"docs/reviews/r.md": CHANGES})
    for path in ("src/aegean/corpus/load.py", "src/aegean/corpus/heldout.py", "src/aegean/corpus/split.py"):
        assert cg.is_gated(path), path  # the code that enforces the held-out lock
    assert not cg.is_gated("docs/heldout-split.md") and not cg.is_gated("src/aegean/corpus/baseline.py")
    for path in ("docs/agents.md", "src/aegean/agent.py", "docs/agents/x.md", "notes/AGENTS.md.bak", "gemini/x.md"):
        assert not cg.is_gated(path), path


def test_only_reviews_the_pr_adds_or_changes_count():
    # An approval that sits in the tree from another PR is not in the PR's changed files.
    assert cg.counted_reviews(["CLAUDE.md", "src/a.py"]) == set()
    assert cg.counted_reviews(["CLAUDE.md", "docs/reviews/rules-x-review.md", "docs/reviews/notes.txt"]) == {
        "docs/reviews/rules-x-review.md"}
    assert cg.review_gate(["CLAUDE.md"], {p: APPROVE for p in cg.counted_reviews(["CLAUDE.md"])})


def test_linked_but_unchanged_review_does_not_open_the_gate(tmp_path, monkeypatch):
    """End to end on a throwaway repository: PR changes CLAUDE.md and links an old approval."""
    import subprocess

    def git(*a):
        subprocess.run(["git", "-c", "user.name=t", "-c", "user.email=t@example.org", "-c", "commit.gpgsign=false",
                        *a], cwd=tmp_path, check=True, capture_output=True)
    (tmp_path / "docs/reviews").mkdir(parents=True)
    (tmp_path / "docs/reviews/old-review.md").write_text(APPROVE, encoding="utf-8")
    (tmp_path / "CLAUDE.md").write_text("rules\n", encoding="utf-8")
    (tmp_path / "research-notes.md").write_text("notes\n", encoding="utf-8")
    git("init", "-q", "-b", "main"); git("add", "."); git("commit", "-q", "-m", "base")
    git("checkout", "-q", "-b", "pr")
    (tmp_path / "CLAUDE.md").write_text("weaker rules\n", encoding="utf-8")
    git("commit", "-q", "-am", "change rules")
    monkeypatch.chdir(tmp_path)
    monkeypatch.setenv("PR_BODY", "**Review-gated: docs/reviews/old-review.md**")
    assert cg.main("main") == 1
    (tmp_path / "docs/reviews/new-review.md").write_text(APPROVE, encoding="utf-8")
    git("add", "."); git("commit", "-q", "-m", "review")
    monkeypatch.setenv("PR_BODY", "**Review-gated: docs/reviews/new-review.md**")
    assert cg.main("main") == 0


def test_header_rules():
    ok = "**Review-gated: docs/reviews/x.md**"
    assert cg.header_errors(["CLAUDE.md", "findings/x.md"], ok) == []
    assert cg.header_errors(["CLAUDE.md"], ok) == []
    assert cg.header_errors(["CLAUDE.md"], "**Needs Marius's merge**: rules")  # the old header no longer passes
    assert cg.header_errors(["data/heldout.txt"], "**Merge:** merges when CI is green")
    assert cg.header_errors(["findings/x.md"], "**Merge:** auto-merge")
    assert cg.header_errors(["findings/x.md"], ok) == []
    assert cg.header_errors(["src/a.py"], "") == []


OLD = "# comment\nlineara.xyz:X1\nsplit:HT 1\nsplit:HT 2\n"


def test_heldout_additions_and_comment_edits_need_no_tag():
    new = "# another comment\nlineara.xyz:X1\nsplit:HT 1\nsplit:HT 2\nsplit:HT 3\n"
    assert cg.heldout_removal_errors(OLD, new, "", lambda t: False) == []


def test_heldout_removal_needs_an_existing_frozen_prediction_tag():
    new = "# comment\nlineara.xyz:X1\nsplit:HT 1\n"
    assert cg.heldout_removal_errors(OLD, new, "no tag here", lambda t: True)
    assert cg.heldout_removal_errors(OLD, new, None, lambda t: True)
    body = "**Review-gated: docs/reviews/x.md**\n\nFrozen-prediction tag: predictions-a3-v1\n"
    assert cg.heldout_removal_errors(OLD, new, body, lambda t: t == "predictions-a3-v1") == []
    assert cg.heldout_removal_errors(OLD, new, body, lambda t: False)
    assert cg.heldout_removal_errors(OLD, new, "**Frozen-prediction tag:** `predictions-v1`", lambda t: True) == []


def test_a_release_tag_is_not_a_frozen_prediction_tag():
    new = "# comment\nlineara.xyz:X1\nsplit:HT 1\n"
    for name in ("corpus-v1.0", "v1", "corpus-predictions-1"):
        assert cg.heldout_removal_errors(OLD, new, f"Frozen-prediction tag: {name}", lambda t: True), name


def test_ci_runs_the_guardrail_script_from_main():
    ci = (Path(__file__).resolve().parents[1] / ".github/workflows/ci.yml").read_text(encoding="utf-8")
    assert 'git show "origin/main:tools/check_guardrails.py"' in ci
    assert "python tools/check_guardrails.py" not in ci


def test_includes_in_agent_rule_files_stay_in_the_repo_and_point_to_rule_files():
    ok = "rules\n@[CLAUDE.md](CLAUDE.md)\n"
    assert cg.include_errors("AGENTS.md", ok) == []
    assert cg.include_errors(".agents/rules/r.md", "@[x](../GEMINI.md)") == []
    for text in ("@[x](~/.gemini/GEMINI.md)", "@[x](/etc/passwd)", "@[x](../outside.md)",
                 "@[x](https://example.org/r.md)", "@[x](docs/notes.md)", "@[x](src/aegean/x.py)"):
        assert cg.include_errors("AGENTS.md", text), text
    assert cg.include_errors("docs/GEMINI.md", "@[x](../../x.md)")
    assert cg.is_agent_rule_file("GEMINI.md") and not cg.is_agent_rule_file("data/heldout.txt")


def test_unparsed_include_forms_are_errors():
    for text in ("@[x]( CLAUDE.md)", '@[x](CLAUDE.md "t")', "@ [x](CLAUDE.md)", "@[x] (CLAUDE.md)"):
        assert cg.include_errors("AGENTS.md", text), text
    assert cg.include_errors("AGENTS.md", "mail me @ the office [soon]") == []
    assert cg.include_errors("AGENTS.md", "@[CLAUDE.md](CLAUDE.md)") == []


def _repo(tmp_path):
    import subprocess

    def git(*a):
        subprocess.run(["git", "-c", "user.name=t", "-c", "user.email=t@example.org", "-c", "commit.gpgsign=false",
                        *a], cwd=tmp_path, check=True, capture_output=True)
    (tmp_path / "docs/other").mkdir(parents=True)
    (tmp_path / "docs/notes.md").write_text("notes\n", encoding="utf-8")
    (tmp_path / "docs/other/r.md").write_text("rules\n", encoding="utf-8")
    (tmp_path / "GEMINI.md").write_text("rules\n", encoding="utf-8")
    (tmp_path / "research-notes.md").write_text("notes\n", encoding="utf-8")
    git("init", "-q", "-b", "main"); git("add", "."); git("commit", "-q", "-m", "base")
    git("checkout", "-q", "-b", "pr")
    return git


def test_rule_file_replaced_by_a_symlink_is_an_error(tmp_path, monkeypatch, capsys):
    import os
    git = _repo(tmp_path)
    (tmp_path / "GEMINI.md").unlink()
    os.symlink("docs/notes.md", tmp_path / "GEMINI.md")  # git status T (type change)
    (tmp_path / "docs/reviews").mkdir()
    (tmp_path / "docs/reviews/r-review.md").write_text(APPROVE, encoding="utf-8")
    git("add", "-A"); git("commit", "-q", "-m", "link")
    monkeypatch.chdir(tmp_path)
    monkeypatch.setenv("PR_BODY", "**Review-gated: docs/reviews/r-review.md**")
    assert cg.main("main") == 1
    assert "symlink added or changed: GEMINI.md" in capsys.readouterr().err


def test_symlinked_rule_folder_is_an_error(tmp_path, monkeypatch, capsys):
    import os
    git = _repo(tmp_path)
    os.symlink("docs/other", tmp_path / ".claude")
    git("add", "-A"); git("commit", "-q", "-m", "link folder")
    monkeypatch.chdir(tmp_path)
    monkeypatch.setenv("PR_BODY", "plain PR")
    assert cg.main("main") == 1
    assert "symlink added or changed: .claude" in capsys.readouterr().err


def test_regular_files_pass_the_symlink_check(tmp_path, monkeypatch, capsys):
    git = _repo(tmp_path)
    (tmp_path / "docs/notes.md").write_text("more notes\n", encoding="utf-8")
    git("add", "-A"); git("commit", "-q", "-m", "edit")
    monkeypatch.chdir(tmp_path)
    monkeypatch.setenv("PR_BODY", "plain PR")
    assert cg.main("main") == 0
    assert "symlink" not in capsys.readouterr().err


def test_claude_code_imports_are_checked_too():
    assert cg.include_errors("CLAUDE.md", "See @docs/notes.md for more")
    assert cg.include_errors("AGENTS.md", "@~/.claude/my.md")
    assert cg.include_errors("CLAUDE.md", "Read @GEMINI.md first") == []
    assert cg.include_errors("CLAUDE.md", "write to noreply@anthropic.com") == []
    assert cg.include_errors("CLAUDE.md", "cite `corpus-v1.0 @ abc1234` and `@docs/x.md` in code") == []
    assert cg.include_errors("CLAUDE.md", "```\n@docs/x.md\n```") == []


def test_claude_code_import_forms_without_dot_or_slash_and_with_escaped_spaces():
    for text in ("See @README for an overview.", "Also follow @NOTES.", "@Design\\ Docs/api-conventions.md"):
        assert cg.include_errors("CLAUDE.md", text), text
    for text in ("Read @GEMINI.md first.", "(see @AGENTS.md).", "mail noreply@anthropic.com", "meet @ the office",
                 "mention `@someone` in code"):
        assert cg.include_errors("CLAUDE.md", text) == [], text


def test_import_after_mid_line_backticks_is_still_checked():
    text = "A sentence with ``` in the middle.\n\n@docs/evil.md\n\n```\ncode\n```\n"
    assert cg.include_errors("CLAUDE.md", text)


def test_submodule_is_an_error(tmp_path, monkeypatch, capsys):
    import subprocess
    git = _repo(tmp_path)
    sha = subprocess.run(["git", "rev-parse", "HEAD"], cwd=tmp_path, capture_output=True, text=True).stdout.strip()
    git("update-index", "--add", "--cacheinfo", f"160000,{sha},.claude")
    git("commit", "-q", "-m", "submodule")
    monkeypatch.chdir(tmp_path)
    monkeypatch.setenv("PR_BODY", "plain PR")
    assert cg.main("main") == 1
    assert "submodule added or changed: .claude" in capsys.readouterr().err
