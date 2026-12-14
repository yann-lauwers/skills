---
name: mail
description: "Reads, searches and drafts email through the mail MCP servers, one per provider. Use when checking a mailbox, finding or reading a message, or writing, replying to or forwarding an email; also when a mail server is missing or an account is added."
---

# Mail

- Accounts → `list_available_accounts` on `mail-imap`, `list-accounts` on `mail-microsoft`; an address is served by the server that lists it.
- The account to read or write from → the one the request names; a reply or a forward → the account that received the original; neither → the default the host's instructions name; none → ask.
- Before calling an account's tools → its server's file: `mail-imap` → `references/imap.md` · `mail-microsoft` → `references/microsoft.md`.

## Draft

- Before writing an email → `references/drafting.md`.

## Setup

- A mail server missing from the session, or an account to add → `references/setup.md`.
