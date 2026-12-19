---
name: proton
description: "Proton Pass vault conventions: running a command with a secret, the spec for an item the user creates or changes, and the agent session and token."
disable-model-invocation: true
---

# Proton

- The vault → the one the host's instructions name; it holds every tooling credential, so an item's title is global.
- The agent's access is read-only by decision: the user makes every change in the Proton Pass app.
- `pass-cli` answers from its default session: each host's own agent PAT, scoped to the vault, using the default `keyring` key provider (macOS Keychain on macOS, Linux kernel keyring on Linux; avoid `fs`).
- A value reaches a command only through `pass-cli run`, which masks it in the output; reading it any other way is refused by the `secret-value-read` hook.

| Case | Read |
| --- | --- |
| Running a command that needs a secret | `references/run.md` |
| A credential that has to exist or change | `references/item-spec.md` |
| The session expired, or the agent token expiring or renewed | `references/agent-token.md` |
