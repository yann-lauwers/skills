---
name: proton
description: "Proton Pass vault conventions: running a command with a secret, the spec for an item the user creates or changes, and the agent session and token."
disable-model-invocation: true
---

# Proton

- The vault → the one the host's instructions name; it holds every tooling credential, so an item's title is global.
- The agent's access is read-only by decision: the user makes every change in the Proton Pass app.
- `pass-cli` answers from `PROTON_PASS_SESSION_DIR`, which the host's settings set to the agent's session — a PAT scoped to the vault; unset → stop: bare, it answers from the user's full-account login over every vault.
- A value reaches a command only through `pass-cli run`, which masks it in the output; reading it any other way is refused by the `secret-value-read` hook.

| Case | Read |
| --- | --- |
| Running a command that needs a secret | `references/run.md` |
| A credential that has to exist or change | `references/item-spec.md` |
| The session expired, or the agent token expiring or renewed | `references/agent-token.md` |
