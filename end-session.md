## description: End session and archive transcript (FULLY AUTOMATIC)

Archive this Claude Code session for future reference.

**IMMEDIATE ACTION - NO QUESTIONS - NO MANUAL COPYING:**

When the user says "end session" or "/end-session", immediately execute this single command:

**Step 1: Archive the Session (Automatic Extraction!)**

```bash
python3 ~/.claude/skills/session-archiver/archive_session.py
```

That's it! The script automatically:
- Finds Claude Code session logs in `~/.claude/projects/`
- Extracts the current session
- Archives it to organized directory
- Falls back to clipboard only if auto-extraction fails

**No manual copying required!**

**Step 2: Report Results**

After archiving completes, report:
- Archive file path
- File size
- Line count

Example response:
```
Session archived to: ~/.claude/archives/2025/10/2025-10-23_2145-session.md (142 KB, 3,847 lines)
```

**Step 3: Close**

End with: "Session complete and archived. All conversation history preserved."

---

## Usage Notes

**For the User:**
- Copy the full session using Cmd+Shift+C (macOS) or Ctrl+Shift+C (Windows/Linux) before running `/end-session`
- Archives are stored in `~/.claude/archives/YYYY/MM/` directory
- Searchable with: `grep -r "keyword" ~/.claude/archives/`

**Troubleshooting:**
- If clipboard empty: Ask user to copy session first
- If script not found: Verify skill is installed at `~/.claude/skills/session-archiver/`
- If permission denied: Run `chmod +x ~/.claude/skills/session-archiver/archive_session.py`
