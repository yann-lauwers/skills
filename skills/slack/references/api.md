# Slack Web API — how we call it

- A method's own shape → https://api.slack.com/methods.

## Endpoint + auth

- `${CLAUDE_SKILL_DIR}/scripts/slack-api <method> "$PAYLOAD"` POSTs to `https://slack.com/api/<method>` as `application/json; charset=utf-8`; the charset carries non-ASCII content.
- It prints the response; `ok` not true → exit 1, `{ok, error}` on stderr · no readable response → exit 3 · key unset → exit 4.
- Build every JSON body with `jq -nc`, never with shell-escaped text.
- Every call takes this form:

```bash
RESP=$("${CLAUDE_SKILL_DIR}/scripts/slack-api" <method> "$PAYLOAD")
printf '%s' "$RESP" | jq -c '{ok, error}'
```

## Method traps

- `chat.postMessage` → set `text` beside `blocks`, as the notification and screen-reader fallback · a thread reply takes the parent's `ts` as `thread_ts` · `chat.update` is unwired · `chat.delete` runs only on the user's yes to the duplicate offer in § Error handling.
- `conversations.list` → `types` defaults to `public_channel`; name `private_channel,mpim,im` to see the rest.
- `users.list` → returns deactivated members, bots and app users; humans only → `deleted: false` and `is_bot: false`.
- `conversations.history` → the token's user or bot must be a member of the channel, else `not_in_channel`.

## File upload

- `files:write` sits on the user token and the bot token separately → confirm it on the one in use.

## Table block

- The only real grid in a message: a `table` block in `blocks` — `rows` (the first row the header), each cell `{type: "raw_text"|"raw_number"|"rich_text", text}`, optional `column_settings` per column (`align`, `is_wrapped`).
- Limits → ≤100 rows · ≤20 columns · ≤10,000 chars across all cells; over any → upload a snippet (`cookbook/upload-file.md`) or post a Canvas.

## Error handling

- `ok: false` → surface `error` verbatim; never retry blind, each code takes its own action.
- A response that could not be read (exit 3) → the write may have landed: read `conversations.history` on the target first. Absent → retry, an upload reusing its `file_id` · present once → report its `ts`, no second send · present twice → tell the user and offer `chat.delete` on the duplicate's `ts`.
- `invalid_auth` / `not_authed` / `token_revoked` → ask the user to reinstall the bot's app (`references/config.md`) and refresh the matching key.
- `missing_scope`, often with a `needed` field → ask the user to add the scope on the bot's app (`references/config.md`) and reinstall.
- `not_in_channel` / `channel_not_found` → the token's user or bot is not in the channel: the bot → ask the user to `/invite @<handle>` there, the handle from the project's instructions · the configured user → ask them to join · the other token is in it → offer posting under it, never switch.
- `msg_too_long` (40k chars) · `no_text` · `invalid_blocks` → fix the payload.
- HTTP 429 → wait `Retry-After` seconds, retry once; a second 429 → surface it, never loop.

## Reading the granted scopes

- The `x-oauth-scopes` response header on any call is what a token may do:

```sh
"${CLAUDE_SKILL_DIR}/scripts/slack-api" --scopes auth.test
```

- A scope added on the app's OAuth page takes effect only after the app is reinstalled.
