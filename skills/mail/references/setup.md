# Setting up the `mail` server

- Install → `uv tool install mcp-email-server==1.20.2`.
- Register it as `mail`, `mcp-email-server stdio` wrapped in the machine's secret-injection command: an MCP entry's `env` passes strings as written.
- One account → env vars; two or more → `~/.config/mcp-email-server/config.toml`, one `[[emails]]` block each.
- Per account: `MCP_EMAIL_SERVER_ACCOUNT_NAME`, `MCP_EMAIL_SERVER_EMAIL_ADDRESS`, `MCP_EMAIL_SERVER_FULL_NAME`, `MCP_EMAIL_SERVER_USER_NAME`, `MCP_EMAIL_SERVER_IMAP_HOST`, `MCP_EMAIL_SERVER_PASSWORD` (the app password); no `MCP_EMAIL_SERVER_SMTP_HOST`, so nothing can be sent.
- Always:
  - `MCP_EMAIL_SERVER_ALLOWED_MUTATIONS=draft`.
  - `MCP_EMAIL_SERVER_ALLOWED_RECIPIENTS=*` — empty refuses any draft carrying a recipient.
  - `MCP_EMAIL_SERVER_REPORT_BLOCKED_MUTATIONS=true` — the default answers a refused write as a success.
- iCloud → `imap.mail.me.com`, and `MCP_EMAIL_SERVER_DRAFTS_MAILBOX=Drafts`: its Drafts carries no special-use flag.
- Outlook.com and Microsoft 365 → unsupported: their IMAP is OAuth2-only.
- Done when `list_emails_metadata` with a `since` returns messages and `list_mailboxes` shows the Drafts mailbox.
