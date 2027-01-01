# Research briefs

One Sonnet agent per area, all dispatched in one message. Each brief carries `<scratch>` (the session scratchpad holding `tree.txt` and `scan.txt`), today's date, the system's name, and from the system's reference the lines added to its area, "In use" and "Dry runs".

## Shared preamble — every brief opens with it

```
Skills: none

Read-only disk research on this <system> machine. Delete, move, prune, uninstall and kill nothing; write files only under <scratch>/agents/. Machine load runs high: targeted `du -sk`, `find -maxdepth`, `stat`, never a whole-disk walk. Dry-run flags only (`pnpm store status`, `docker system df`, and <the system's dry runs>).

The size map is <scratch>/tree.txt (one row per folder ≥1 GB; GB = total, other = files outside its 1 GB+ subfolders) and the raw `du` lines are <scratch>/scan.txt. Start from the rows in your area, then drill below 1 GB where the small pieces add up.

The owner's bar: rebuildable, temporary, duplicated, superseded, or untouched for over a month and not in use → candidate.

In use → a process has its cwd inside (`lsof -d cwd -Fn`), a Claude session's transcript ~/.claude/projects/*/<uuid>.jsonl changed in the last few hours, a live service (Postgres, a dev server) holds it, or <the system's in-use check>.

GB → what the delete frees: a file with hard links elsewhere (pnpm's `node_modules` and store) frees nothing until its last link goes.

Return a table, largest first: path | GB | what it is | why deletable (the evidence: dates, PR state, nothing running, nothing referencing it) | what is lost and how it comes back | the exact command that clears it | confidence. Then what you checked and kept, with the reason. Absolute paths, exact sizes.
```

## Areas

- Agent tools → `~/.claude` (transcripts split by age, by working directories that no longer exist, subagents, `tool-results`), `~/.claude-swap-backup`, `~/.codex`, `~/.cursor`, `~/.cmuxterm`.
- Toolchains and builds → `~/.cache`, `~/.local/share`, `~/.rustup`, `~/.nvm`, `~/.npm`, the pnpm store (which store version the pinned pnpm uses), and every `target`, `.build`, `.turbo`, `.zig-cache`, `node_modules`, `log` inside `~/Code` repos.
- Temp, worktrees and evidence → the system's temp folders and their session scratchpads `claude-<uid>/<project>/<session-uuid>`; a temp folder with a large "other" → its entries grouped by name prefix, each family with its count, size, newest date and the code that creates it; every worktree `git worktree list` gives in each repo under `~/Code` (branch, PR state through `gh pr list --state all --head <branch>`, dirty files, commits on no remote, process inside, and the rebuildable parts inside a live one), and evidence media older than a month — screenshots, videos, traces — wherever it sits, saying whether git tracks it.
- Explorer → anything the size map shows that no other area claims, and anything outside code: media libraries, VM and container disks, mail, downloads, a folder nobody has named before; follow the bytes wherever they lead, and report what fills the gap between volume used and scanned when it can be reached.
