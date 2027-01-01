---
name: mail
description: "Reads, searches, drafts and sends email."
disable-model-invocation: true
---

# Mail

An email is **one draft**, from request to outcome. The user's word moves it:

- **Write**: store it in Drafts, show it, and stop there.
- **Send**: send that draft, never a copy of it.
- **Delete**: move that draft to the trash.

Load the `voice` skill for the wording. A number the recipient files by goes on its own line.

## Account

Use the account the request names; for a reply or a forward, the one that received the original; otherwise the default in the host's instructions.

Then read the file of the server that lists it:

- `mail-imap` → [imap.md](references/imap.md)
- `mail-microsoft` → [microsoft.md](references/microsoft.md)
- neither → [setup.md](references/setup.md)
