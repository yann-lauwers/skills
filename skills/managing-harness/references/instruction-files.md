# Instruction files

- The instructions live in `AGENTS.md`, so every assistant reads one file; `CLAUDE.md` holds `@AGENTS.md` and, below it, only what Claude Code alone acts on — a hook, a slash command, a `.claude/` path.
- The local pair: `AGENTS.local.md` holds the instructions; Claude Code loads it through `CLAUDE.local.md` (`@AGENTS.local.md`), Codex and Antigravity through their `*-local-instructions` plugin.
- User level: `~/.claude/CLAUDE.md` imports `~/.agents/AGENTS.md` then `~/.agents/AGENTS.local.md`; `~/.codex/AGENTS.md` and `~/.gemini/AGENTS.md` link to `~/.agents/AGENTS.md`, and their plugin injects the local one.
- A repo entered below the session's starting folder → no tool loads its files; the `AGENTS.md` above says to read them.
- A line naming a reference doc → the basics sit beside the pointer; never a bare pointer, never the doc's depth grown into the file.
- A subject invisible while it acts — a tool that rewrites commands or switches identity → its basics go in the `AGENTS.md` at the level the tool is wired.
