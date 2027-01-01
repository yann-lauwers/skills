# `mail-imap`

- **Write**: `save_draft`. A reply passes `in_reply_to` and `references`, and quotes the passage it answers. A forward carries the original's text and attachments.
- **Send**: `send_draft`, with the `revision` that `get_emails_content` returns.
- **Delete**: `move_emails` to the trash mailbox that `list_mailboxes` shows.
- **Search**: pass `since`, and widen it before you say a message does not exist.
