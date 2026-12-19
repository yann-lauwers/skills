# Handlers this layer runs beside but does not own

## Plugins — wired by the harness

- The enabled set is `enabledPlugins` in `~/.claude/settings.json`; `claude plugin list --json` gives each plugin's `installPath`, and its handlers are in `<installPath>/hooks/hooks.json`.
- A plugin's handlers appear in no `settings.json` entry and write no decision row, so nothing here records what they decided; review what a plugin ships before enabling it.

## Orca — not wired

- Orca's entries were dropped from `~/.claude/settings.json`; an Orca install that writes them again shows as a diff in the home repo (`git -C ~/.home.git diff`), and is reverted there.

## The `codex-local-instructions` plugin — installed in Codex alone as `codex-local-instructions@yannlauwers`, from `plugins/codex-local-instructions/`

- A plugin of its own, so the Codex-only handler stays visible apart from the Claude Code ones; it logs to the shared `hook-decisions.jsonl` through its copies of `lib/hook_decisions.py` and `lib/hook_run.py`, rows marked `provider: codex`.

| id | component | event | fires when | class | rollout |
| --- | --- | --- | --- | --- | --- |
| `codex-local-instructions` | `plugins/codex-local-instructions/hooks/codex-local-instructions.py` | SessionStart (startup\|clear\|compact\|fork) | a Codex session starts, clears, compacts or forks in a folder whose git root — the tree itself, in a worktree — holds a non-empty `AGENTS.local.md`, or `~/.agents/AGENTS.local.md` is non-empty: it injects each as `additionalContext`, global first, since Codex loads only `AGENTS.md` and `AGENTS.override.md`. Codex alone, told by `PLUGIN_ROOT`; Claude Code passes silent, reaching both through `@` imports in `~/.claude/CLAUDE.md` and `CLAUDE.local.md` | WARN | `ENFORCING` — `injected`, `detail` carrying `bytes=`, `files=` and `source=`; above Codex's ~2,500-token hook-output cap, Codex saves the text to a file and injects a preview |

## The `antigravity-local-instructions` plugin — installed in Antigravity alone, from `plugins/antigravity-local-instructions/`

- Native Antigravity plugin (`plugin.json` and `hooks.json` at the plugin root, not in `.claude-plugin/marketplace.json`), logging to the shared `hook-decisions.jsonl` through its copies of `lib/hook_decisions.py` and `lib/hook_run.py`, rows marked `provider: antigravity`.

| id | component | event | fires when | class | rollout |
| --- | --- | --- | --- | --- | --- |
| `antigravity-local-instructions` | `plugins/antigravity-local-instructions/hooks/antigravity-local-instructions.py` | SessionStart | an Antigravity session starts in a folder whose git root — the tree itself, in a worktree, else `cwd` — holds a non-empty `AGENTS.local.md`, or `~/.agents/AGENTS.local.md` is non-empty: it injects each via `injectSteps[].systemMessage`, global first, since Antigravity loads only `AGENTS.md` and `GEMINI.md` | WARN | `ENFORCING` — `injected`, `detail` carrying `bytes=` and `files=`; silent (`{}`) when neither file has content |
