#!/usr/bin/env python3
"""Validate tracked Codex/OpenCode prompt and report evidence.

Handles both flat layout (pre-Session-19) and session-structured layout
(inbox/session-<N>/, reports/session-<N>/). Also validates workflow artifacts:
journal, session directories, _inbox/ ignore, AGENTS.md consistency.
"""
from __future__ import annotations

import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
AGENT = ROOT / "agent"
JOURNAL = ROOT / "agent-reports" / "SESSION_JOURNAL.md"
INBOX = ROOT / "_inbox"
GITIGNORE = ROOT / ".gitignore"

FLAT_NAME = re.compile(r"^\d{4}-\d{2}-\d{2}-(codex|opencode)-[a-z0-9-]+\.md$")
SESSION_NAME = re.compile(r"^\d{2}-(?:codex-|opencode-)?[a-z0-9-]+\.md$")
SESSION_DIR = re.compile(r"^session-\d+$")
GPT_LOG = re.compile(r"^GPT-\d+\.md$")

REQUIRED_REPORT_HEADINGS = {
    "Objective and scope", "Repository baseline", "Files inspected", "Files changed",
    "Decisions", "Commands executed", "Validation results", "Deviations", "Remaining risks",
    "Recommended next task", "Final Git status", "Commit SHAs",
}

JOURNAL_COLUMNS = [
    "Session", "Review date", "Task", "Result report", "GPT assessment",
    "GPT summary", "Issues", "Follow-up", "Next task or closeout", "Session record",
]


def frontmatter(path: Path) -> dict[str, str]:
    parts = path.read_text(encoding="utf-8").split("---", 2)
    if len(parts) < 3 or not path.read_text(encoding="utf-8").startswith("---"):
        raise ValueError("missing YAML frontmatter")
    values: dict[str, str] = {}
    for line in parts[1].splitlines():
        if ":" in line:
            key, value = line.split(":", 1)
            values[key.strip()] = value.strip().strip('"')
    return values


def check_git_ignore(path: Path) -> bool:
    """Check if path is ignored by Git."""
    try:
        result = subprocess.run(
            ["git", "check-ignore", str(path)],
            capture_output=True, text=True, cwd=str(ROOT), timeout=10,
        )
        return result.returncode == 0
    except Exception:
        return False


def main() -> int:
    errors: list[str] = []
    indexed_flat = set()
    indexed_session: dict[str, set[str]] = {}

    if (AGENT / "INDEX.md").is_file():
        index_text = (AGENT / "INDEX.md").read_text()
        indexed_flat = set(re.findall(r"\]\((?:inbox|reports)/([^)]*\.md)\)", index_text))
        for m in re.finditer(r"\]\((?:inbox|reports)/session-(\d+)/([^)]*\.md)\)", index_text):
            sid = m.group(1)
            fname = m.group(2)
            indexed_session.setdefault(f"session-{sid}", set()).add(fname)

    # =========================================================
    # 1. Flat layout validation (pre-Session-19 historical files)
    # =========================================================
    for kind in ("inbox", "reports"):
        kind_dir = AGENT / kind
        if not kind_dir.is_dir():
            continue
        for path in sorted(kind_dir.glob("*.md")):
            if not FLAT_NAME.fullmatch(path.name):
                errors.append(f"invalid flat filename: agent/{kind}/{path.name}")
                continue
            if path.name not in indexed_flat:
                errors.append(f"missing INDEX.md path: agent/{kind}/{path.name}")
            _validate_one(path, kind, AGENT / kind, errors)

    # =========================================================
    # 2. Session-structured layout validation (session-<N>/)
    # =========================================================
    for kind in ("inbox", "reports"):
        kind_dir = AGENT / kind
        if not kind_dir.is_dir():
            continue
        for session_dir in sorted(kind_dir.iterdir()):
            if not session_dir.is_dir():
                continue
            if not SESSION_DIR.fullmatch(session_dir.name):
                errors.append(f"invalid session directory: agent/{kind}/{session_dir.name}")
                continue
            sid = session_dir.name
            seen_tasks: set[str] = set()
            for path in sorted(session_dir.glob("*.md")):
                if not SESSION_NAME.fullmatch(path.name):
                    errors.append(f"invalid filename in {sid}: agent/{kind}/{sid}/{path.name}")
                    continue
                task_id = path.name.split("-", 1)[0]
                if task_id in seen_tasks:
                    errors.append(f"duplicate task number {task_id} in {sid}: agent/{kind}/{sid}/{path.name}")
                seen_tasks.add(task_id)
                sid_indexed = indexed_session.get(sid, set())
                if path.name not in sid_indexed:
                    errors.append(f"missing INDEX.md path: agent/{kind}/{sid}/{path.name}")
                _validate_one(path, kind, session_dir, errors, session_id=sid)

    # =========================================================
    # 3. Journal validation
    # =========================================================
    if not JOURNAL.is_file():
        errors.append("journal not found: agent-reports/SESSION_JOURNAL.md")
    else:
        lines = JOURNAL.read_text().splitlines()
        header_line = None
        sep_line = None
        for i, line in enumerate(lines):
            if "| Session " in line and "| Review date " in line:
                header_line = i
            if header_line is not None and i > header_line and line.strip().startswith("|---"):
                sep_line = i
                break
        if header_line is None:
            errors.append("journal: missing column header row")
        if sep_line is None:
            errors.append("journal: missing separator row")

        if header_line is not None:
            cols = [c.strip() for c in lines[header_line].strip().strip("|").split("|")]
            missing_cols = [c for c in JOURNAL_COLUMNS if c not in cols]
            if missing_cols:
                errors.append(f"journal: missing columns: {missing_cols}")

        data_start = (sep_line or header_line or 0) + 1
        for i in range(data_start, len(lines)):
            row = lines[i].strip()
            if not row or not row.startswith("|"):
                continue
            cells = [c.strip() for c in row.strip().strip("|").split("|")]
            report_link = cells[3] if len(cells) > 3 else ""
            if report_link and report_link.startswith("[") and "]" in report_link:
                link_paths = re.findall(r"\]\(([^)]+)\)", report_link)
                for link in link_paths:
                    target = (JOURNAL.parent / link).resolve()
                    if not target.is_file():
                        errors.append(f"journal: broken link '{link}' in row: {cells[1] if len(cells) > 1 else '?'}")
            session_record = cells[9] if len(cells) > 9 else ""
            if session_record and session_record != "(pending)":
                link_paths = re.findall(r"\]\(([^)]+)\)", session_record)
                for link in link_paths:
                    target = (JOURNAL.parent / link).resolve()
                    if not target.is_file():
                        errors.append(f"journal: broken session-record link '{link}'")

    # =========================================================
    # 4. _inbox/ Git ignore check
    # =========================================================
    # Test with a new untracked file (existing tracked stubs won't be ignored)
    probe = INBOX / ".gitignore-probe-do-not-commit"
    try:
        probe.write_text("probe")
        ignored = check_git_ignore(probe)
        probe.unlink()
    except Exception:
        ignored = False
        if probe.exists():
            probe.unlink()
    if not ignored:
        errors.append("_inbox/ is not excluded by .gitignore — new private prompt material would be tracked")

    # =========================================================
    # 5. AGENTS.md path consistency
    # =========================================================
    agents_path = ROOT / "AGENTS.md"
    if agents_path.is_file():
        agents_text = agents_path.read_text()
        if "agent-reports/" in re.findall(r'agent-reports/[^\s)]+', agents_text):
            report_refs = re.findall(r'agent-reports/[^\s)]+', agents_text)
            new_report_refs = [r for r in report_refs if "SESSION_JOURNAL" not in r and "remain" not in r]
            if new_report_refs:
                errors.append(f"AGENTS.md: references 'agent-reports/' for new reports: {new_report_refs}")

    # =========================================================
    # 6. Detailed session-log references
    # =========================================================
    gpt_log_dir = ROOT / "_internal" / "logs" / "sessions"
    if gpt_log_dir.is_dir():
        for path in sorted(gpt_log_dir.glob("*.md")):
            if not GPT_LOG.fullmatch(path.name):
                errors.append(f"invalid GPT session log filename: _internal/logs/sessions/{path.name}")

    # =========================================================
    # 7. Session 19 completed report in journal check
    # =========================================================
    # Only check reports whose frontmatter has status: complete
    session_reports_dir = AGENT / "reports" / "session-19"
    if session_reports_dir.is_dir():
        for report_path in sorted(session_reports_dir.glob("*.md")):
            if not JOURNAL.is_file():
                continue
            try:
                data = frontmatter(report_path)
            except ValueError:
                continue
            # Only completed reports must appear in the journal
            if data.get("status") != "complete":
                continue
            journal_text = JOURNAL.read_text()
            if report_path.name not in journal_text:
                errors.append(f"Session 19 report '{report_path.name}' (status: {data.get('status')}) not referenced in journal")

    # Output
    for error in errors:
        print(f"FAIL: {error}")
    if not errors:
        print("PASS: tracked agent outputs validate")
    return bool(errors)


def _validate_one(
    path: Path,
    kind: str,
    parent_dir: Path,
    errors: list[str],
    session_id: str | None = None,
) -> None:
    try:
        data = frontmatter(path)
    except ValueError as exc:
        errors.append(f"{path}: {exc}")
        return

    required = {"id", "title", "date", "agent_type", "status"}
    if kind == "reports":
        required.add("prompt")
    for key in required:
        if not data.get(key):
            errors.append(f"{path}: missing {key}")

    if data.get("agent_type") not in {"codex", "opencode"}:
        errors.append(f"{path}: invalid agent_type")

    if kind == "reports":
        prompt_field = data.get("prompt", "")
        prompt_target = (parent_dir / prompt_field).resolve()
        if session_id:
            expected_prompt_dir = (ROOT / "agent" / "inbox" / session_id).resolve()
        else:
            expected_prompt_dir = (ROOT / "agent" / "inbox").resolve()
        if not prompt_target.is_file() or prompt_target.parent != expected_prompt_dir:
            errors.append(f"{path}: prompt link is invalid ({prompt_field})")

        headings = set(re.findall(r"^# (.+)$", path.read_text(encoding="utf-8"), flags=re.M))
        for heading in REQUIRED_REPORT_HEADINGS - headings:
            errors.append(f"{path}: missing section {heading}")

        if data.get("status") not in {"complete", "partial", "blocked", "failed"}:
            errors.append(f"{path}: invalid report status")


if __name__ == "__main__":
    raise SystemExit(main())
