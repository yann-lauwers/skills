# The agent session and token

- The session expired — `pass-cli info` exits non-zero, or a call answers "requires an authenticated client" → `scripts/pass-login`, then retry once; it reads the token from the macOS Keychain item `proton-pass-agent-pat`, or on Linux from `~/.config/proton-pass-agent/pat`, and never prints it.
- It fails on exit 4 → the token is missing: ask the user to store it there.
- The token expires, one year at most → the user runs `pass-cli agent renew <agent> --expiration <1h|1d|1w|1m|3m|6m|1y>` from their own session; `pass-cli agent list` names the agent.
- The new token → the Keychain item or the file above, never an item in the vault it unlocks.
