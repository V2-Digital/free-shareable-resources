# Claude Code Status Line

A small shell script that adds a live status line to the Claude Code CLI. It shows the model in use, the session cost, the elapsed time and how much of the context window remains.

Teams that can see cost and context while they work make better decisions about when to compact, start a fresh session or switch models.

```text
[Opus 5.5] 💰 $1.42 | ⏱️ 12m 8s | 🧠 63% left
```

## What It Shows

| Field | Source in the session JSON | Notes |
|---|---|---|
| Model | `model.display_name` | The model handling the session |
| Cost | `cost.total_cost_usd` | Estimated session cost in USD, rounded to cents |
| Duration | `cost.total_duration_ms` | Elapsed session time in minutes and seconds |
| Context left | `context_window.remaining_percentage` | Hidden until Claude Code reports a value |

## Requirements

- Claude Code CLI
- Bash
- [`jq`](https://jqlang.org/) for parsing JSON (`brew install jq` on macOS)

## Installation

1. Copy `statusline.sh` into your Claude Code config directory and make it executable:

   ```bash
   cp statusline.sh ~/.claude/statusline.sh
   chmod +x ~/.claude/statusline.sh
   ```

2. Add a `statusLine` entry to `~/.claude/settings.json`:

   ```json
   {
     "statusLine": {
       "type": "command",
       "command": "~/.claude/statusline.sh"
     }
   }
   ```

3. Start a new Claude Code session. The status line appears below the prompt.

To use the status line in a single project only, place the script in that project's `.claude/` folder and add the same entry to `.claude/settings.json` in the project.

## How It Works

Claude Code runs the script each time the session updates and passes session data to it as JSON on stdin. The script reads the fields above with `jq` and prints one line. Claude Code displays whatever the script writes to stdout.

To add or change fields, edit the `jq` lookups and the final `echo` line. The documentation lists every field available in the JSON input.

## Further Reading

- [Claude Code status line documentation](https://code.claude.com/docs/en/statusline)
