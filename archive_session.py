#!/usr/bin/env python3
"""
Standalone Session Archiver for Claude Code
No dependencies on external frameworks - pure Python + clipboard

Usage:
    # From clipboard (default):
    python3 archive_session.py --from-clipboard

    # From stdin:
    cat session.txt | python3 archive_session.py

    # From file:
    python3 archive_session.py --from-file session.txt

    # Custom output path:
    python3 archive_session.py --from-clipboard --output /path/to/archive.md
"""
import argparse
import os
import platform
import select
import subprocess
import sys
from datetime import datetime
from pathlib import Path


def get_session_from_clipboard():
    """Get session text from clipboard (cross-platform)"""
    system = platform.system()

    try:
        if system == "Darwin":  # macOS
            return subprocess.check_output(['pbpaste']).decode('utf-8')
        elif system == "Linux":
            # Try xclip first
            try:
                return subprocess.check_output(['xclip', '-selection', 'clipboard', '-o']).decode('utf-8')
            except FileNotFoundError:
                # Try xsel
                return subprocess.check_output(['xsel', '--clipboard', '--output']).decode('utf-8')
        elif system == "Windows":
            # Try PowerShell Get-Clipboard
            return subprocess.check_output(
                ['powershell.exe', '-command', 'Get-Clipboard'],
                text=True
            )
        else:
            raise OSError(f"Unsupported platform: {system}")

    except (subprocess.CalledProcessError, FileNotFoundError) as e:
        print(f"Error: Could not access clipboard on {system}", file=sys.stderr)
        print(f"Details: {e}", file=sys.stderr)
        print("\nFor Linux, install xclip or xsel:", file=sys.stderr)
        print("  sudo apt-get install xclip", file=sys.stderr)
        print("  # or", file=sys.stderr)
        print("  sudo apt-get install xsel", file=sys.stderr)
        sys.exit(1)


def get_session_from_file(filepath):
    """Read session text from file"""
    try:
        with open(filepath, 'r', encoding='utf-8') as f:
            return f.read()
    except Exception as e:
        print(f"Error reading file {filepath}: {e}", file=sys.stderr)
        sys.exit(1)


def get_session_from_stdin():
    """Read session text from stdin"""
    return sys.stdin.read()


def archive_session(text, custom_path=None):
    """
    Archive session to organized directory structure

    Args:
        text: Session transcript text
        custom_path: Optional custom output path

    Returns:
        tuple: (archive_path, size_kb, line_count)
    """
    now = datetime.now()

    # Determine archive path
    if custom_path:
        archive_path = Path(custom_path)
        archive_path.parent.mkdir(parents=True, exist_ok=True)
    else:
        # Default: ~/.claude/archives/YYYY/MM/YYYY-MM-DD_HHMM-session.md
        archive_dir = Path.home() / '.claude' / 'archives' / str(now.year) / f"{now.month:02d}"
        archive_dir.mkdir(parents=True, exist_ok=True)
        archive_path = archive_dir / f"{now.strftime('%Y-%m-%d_%H%M')}-session.md"

    # Add metadata header
    header = f"""# Claude Code Session Archive

**Date:** {now.strftime('%Y-%m-%d %H:%M:%S')}
**Archive Path:** {archive_path}
**Platform:** {platform.system()} {platform.release()}

---

"""

    # Write archive
    full_content = header + text
    archive_path.write_text(full_content, encoding='utf-8')

    # Get stats
    size_kb = archive_path.stat().st_size / 1024
    line_count = len(text.split('\n'))

    return archive_path, size_kb, line_count


def main():
    parser = argparse.ArgumentParser(
        description='Archive Claude Code session transcripts',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Archive from clipboard (most common):
  python3 archive_session.py --from-clipboard

  # Archive from file:
  python3 archive_session.py --from-file session.txt

  # Archive with custom output path:
  python3 archive_session.py --from-clipboard --output ~/my-sessions/today.md

  # Archive from stdin:
  cat session.txt | python3 archive_session.py
        """
    )

    parser.add_argument(
        '--from-clipboard',
        action='store_true',
        help='Read session from clipboard (default method)'
    )
    parser.add_argument(
        '--from-file',
        metavar='PATH',
        help='Read session from file'
    )
    parser.add_argument(
        '--output', '-o',
        metavar='PATH',
        help='Custom output path (default: ~/.claude/archives/YYYY/MM/YYYY-MM-DD_HHMM-session.md)'
    )
    parser.add_argument(
        '--quiet', '-q',
        action='store_true',
        help='Suppress output (only print archive path)'
    )

    args = parser.parse_args()

    # Determine input source
    session_text = None

    if args.from_clipboard:
        # Explicit clipboard request
        session_text = get_session_from_clipboard()
    elif args.from_file:
        # Explicit file input
        session_text = get_session_from_file(args.from_file)
    else:
        # Default: try auto-extraction first, then clipboard fallback
        if not args.quiet:
            print("Attempting auto-extraction from Claude Code session logs...", file=sys.stderr)

        # Try running extract_session.py
        try:
            script_dir = Path(__file__).parent.resolve()
            extractor = script_dir / 'extract_session.py'

            if not extractor.exists():
                raise FileNotFoundError(f"Extractor not found at: {extractor}")

            result = subprocess.run(
                [sys.executable, str(extractor), '--quiet'],
                capture_output=True,
                text=True,
                timeout=10
            )

            if result.returncode == 0 and result.stdout.strip():
                session_text = result.stdout
                if not args.quiet:
                    print("✅ Auto-extracted session successfully", file=sys.stderr)
            else:
                error_msg = f"Extractor failed (code {result.returncode})"
                if result.stderr:
                    error_msg += f": {result.stderr[:200]}"
                raise Exception(error_msg)

        except Exception as e:
            # Fallback to clipboard
            if not args.quiet:
                print(f"Auto-extraction failed: {e}", file=sys.stderr)
                print("Falling back to clipboard...", file=sys.stderr)
            try:
                session_text = get_session_from_clipboard()
            except Exception as clipboard_error:
                if not args.quiet:
                    print(f"Clipboard also failed: {clipboard_error}", file=sys.stderr)

    # Validate input
    if not session_text or not session_text.strip():
        print("Error: No session text found", file=sys.stderr)
        print("\nPlease provide input via:", file=sys.stderr)
        print("  --from-clipboard (copy session first)", file=sys.stderr)
        print("  --from-file <path>", file=sys.stderr)
        print("  stdin (pipe session text)", file=sys.stderr)
        sys.exit(1)

    # Check minimum size (avoid archiving empty/tiny sessions)
    if len(session_text) < 100:
        print("Warning: Session text is very short (< 100 chars)", file=sys.stderr)
        print(f"Content: {session_text[:50]}...", file=sys.stderr)
        response = input("Archive anyway? (y/N): ")
        if response.lower() != 'y':
            print("Archive cancelled", file=sys.stderr)
            sys.exit(0)

    # Archive it
    path, size, lines = archive_session(session_text, args.output)

    # Report results
    if args.quiet:
        print(path)
    else:
        print(f"✅ Session archived successfully!")
        print(f"   Path: {path}")
        print(f"   Size: {size:.1f} KB")
        print(f"   Lines: {lines:,}")
        print(f"\n💡 Search your archives:")
        print(f"   grep -r 'keyword' ~/.claude/archives/")


if __name__ == '__main__':
    main()
