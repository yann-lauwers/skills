---
name: mail
description: "Reads, searches and drafts mail through the `mail` MCP server."
allowed-tools: mcp__mail__*
disable-model-invocation: true
---

# Mail

- A listing or a search carries `since`: a mailbox past 10,000 messages answers `query_too_broad` without it → widen the window step by step.
- An `email_id` is an IMAP UID, valid in its mailbox until the message moves → act on it right after the call that listed it.

## Draft

- Every email written here goes to the account's Drafts through `save_draft`; the user sends it.
