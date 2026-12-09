# Running a command with a secret

```bash
PROTON_PASS_AGENT_REASON="<why, one line>" \
  SLACK_TOKEN=pass://claude-code/nexus-slack-personal-token/password pass-cli run -- <command>
```

- `PROTON_PASS_AGENT_REASON` → required by an agent session on every call that reads the vault; it lands in the vault's audit log, so it names the task, not the command.
- Reference → `pass://<vault>/<item title>/<field name>`, both as Proton shows them; the credential sits in `password`, other fields keep their own names, spaces and accents included — quote the whole assignment.
- Which item → the one the project's instructions name; none named → `pass-cli item list <vault>` lists the titles, take the one named for the tool.
- An instruction naming an UPPER_SNAKE name (`NEXUS_SLACK_PERSONAL_TOKEN`, `X__API_KEY`) → the item is its lowercase-hyphenated stem (`nexus-slack-personal-token`), the part after `__` its field.
- Several values → one `VAR=pass://…` assignment each, before the one `pass-cli run`.
- A command reading the value under another name → `sh -c 'export TARGET="$VAR"; <command>'` inside the `pass-cli run`.
- Is it set → `PROTON_PASS_AGENT_REASON=… VAR=pass://… pass-cli run -- sh -c '[ -n "$VAR" ] && echo "set, ${#VAR} chars" || echo unset'`; never print it.
