# The `mail-imap` server

- A listing or a search carries `since`, an ISO-8601 datetime with its zone: a mailbox past 10,000 messages answers `query_too_broad` without it → widen the window step by step.
- An `email_id` is an IMAP UID, valid in its mailbox until the message moves → act on it right after the call that listed it.
- A draft → `save_draft` with the account's `account_name`; the body as HTML → `html: true`.
- A reply → `in_reply_to` the original's `message_id`, `references` the original's `references` followed by its `message_id`; `save_draft` quotes nothing → quote the passage the reply answers.
