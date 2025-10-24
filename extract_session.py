#!/usr/bin/env python3
"""
Simplified session extractor for Claude Code
Automatically finds and extracts the most recent session log without manual copying

Usage:
    python3 extract_session.py [--output FILE]
"""
import argparse
import json
import sys
from pathlib import Path
from typing import Optional, Sequence


def find_claude_projects_dir() -> Optional[Path]:
    """Find Claude Code projects directory"""
    home = Path.home()
    projects_dir = home / '.claude' / 'projects'

    if projects_dir.exists():
        return projects_dir

    return None


def find_project_dirs(projects_root: Path, cwd: Path) -> Sequence[Path]:
    """
    Find potential project directories matching current working directory

    Claude Code creates project dirs with sanitized path names
    """
    if not projects_root.exists():
        return []

    candidates = []
    cwd_name = cwd.name
    cwd_str = str(cwd)

    # Check all project directories
    for entry in projects_root.iterdir():
        if not entry.is_dir():
            continue

        # Match by directory name or check session content
        if cwd_name in entry.name:
            candidates.append(entry)
            continue

        # Check recent .jsonl files for path references
        jsonls = sorted(entry.glob("*.jsonl"), key=lambda p: p.stat().st_mtime, reverse=True)
        for log_file in jsonls[:1]:  # Only check most recent
            try:
                with log_file.open("r", encoding="utf-8", errors="ignore") as f:
                    first_line = f.readline()
                    if cwd_str in first_line:
                        candidates.append(entry)
                        break
            except Exception:
                continue

    return candidates


def get_latest_session_log(project_dirs: Sequence[Path]) -> Optional[Path]:
    """Get the most recent .jsonl session log from project directories"""
    all_logs = []

    for project_dir in project_dirs:
        for log_file in project_dir.glob("*.jsonl"):
            try:
                mtime = log_file.stat().st_mtime
                all_logs.append((mtime, log_file))
            except OSError:
                continue

    if not all_logs:
        return None

    # Sort by modification time, newest first
    all_logs.sort(key=lambda x: x[0], reverse=True)
    return all_logs[0][1]


def stringify_content(content) -> str:
    """Convert message content to readable string"""
    if isinstance(content, str):
        return content.strip()

    if isinstance(content, list):
        parts = []
        for item in content:
            if not isinstance(item, dict):
                parts.append(str(item))
                continue

            item_type = item.get("type")
            if item_type == "text":
                parts.append(item.get("text", "").strip())
            elif item_type == "tool_use":
                name = item.get("name", "tool")
                parts.append(f"[tool: {name}]")
            elif item_type == "tool_result":
                parts.append("[tool result]")
            else:
                parts.append(str(item))

        return "\n".join(p for p in parts if p)

    if isinstance(content, dict):
        return json.dumps(content, ensure_ascii=False)

    return "" if content is None else str(content)


def render_message(record: dict) -> Optional[str]:
    """Render a single session record as readable text"""
    # Skip metadata records
    if record.get("isMeta"):
        return None

    timestamp = record.get("timestamp", "")
    message = record.get("message")
    role = record.get("type") or record.get("userType") or "unknown"

    text = ""
    if isinstance(message, dict):
        role = message.get("role", role)
        text = stringify_content(message.get("content"))
    elif message is not None:
        text = stringify_content(message)

    text = text.strip()
    if not text:
        return None

    # Format: [timestamp] role: message
    if timestamp:
        return f"[{timestamp}] {role}: {text}"
    else:
        return f"{role}: {text}"


def extract_session(log_file: Path) -> str:
    """Extract and format a session transcript from .jsonl log"""
    lines = []

    with log_file.open("r", encoding="utf-8", errors="ignore") as f:
        for raw_line in f:
            raw_line = raw_line.strip()
            if not raw_line:
                continue

            try:
                record = json.loads(raw_line)
            except json.JSONDecodeError:
                continue

            rendered = render_message(record)
            if rendered:
                lines.append(rendered)

    return "\n".join(lines)


def main():
    parser = argparse.ArgumentParser(
        description='Extract Claude Code session transcript automatically'
    )
    parser.add_argument(
        '--output', '-o',
        help='Output file path (default: stdout)'
    )
    parser.add_argument(
        '--quiet', '-q',
        action='store_true',
        help='Suppress info messages'
    )

    args = parser.parse_args()

    # Find Claude projects directory
    projects_dir = find_claude_projects_dir()
    if not projects_dir:
        print("Error: Could not find ~/.claude/projects/ directory", file=sys.stderr)
        print("Is Claude Code installed correctly?", file=sys.stderr)
        sys.exit(1)

    # Find project directories matching current working directory
    cwd = Path.cwd()
    project_dirs = find_project_dirs(projects_dir, cwd)

    if not project_dirs:
        print(f"Error: No Claude Code project found for: {cwd}", file=sys.stderr)
        print(f"Searched in: {projects_dir}", file=sys.stderr)
        sys.exit(1)

    # Get latest session log
    log_file = get_latest_session_log(project_dirs)
    if not log_file:
        print("Error: No session log files found", file=sys.stderr)
        sys.exit(1)

    if not args.quiet:
        print(f"Extracting session from: {log_file.name}", file=sys.stderr)

    # Extract transcript
    transcript = extract_session(log_file)

    if not transcript:
        print("Error: Session log is empty or unreadable", file=sys.stderr)
        sys.exit(1)

    # Output transcript
    if args.output:
        output_path = Path(args.output)
        output_path.parent.mkdir(parents=True, exist_ok=True)
        output_path.write_text(transcript, encoding='utf-8')

        if not args.quiet:
            lines = len(transcript.split('\n'))
            size_kb = len(transcript.encode('utf-8')) / 1024
            print(f"✅ Extracted {lines:,} lines ({size_kb:.1f} KB) to: {output_path}", file=sys.stderr)
    else:
        print(transcript)


if __name__ == '__main__':
    main()
