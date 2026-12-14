---
name: mail
description: "Reads, searches and drafts email through the `mail` MCP server. Use when checking a mailbox, finding or reading a message, or writing, replying to or forwarding an email; also when the `mail` server is missing or an account is added."
---

# Mail

Needs an IMAP app password, one per account.

- A listing or a search carries `since`, an ISO-8601 datetime with its zone: a mailbox past 10,000 messages answers `query_too_broad` without it → widen the window step by step.
- An `email_id` is an IMAP UID, valid in its mailbox until the message moves → act on it right after the call that listed it.

## Draft

- Before writing an email → `references/drafting.md`.

## Setup

- The `mail` server missing from the session, or an account to add → `references/setup.md`.
