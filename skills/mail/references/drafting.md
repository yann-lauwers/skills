# Drafting an email

- Every email goes to the account's Drafts through `save_draft`; the user sends it.
- The sender identity → its account in `list_available_accounts`; absent → say so and draft nothing.
- Subject → a short noun phrase naming the purpose; a reply → `Re: <original subject>`, one `Re:`.
- One salutation line, one closing line, then the name alone.
- A reply → `in_reply_to` the original's `message_id`, `references` the original's `references` followed by its `message_id`; `save_draft` quotes nothing → quote the passage the reply answers.
- Two or more items → a list, the body as HTML (`html: true`) in `<p>` and `<ul>`/`<li>`, naming no font; one item stays in the sentence.
- One self-contained message.
- An identifier the recipient routes the mail by → on its own line, beside the ask it belongs to.
- Name each attachment in the body.
