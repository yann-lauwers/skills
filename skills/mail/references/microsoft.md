# The `mail-microsoft` server

- Two or more accounts signed in → every call carries `account`, the address.
- A reply or a forward → `create-reply-draft`, `create-reply-all-draft` or `create-forward-draft` on the original's `messageId`: Microsoft threads it and quotes the original.
- Reading several messages → `read-mail-text`: it strips the quoted history and the tracking links.
