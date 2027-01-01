# Setting up the mail servers

## `mail-imap` — any IMAP mailbox with an app password (iCloud, Gmail, Fastmail…)

- Install → `uv tool install mcp-email-server==1.23.0`.
- Register it → the `mail` plugin: `claude plugin install mail@yannlauwers --scope user` · `codex plugin add mail@yannlauwers` · `agy plugin install ~/Code/skills/plugins/mail`; its launcher renews an expired Proton agent session, then runs `pass-cli run -- mcp-email-server stdio`.
- The account → `~/.config/mail-imap/env`, mode 600, one `NAME=value` per line; the password as `MCP_EMAIL_SERVER_PASSWORD=pass://<vault>/<item>/<field>`, never its value.
- One account → the env file; two or more → `~/.config/mcp-email-server/config.toml`, one `[[emails]]` block each, its `password` plaintext or `keyring`; the env account joins them.
- Env vars and TOML count only in `legacy` mode. `mcp-email-server ui` switches the server to `managed`, and the env account vanishes. Back → `mcp-email-server config select legacy`, then restart the server.
- Per account: `MCP_EMAIL_SERVER_ACCOUNT_NAME`, `MCP_EMAIL_SERVER_EMAIL_ADDRESS`, `MCP_EMAIL_SERVER_FULL_NAME`, `MCP_EMAIL_SERVER_USER_NAME`, `MCP_EMAIL_SERVER_IMAP_HOST`, `MCP_EMAIL_SERVER_SMTP_HOST`, `MCP_EMAIL_SERVER_SMTP_PORT`, `MCP_EMAIL_SERVER_PASSWORD` (the app password).
- Always:
  - `MCP_EMAIL_SERVER_ALLOWED_MUTATIONS=draft,send,organize,delete` and `MCP_EMAIL_SERVER_ACCOUNT_ALLOWED_MUTATIONS=draft,send,organize,delete`.
  - `MCP_EMAIL_SERVER_ALLOWED_RECIPIENTS=*` — empty refuses any draft or mail carrying a recipient.
  - `MCP_EMAIL_SERVER_REPORT_BLOCKED_MUTATIONS=true` — the default answers a refused write as a success.
  - `MCP_EMAIL_SERVER_ENABLE_ATTACHMENT_DOWNLOAD=true` and `MCP_EMAIL_SERVER_ENABLE_ATTACHMENT_CONTENT=true`.
- `send_email`, `forward_email` and `delete_emails` stay blocked, before those rights are granted: Codex and Antigravity by the plugin, Claude Code by `permissions.deny` in `~/.claude/settings.json`, as `mcp__plugin_mail_mail-imap__<tool>`.
- Port 587 → `MCP_EMAIL_SERVER_SMTP_START_SSL=true` and `MCP_EMAIL_SERVER_SMTP_SSL=false`: `SMTP_SSL` defaults to `true`, and both on fails with "start_tls and use_tls options are not compatible".
- iCloud → `imap.mail.me.com`, `smtp.mail.me.com:587`, and `MCP_EMAIL_SERVER_DRAFTS_MAILBOX=Drafts`: its Drafts carries no special-use flag.
- Done when `list_emails_metadata` with a `since` returns messages, `list_mailboxes` shows the Drafts mailbox, and a draft to your own address leaves with `send_draft` and arrives.

## `mail-microsoft` — Outlook.com and Microsoft 365, whose IMAP takes OAuth2 only

- Install → `npm i -g @softeria/ms-365-mcp-server@0.205.1`.
- Register it as `mail-microsoft`: `ms-365-mcp-server --enabled-tools '<tools>'`, env `MS365_MCP_USE_KEYTAR=0`.
- `<tools>` → `^(list-mail-messages|list-mail-folders|list-mail-folder-messages|get-mail-message|read-mail-text|list-mail-attachments|get-mail-attachment-content|create-draft-email|create-reply-draft|create-reply-all-draft|create-forward-draft|update-mail-message|add-mail-attachment)$` — no send tool, so the token holds `Mail.ReadWrite` alone.
- An account to add → `MS365_MCP_USE_KEYTAR=0 ms-365-mcp-server --enabled-tools '<tools>' --login` in the background; hand the user its URL and code, which expire in 15 minutes.
- `Need admin approval` at sign-in → the tenant's admin consents to the app, or registers the tenant's own app → `MS365_MCP_CLIENT_ID` and `MS365_MCP_TENANT_ID`.
- An Outlook.com account → `MS365_MCP_TENANT_ID=consumers`: on the default `common` its session dies within the hour.
- Done when `list-accounts` names the address and `list-mail-messages` with `top: 1` returns a message.
