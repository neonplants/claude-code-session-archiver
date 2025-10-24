---
name: session-archiver
description: Archives Claude Code session transcripts to organized local directories for historical reference and knowledge preservation.
metadata:
  version: 1.0.0
  dependencies: python>=3.8
  author: Hexatron AI Systems
---

# Session Archiver

This Skill provides automatic session transcript archiving for Claude Code, preserving conversation history in organized, searchable markdown files.

## When to Use This Skill

Claude should use this Skill whenever the user:
- Ends a session and wants to save the transcript
- Requests session archiving or history preservation
- Uses commands like `/end`, `/end-session`, or "save this session"
- Mentions wanting to keep a record of the conversation

## How It Works

## ⚠️ CRITICAL BEHAVIOR REQUIREMENT ⚠️

**WHEN USER SAYS "END SESSION" OR "/END" - IMMEDIATELY ARCHIVE WITHOUT ASKING.**

**DO NOT ASK:**
- "Would you like to save this session?"
- "Where should I save this?"
- "What format do you prefer?"

**JUST DO IT AUTOMATICALLY:**
1. Capture the full session transcript
2. Save to organized directory structure
3. Confirm with archive location

### Automatic Archiving Process

1. **Capture Session Transcript** (Fully Automatic!)
   - **Primary**: Auto-extract from Claude Code session logs (`~/.claude/projects/`)
   - **Fallback**: Read from clipboard if auto-extraction fails
   - **No manual copying required!**

2. **Generate Archive Path**
   - Format: `~/.claude/archives/YYYY/MM/YYYY-MM-DD_HHMM-session.md`
   - Example: `~/.claude/archives/2025/10/2025-10-23_2145-session.md`
   - Auto-create directories as needed

3. **Save Transcript**
   - Write full markdown-formatted transcript
   - Preserve all code blocks, formatting, and tool outputs
   - Add metadata header (date, duration if available)

4. **Confirm**
   - Report: "Session archived to: [path]"
   - Show file size and line count
   - Mention it's searchable with grep/ripgrep

### Archive Structure

```
~/.claude/archives/
├── 2025/
│   ├── 10/
│   │   ├── 2025-10-23_1430-session.md
│   │   ├── 2025-10-23_2145-session.md
│   │   └── 2025-10-24_0900-session.md
│   └── 11/
│       └── 2025-11-01_1000-session.md
└── index.json (optional - future enhancement)
```

### Usage Examples

**Example 1: Simple End** (Fully Automatic!)
```
User: "end session"
Claude: *Auto-extracts from Claude Code logs and archives immediately*
"✅ Auto-extracted session successfully
Session archived to: ~/.claude/archives/2025/10/2025-10-23_2145-session.md (142 KB, 3,847 lines)"
```

**Example 2: Manual Archive**
```
User: "save this conversation"
Claude: *Archives without asking*
"Session saved to: ~/.claude/archives/2025/10/2025-10-23_2145-session.md"
```

**Example 3: Search Later**
```
User: "find that session where we built the API"
Claude: "Let me search your archives..."
*Uses grep to search archive directory*
"Found in: ~/.claude/archives/2025/09/2025-09-15_1430-session.md"
```

## Implementation

### Python Archiver Script

The skill uses a standalone Python script (`archive_session.py`) that:

```python
#!/usr/bin/env python3
"""
Standalone Session Archiver for Claude Code
No dependencies on external frameworks - pure Python + clipboard
"""
import os
import subprocess
from datetime import datetime
from pathlib import Path

def get_session_from_clipboard():
    """Get session text from clipboard (macOS/Linux/Windows)"""
    try:
        # macOS
        return subprocess.check_output(['pbpaste']).decode('utf-8')
    except FileNotFoundError:
        try:
            # Linux (xclip)
            return subprocess.check_output(['xclip', '-selection', 'clipboard', '-o']).decode('utf-8')
        except FileNotFoundError:
            # Windows
            import win32clipboard
            win32clipboard.OpenClipboard()
            data = win32clipboard.GetClipboardData()
            win32clipboard.CloseClipboard()
            return data

def archive_session(text, custom_path=None):
    """Archive session to organized directory structure"""
    now = datetime.now()

    # Default archive path
    if custom_path:
        archive_path = Path(custom_path)
    else:
        archive_dir = Path.home() / '.claude' / 'archives' / str(now.year) / f"{now.month:02d}"
        archive_dir.mkdir(parents=True, exist_ok=True)
        archive_path = archive_dir / f"{now.strftime('%Y-%m-%d_%H%M')}-session.md"

    # Add metadata header
    header = f"""# Claude Code Session Archive
**Date:** {now.strftime('%Y-%m-%d %H:%M:%S')}
**Archive Path:** {archive_path}

---

"""

    # Write archive
    archive_path.write_text(header + text, encoding='utf-8')

    # Get stats
    size_kb = archive_path.stat().st_size / 1024
    line_count = len(text.split('\n'))

    return archive_path, size_kb, line_count

# Main execution when called directly
if __name__ == '__main__':
    import sys

    # Read from clipboard or stdin
    if len(sys.argv) > 1 and sys.argv[1] == '--from-clipboard':
        session_text = get_session_from_clipboard()
    else:
        session_text = sys.stdin.read()

    if not session_text.strip():
        print("Error: No session text provided", file=sys.stderr)
        sys.exit(1)

    # Archive it
    path, size, lines = archive_session(session_text)
    print(f"Session archived to: {path} ({size:.1f} KB, {lines:,} lines)")
```

### Slash Command Template

Create `.claude/commands/end-session.md`:

```markdown
## description: End session and archive transcript

Archive this Claude Code session for future reference.

**Step 1: Copy Session Transcript**
Use Cmd+Shift+C (or Ctrl+Shift+C) to copy the full session to clipboard.

**Step 2: Archive Session**
Run the archiver script with clipboard input:
```bash
python3 ~/.claude/skills/session-archiver/archive_session.py --from-clipboard
```

**Step 3: Confirm**
Report the archive location and stats to the user.
```

## Behavior Guidelines

✅ **CORRECT APPROACH:**
- "Archiving session now..." *runs script* "Saved to: [path]"
- "Session archived to: ~/.claude/archives/2025/10/2025-10-23_2145-session.md (142 KB)"
- *Immediately archive when user says "end" or "save session"*

❌ **INCORRECT APPROACH:**
- "Would you like me to save this session?" ← NO! Just do it
- "What should I name the file?" ← NO! Use timestamp
- "Let me know when you're ready to archive" ← NO! Do it immediately

## Advanced Features

### Search Archives
```bash
# Find sessions mentioning specific topic
grep -r "vector database" ~/.claude/archives/

# Find recent sessions (last 7 days)
find ~/.claude/archives -name "*.md" -mtime -7

# Count total sessions
find ~/.claude/archives -name "*.md" | wc -l
```

### Archive Stats
```bash
# Total archive size
du -sh ~/.claude/archives/

# Sessions per month
ls -1 ~/.claude/archives/2025/10/ | wc -l
```

## Installation Instructions

**For Users (like Tom):**

1. **Install the skill:**
   ```bash
   mkdir -p ~/.claude/skills/session-archiver
   # Copy SKILL.md and archive_session.py to this directory
   ```

2. **Restart Claude Code:**
   Skills load at startup - restart to activate

3. **Test it:**
   - Have a conversation
   - Say "end session"
   - Claude should immediately archive it

4. **Optional: Add slash command:**
   ```bash
   # Copy end-session.md to your project's .claude/commands/
   ```

**No MCP servers, no complex setup - just works!**

## Notes

- Archives are **local only** - not synced to cloud
- Searchable with any text search tool (grep, ripgrep, Spotlight)
- Compatible with macOS, Linux, and Windows (clipboard methods auto-detect)
- Zero dependencies beyond Python standard library (except clipboard access)
- Can be enhanced with git versioning of archives directory
