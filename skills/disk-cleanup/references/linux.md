# Linux

## Areas

- System → `/var/log` and the journal (`journalctl --disk-usage`), `/var/cache/apt`, `/var/crash`, `/var/lib/snapd` (disabled revisions: `snap list --all`), `/var/lib/docker` and `/var/lib/containerd`, kernels other than `uname -r` and the newest installed (`apt-get -s autoremove`).

## Added to the common areas

- Toolchains and builds → `~/.local/share/pnpm/store`.
- Temp → `/tmp`, its session scratchpads `/tmp/claude-<uid>`, `/var/tmp`; the age at which the system clears each: `systemd-tmpfiles --cat-config | grep -E '^[a-zA-Z!]+ /(var/)?tmp '`.
- Explorer → `~/snap`, `~/.local/share/Trash`, a deleted file a process still holds open (`lsof +L1`).
- In use → a systemd unit runs from it: `systemctl --user list-units --state=running`, and the same without `--user`.
- Dry runs → `apt-get -s autoremove`.

## Gap between volume used and scanned

Folders only root reads, and deleted files still held open.

## Cleaning

- Root-owned space → the owner runs each on its own `!` line, where `sudo` can prompt: `sudo journalctl --vacuum-size=<size>`, `sudo apt-get clean`, `sudo apt-get autoremove --purge`.
