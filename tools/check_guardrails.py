"""CI guardrails, run on pull requests.

1. Pre-registered hypotheses are immutable: any file under hypotheses/ that
   exists on the base branch may not be modified, renamed or deleted
   (hypotheses/outcomes/ and hypotheses/README.md / TEMPLATE.md excepted).
2. research-notes.md is append-only: the diff against base may add lines but
   not remove or change existing ones.
3. No held-out material: block paths or file contents under data/, src/,
   experiments/, tests/ or notebooks/ that reference the Knossos sceptre
   texts (KN Zg 57 / 58). A crude tripwire, not a guarantee. Lift it for a
   document only in the PR that adds it after predictions are frozen.
4. Review gate (CLAUDE.md -> Merging): a PR that changes anything under
   hypotheses/ or findings/, or a rule file (CLAUDE.md, AGENTS.md and
   GEMINI.md at any depth; anything under a folder named .agents, .agent,
   _agents, _agent, .gemini or .claude, where agent tools load rules,
   skills, agents, hooks and settings; this script, .github/,
   data/heldout.txt, and the held-out code in src/aegean/corpus/: load.py,
   heldout.py, split.py), must contain a
   review file docs/reviews/*.md whose last "Verdict:" line is
   "Verdict: APPROVE". Only a review file that the PR itself adds or changes
   counts; a linked, unchanged review (an approval given to another PR) is an
   error. With several reviews, at least one must end in APPROVE.
5. PR description header (only when PR_BODY is set, i.e. in CI): a
   review-gated PR starts with "**Review-gated:".
6. Held-out list: an entry removed from data/heldout.txt needs a line
   "Frozen-prediction tag: predictions-<name>" in the PR body naming an
   existing git tag with that prefix.
7. Includes in agent rule files: an include in a rule file the PR adds or
   changes must point inside the repository, to a file that is itself a rule
   file. Otherwise the included file would steer agents without passing the
   review gate. Two syntaxes are read: Antigravity's (an at sign, a label in
   square brackets, a path in parentheses) and Claude Code's (an at sign
   directly followed by a path, with or without "." or "/", escaped spaces
   allowed, outside code spans and fenced blocks). A bare "@name" in an agent
   rule file is therefore an error unless it is a rule file; put mentions in
   backticks. Any other "@[" form
   (spaces, a title, "@ [") is an error too, since the tool may expand it.
8. No symlinks or submodules: the repository tracks none, and a link or a
   submodule at or to a rule path (a file, or a folder such as .agents or
   .claude) would let edits to its target skip the review gate. Any symlink
   (git mode 120000, including a file replaced by a link) or submodule (mode
   160000) the PR adds or changes is an error.

CI runs the copy of this script on main, not the PR's copy, so a PR that
changes the script is judged by the rules in force before it.

Limits: CI checks that an approving review file exists, not who wrote it. A
PR can still edit the workflow that calls this script, and such a PR runs
its own workflow, so CI cannot be relied on to demand its review; the rule
in CLAUDE.md is the only guard there. Since 2026-11-12 no human merges:
these checks and the independent review are the gate.

Usage: python tools/check_guardrails.py <base-ref>
       (PR_BODY env var: the pull request description, set by CI)
"""
import os
import posixpath
import re
import subprocess
import sys

MUTABLE = ("hypotheses/outcomes/", "hypotheses/README.md", "hypotheses/TEMPLATE.md")
# Files allowed to *mention* the held-out documents (policy text, not data).
HELDOUT_POLICY_FILES = {
    "CLAUDE.md", "DATA_SOURCES.md", "research-notes.md", "README.md",
    "plans/phase2-analysis-plan.md", "docs/literature-survey-2026-10.md",
    "tools/check_guardrails.py", ".github/pull_request_template.md",
    "data/heldout.txt", "src/aegean/corpus/heldout.py", "tests/test_heldout.py",
    "tests/test_guardrails.py",  # tests the held-out regex, so it must name the documents
}
DATA_PATHS = ("data/", "src/", "experiments/", "tests/", "notebooks/")
HELDOUT_RE = re.compile(r"KN\s*Zg\s*0?5[78]", re.IGNORECASE)

GATED_PREFIXES = ("hypotheses/", "findings/")
RULE_FILES = ("CLAUDE.md", "tools/check_guardrails.py", "data/heldout.txt",
              # the code that enforces the held-out lock
              "src/aegean/corpus/load.py", "src/aegean/corpus/heldout.py", "src/aegean/corpus/split.py")
FROZEN_TAG_PREFIX = "predictions-"
RULE_PREFIXES = (".github/",)
# Agent instruction files, at any depth (tools load them from subfolders too).
# CLAUDE.local.md and .mcp.json: Claude Code also reads them.
AGENT_RULE_NAMES = {"CLAUDE.md", "AGENTS.md", "GEMINI.md", "CLAUDE.local.md", ".mcp.json"}
# Folders agent tools load rules, skills, custom agents, hooks, MCP and settings from:
# Antigravity .agents/ (also .agent/, _agents/, _agent/), .gemini/ (config.json can redirect
# customizations to another folder), Claude Code .claude/. Matched as a path component at any depth.
AGENT_RULE_DIRS = {".agents", ".agent", "_agents", "_agent", ".gemini", ".claude"}
REVIEW_DIR = "docs/reviews/"
REVIEW_LINK_RE = re.compile(r"docs/reviews/[\w.\-]+\.md")
VERDICT_RE = re.compile(r"^\s*\**\s*Verdict:\s*\**\s*(APPROVE|CHANGES REQUESTED)\b", re.MULTILINE)


def is_agent_rule_file(path: str) -> bool:
    """A file agent tools load instructions from (CLAUDE.md -> Merging, rule files)."""
    parts = path.split("/")
    return parts[-1] in AGENT_RULE_NAMES or any(d in AGENT_RULE_DIRS for d in parts[:-1])


def is_rule_file(path: str) -> bool:
    return path in RULE_FILES or path.startswith(RULE_PREFIXES) or is_agent_rule_file(path)


INCLUDE_RE = re.compile(r"@\[[^\]\n]*\]\(([^)\s]+)\)")
INCLUDE_START_RE = re.compile(r"@\s*\[")
# Claude Code imports: "@" directly followed by a path (any non-space characters, "\ " for an escaped space),
# not after a word character (e-mail addresses) and not inside code spans or fenced blocks (fences only at
# the start of a line, as in Markdown).
IMPORT_RE = re.compile(r"(?<![\w@\]])@((?:[^\s\\`]|\\ )+)")
CODE_RE = re.compile(r"^ {0,3}```.*?^ {0,3}```|`[^`\n]*`", re.DOTALL | re.MULTILINE)


def include_errors(path: str, text: str) -> list[str]:
    """Includes in an agent rule file must stay in the repository and point to a rule file."""
    errors = []
    clean = len(INCLUDE_RE.findall(text))
    if len(INCLUDE_START_RE.findall(text)) > clean:
        errors.append(f"{path}: an include-like form (\"@[\" with spaces, a title or \"@ [\") that is not a clean "
                      "include of a rule file; write includes as @[label](path) or reword")
    prose = CODE_RE.sub(" ", INCLUDE_RE.sub(" ", text))
    imports = [t.replace("\\ ", " ").rstrip(".,;:!?)]}'\"") for t in IMPORT_RE.findall(prose)]
    for target in INCLUDE_RE.findall(text) + [t for t in imports if t]:
        if target.startswith(("~", "/")) or "://" in target:
            errors.append(f"{path}: include of {target} points outside the repository")
            continue
        resolved = posixpath.normpath(posixpath.join(posixpath.dirname(path), target))
        if resolved == ".." or resolved.startswith("../"):
            errors.append(f"{path}: include of {target} points outside the repository")
        elif not is_rule_file(resolved):
            errors.append(f"{path}: included file {resolved} is not a rule file, so its changes would not be reviewed")
    return errors


def last_verdict(text: str) -> str | None:
    """The last verdict line in a review file (re-reviews are appended)."""
    found = VERDICT_RE.findall(text)
    return found[-1] if found else None


def is_gated(path: str) -> bool:
    return path.startswith(GATED_PREFIXES) or is_rule_file(path)


def counted_reviews(added_or_changed: list[str]) -> set[str]:
    """Review files that can open the gate: those the PR itself adds or changes."""
    return {p for p in added_or_changed if p.startswith(REVIEW_DIR) and p.endswith(".md")}


def review_gate(touched: list[str], reviews: dict[str, str]) -> list[str]:
    """touched: paths changed by the PR; reviews: {path: text} of reviews the PR adds or changes."""
    gated = sorted(p for p in touched if is_gated(p))
    if not gated:
        return []
    if not reviews:
        return [f"review-gated paths changed ({', '.join(gated)}) but no review in {REVIEW_DIR} "
                "is added or changed by this PR"]
    verdicts = {p: last_verdict(t) for p, t in reviews.items()}
    if "APPROVE" in verdicts.values():
        return []
    shown = ", ".join(f"{p}: {v or 'no verdict line'}" for p, v in sorted(verdicts.items()))
    return [f"review-gated paths changed but no review ends in 'Verdict: APPROVE' ({shown})"]


def header_errors(touched: list[str], body: str) -> list[str]:
    first = body.strip().splitlines()[0] if body.strip() else ""
    if any(is_gated(p) for p in touched) and not first.startswith("**Review-gated:"):
        return ["review-gated PR (hypotheses/, findings/ or a rule file): description must start with "
                "\"**Review-gated: <review file>**\""]
    return []


FROZEN_TAG_RE = re.compile(r"^\s*\**Frozen-prediction tag:\**\s*`?([\w.\-/]+)`?", re.MULTILINE)


def heldout_entries(text: str) -> set[str]:
    return {l.strip() for l in text.splitlines() if l.strip() and not l.strip().startswith("#")}


def heldout_removal_errors(old: str, new: str, body: str | None, tag_exists) -> list[str]:
    """old/new: data/heldout.txt on the base and in the PR; tag_exists: callable(name) -> bool."""
    removed = sorted(heldout_entries(old) - heldout_entries(new))
    if not removed:
        return []
    shown = ", ".join(removed[:3]) + (" ..." if len(removed) > 3 else "")
    tags = FROZEN_TAG_RE.findall(body or "")
    if not tags:
        return [f"{len(removed)} entr{'y' if len(removed) == 1 else 'ies'} removed from data/heldout.txt ({shown}): "
                "the PR description must contain \"Frozen-prediction tag: <tag>\""]
    wrong = [t for t in tags if not t.startswith(FROZEN_TAG_PREFIX)]
    if wrong:
        return [f"entries removed from data/heldout.txt ({shown}) but {', '.join(wrong)} is not a frozen-prediction "
                f"tag (name must start with \"{FROZEN_TAG_PREFIX}\")"]
    missing = [t for t in tags if not tag_exists(t)]
    if missing:
        return [f"entries removed from data/heldout.txt ({shown}) but tag(s) not found: {', '.join(missing)}"]
    return []


def tag_exists(name: str) -> bool:
    return subprocess.run(["git", "rev-parse", "-q", "--verify", f"refs/tags/{name}"],
                          capture_output=True).returncode == 0


def git(*args: str) -> str:
    return subprocess.run(["git", *args], check=True, capture_output=True, text=True).stdout


def main(base: str) -> int:
    errors = []
    changes = git("diff", "--name-status", "-M", f"{base}...HEAD").splitlines()
    for line in changes:
        status, *paths = line.split("\t")
        old = paths[0]
        if old.startswith("hypotheses/") and not old.startswith(MUTABLE):
            if status[0] in "MDRT":
                errors.append(f"pre-registered hypothesis changed ({status}): {old}")

    notes_diff = git("diff", "-U0", f"{base}...HEAD", "--", "research-notes.md")
    removed = [l for l in notes_diff.splitlines() if l.startswith("-") and not l.startswith("---")]
    if removed:
        errors.append(f"research-notes.md is append-only; {len(removed)} line(s) removed or edited")

    added_files = [l.split("\t")[-1] for l in changes if l[0] in "AMRT"]
    for line in git("diff", "--raw", "-M", f"{base}...HEAD").splitlines():
        meta, *paths = line.split("\t")
        fields = meta.split()
        if len(fields) >= 2 and fields[1] == "120000":
            errors.append(f"symlink added or changed: {paths[-1]} (the repository tracks no symlinks; "
                          "a link would let edits to its target skip the review gate)")
        elif len(fields) >= 2 and fields[1] == "160000":
            errors.append(f"submodule added or changed: {paths[-1]} (the repository tracks no submodules; "
                          "its contents would skip the review gate)")
    for path in added_files:
        # Prose (plans, hypotheses, findings) may name the documents;
        # only data, code and experiment outputs may not reference them.
        if path in HELDOUT_POLICY_FILES or not path.startswith(DATA_PATHS):
            continue
        if HELDOUT_RE.search(path):
            errors.append(f"held-out document in path: {path}")
            continue
        try:
            text = open(path, encoding="utf-8", errors="ignore").read()
        except (FileNotFoundError, IsADirectoryError):
            continue
        if HELDOUT_RE.search(text):
            errors.append(f"held-out document referenced in {path} (KN Zg 57/58); see CLAUDE.md")

    touched = sorted({p for l in changes for p in l.split("\t")[1:]})
    body = os.environ.get("PR_BODY")
    # Only a review that this PR itself adds or changes counts. A review that is merely linked
    # (an approval written for another PR) must not open the gate.
    review_paths = counted_reviews(added_files)
    reviews = {}
    for p in sorted(review_paths):
        try:
            reviews[p] = open(p, encoding="utf-8").read()
        except FileNotFoundError:
            pass
    if body:
        for p in sorted(set(REVIEW_LINK_RE.findall(body)) - review_paths):
            if any(is_gated(t) for t in touched):
                errors.append(f"review linked in the PR body is not added or changed by this PR and does not count: {p}")
    errors += review_gate(touched, reviews)
    for path in added_files:
        if is_agent_rule_file(path):
            try:
                errors += include_errors(path, open(path, encoding="utf-8", errors="ignore").read())
            except (FileNotFoundError, IsADirectoryError):
                pass
    if body is not None:
        errors += header_errors(touched, body)
    if "data/heldout.txt" in touched:
        old = subprocess.run(["git", "show", f"{base}:data/heldout.txt"], capture_output=True, text=True).stdout
        try:
            new = open("data/heldout.txt", encoding="utf-8").read()
        except FileNotFoundError:
            new = ""
        errors += heldout_removal_errors(old, new, body, tag_exists)

    for e in errors:
        print(f"GUARDRAIL: {e}", file=sys.stderr)
    if not errors:
        print("guardrails OK")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1] if len(sys.argv) > 1 else "origin/main"))
