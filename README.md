# Session Archiver Skill for Claude Code

**Automatically archive your Claude Code sessions for historical reference and knowledge preservation.**

## What It Does

- 🤖 **Fully automatic** - no manual copying required!
- 📁 Saves session transcripts to organized directories (`~/.claude/archives/YYYY/MM/`)
- 🕒 Automatic timestamped filenames
- 🔍 Searchable with grep/ripgrep
- 🌐 Cross-platform (macOS, Linux, Windows)
- 🚀 Zero dependencies (pure Python)
- ⚡ One command to archive: just say "end session"

## Installation

### Quick Install (3 steps)

1. **Create the skill directory:**
   ```bash
   mkdir -p ~/.claude/skills/session-archiver
   ```

2. **Copy the skill files:**
   ```bash
   # Copy these 4 files to ~/.claude/skills/session-archiver/:
   # - SKILL.md (skill definition)
   # - archive_session.py (archiving script)
   # - extract_session.py (auto-extractor - NEW!)
   # - end-session.md (optional slash command)
   ```

3. **Make script executable:**
   ```bash
   chmod +x ~/.claude/skills/session-archiver/archive_session.py
   ```

4. **Restart Claude Code**
   Skills load at startup - restart to activate.

### Verify Installation

```bash
# Check skill is installed:
ls -la ~/.claude/skills/session-archiver/

# Test the script:
echo "Test session" | python3 ~/.claude/skills/session-archiver/archive_session.py

# Should see: "Session archived to: ~/.claude/archives/..."
```

## Usage

### Method 1: Natural Language (Recommended)

Just say:
- "end session"
- "save this session"
- "archive this conversation"

Claude will automatically archive using the skill.

### Method 2: Manual Script (Automatic!)

```bash
# Just run it - auto-extracts from Claude Code logs:
python3 ~/.claude/skills/session-archiver/archive_session.py

# From file (if needed):
python3 ~/.claude/skills/session-archiver/archive_session.py --from-file session.txt

# Custom output path:
python3 ~/.claude/skills/session-archiver/archive_session.py --output ~/my-archive.md

# Force clipboard method (if auto-extraction fails):
python3 ~/.claude/skills/session-archiver/archive_session.py --from-clipboard
```

### Method 3: Slash Command (Optional)

Copy `end-session.md` to your project's `.claude/commands/` directory, then use:
```
/end-session
```

## Archive Structure

Sessions are automatically organized by year and month:

```
~/.claude/archives/
├── 2025/
│   ├── 10/
│   │   ├── 2025-10-23_1430-session.md
│   │   ├── 2025-10-23_2145-session.md
│   │   └── 2025-10-24_0900-session.md
│   └── 11/
│       └── 2025-11-01_1000-session.md
```

## Searching Archives

```bash
# Find sessions mentioning a topic:
grep -r "API development" ~/.claude/archives/

# Recent sessions (last 7 days):
find ~/.claude/archives -name "*.md" -mtime -7

# Count total sessions:
find ~/.claude/archives -name "*.md" | wc -l

# Archive size:
du -sh ~/.claude/archives/
```

## Advanced Tips

### Add to Git (Optional)

Track your session archives with version control:

```bash
cd ~/.claude/archives
git init
git add .
git commit -m "Session archives"

# Optional: Add remote for backup
git remote add origin <your-repo-url>
git push -u origin main
```

### Integration with Hexatron-style Systems

If you're building a multi-agent system like Hexatron, you can:

1. Share archives across agents using symlinks
2. Add per-agent archive directories
3. Create advancement events when sessions are archived
4. Build search indices over archives

Example multi-agent structure:
```bash
~/.claude/archives/
├── hexatron/
├── agent-1/
├── agent-2/
└── shared/
```

### Automation Scripts

**Daily archive summary:**
```bash
#!/bin/bash
# Count today's sessions
TODAY=$(date +%Y-%m-%d)
COUNT=$(find ~/.claude/archives -name "${TODAY}*.md" | wc -l)
echo "Sessions today: $COUNT"
```

**Weekly cleanup (optional):**
```bash
# Archive sessions older than 90 days to compressed storage
find ~/.claude/archives -name "*.md" -mtime +90 -exec gzip {} \;
```

## Troubleshooting

### Clipboard Not Working

**Linux:**
Install clipboard tools:
```bash
sudo apt-get install xclip
# or
sudo apt-get install xsel
```

**Windows (WSL):**
Ensure PowerShell is accessible:
```bash
powershell.exe -command "Get-Clipboard"
```

### Permission Denied

Make script executable:
```bash
chmod +x ~/.claude/skills/session-archiver/archive_session.py
```

### Skill Not Loading

1. Verify files are in correct location: `~/.claude/skills/session-archiver/`
2. Check `SKILL.md` has correct YAML frontmatter
3. Restart Claude Code completely (quit and relaunch)

## For Tom

Hey Tom! 👋

To get this working:

1. **Create the directory:**
   ```bash
   mkdir -p ~/.claude/skills/session-archiver
   ```

2. **I'll send you 4 files** (or you can copy from the Hexatron repo):
   - `SKILL.md` (skill definition)
   - `archive_session.py` (main archiver)
   - `extract_session.py` (auto-extractor - **this is the magic!**)
   - `end-session.md` (optional slash command)

3. **Make scripts executable:**
   ```bash
   chmod +x ~/.claude/skills/session-archiver/*.py
   ```

4. **Restart Claude Code**

5. **Test it:**
   - Have a conversation
   - Say "end session"
   - Claude auto-extracts from logs and archives it
   - **No copying required!**

That's it! No MCP servers, no manual copying, no complex setup. Just drop in the files and restart.

## License

MIT License - Feel free to use, modify, and share!

## Credits

Created by Hexatron AI Systems for the Claude Code community.

Inspired by the Hexatron ecosystem's session management system, simplified for universal use.
