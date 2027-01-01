# macOS

## Areas

- Library → `~/Library`: data of uninstalled apps (`/Applications`, `~/Applications`), Electron and browser caches of closed apps, updater downloads, superseded tool versions, leaked build folders, VM images, iOS backups, old profiles; privacy-protected folders listed as unreadable, never forced.

## Added to the common areas

- Toolchains and builds → `~/Library/pnpm/store`, `/opt/homebrew`, `DerivedData`.
- Temp → `/private/tmp`, its session scratchpads `/private/tmp/claude-<uid>`, `/private/var/folders`.
- Explorer → iCloud placeholders, OrbStack and other VM disks.
- In use → an app runs: `pgrep -x <App>`.
- Dry runs → `brew cleanup -n`.

## Gap between volume used and scanned

Local snapshots, and the folders privacy protection hides.

## Cleaning

- Duplicate trees that must stay readable → `python3 -I <skill>/scripts/clone_dedupe.py <dirs…>`, then again with `--apply`; files become APFS clones sharing blocks, every path and byte kept.
- Time Machine local snapshots pin every deleted byte until thinned → after the deletes, the owner runs `! sudo tmutil thinlocalsnapshots / 999999999999 4` on its own line, where `sudo` can prompt.
