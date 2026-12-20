# Telegram Group ID Lookup

This utility lists the names and IDs of groups and supergroups visible to the Telegram user account you sign in with. You can use a listed group ID as the `chat_id` in a Telegram Bot API request to send a message to that group, provided your bot is in the group and has permission to send messages.

The script uses Telethon to sign in as a **user**, not as a bot. It filters dialogs with `dialog.is_group`, so it does not list broadcast channels. For a public channel, you can generally use its `@username` as the Bot API `chat_id`. To send to a private channel, the bot must be added with permission to post, and you will need to obtain that channel's ID through a bot-side update or another appropriate method; this script does not retrieve it.

## Requirements

- Python 3.8 or newer
- A Telegram account
- Telegram API credentials (`api_id` and `api_hash`) from [my.telegram.org](https://my.telegram.org),  stored in `credentials.json` 
   - More Info Here: [API Documentation](https://core.telegram.org/api/obtaining_api_id)
- A Telegram bot, created through [@BotFather](https://t.me/BotFather), if you want to send messages using the Bot API

## Getting started

1. Clone or download this project and open a terminal in its directory.
2. Create and activate a virtual environment:

   ```sh
   python3 -m venv .venv
   source .venv/bin/activate
   ```

   On Windows PowerShell, run:

   ```powershell
   py -m venv .venv
   .\.venv\Scripts\Activate.ps1
   ```

3. Install the dependency:

   ```sh
   python -m pip install -r requirements.txt
   ```

4. Create your private credentials file from the example and edit it with the values from [my.telegram.org](https://my.telegram.org):

   ```sh
   cp credentials.example.json credentials.json
   ```

   On Windows PowerShell:

   ```powershell
   Copy-Item credentials.example.json credentials.json
   notepad credentials.json
   ```

   Set `api_id` to your positive numeric API ID and `api_hash` to your nonblank API hash. Keep the JSON property names and valid JSON syntax unchanged. The application loads this file next to `user_chats.py` when it starts and reports a configuration error before connecting if it is missing or invalid.

5. Run the utility:

   ```sh
   python user_chats.py
   ```

   On first use, Telegram will ask you to authenticate the user account (including a login code and, if enabled, your two-step verification password). Later runs reuse the local `my_session.session` session file and may not prompt again.
6. Copy the desired group's ID exactly as printed. Keep its sign and all digits; the Bot API expects the group chat ID, not the group name.

The output is one line per group or supergroup, in this format:

```text
Group Name: Example Group | ID: -1001234567890
```

The ID above is illustrative. Your IDs will differ.

## Send a message with the Bot API

Add your bot to the target group first. For a group where the bot is permitted to send messages, replace the placeholders below with the bot token and the exact group ID printed by the script:

```sh
curl -X POST "https://api.telegram.org/bot<YOUR_BOT_TOKEN>/sendMessage" \
  -H "Content-Type: application/json" \
  -d '{"chat_id":"<GROUP_ID>","text":"Hello from my bot!"}'
```

The equivalent Windows PowerShell command is:

```powershell
$body = @{ chat_id = "<GROUP_ID>"; text = "Hello from my bot!" } | ConvertTo-Json
Invoke-RestMethod -Uri "https://api.telegram.org/bot<YOUR_BOT_TOKEN>/sendMessage" -Method Post -ContentType "application/json" -Body $body
```

Replace `<YOUR_BOT_TOKEN>` with the token issued by @BotFather. You can also set `chat_id` to a public channel's `@username` when sending to a channel where the bot has permission to post. Bot API access is separate from the user account used by this lookup utility: signing into a group as a user does not automatically give your bot access to it.

## Credential and session safety

- Keep `credentials.json`, `api_id`, `api_hash`, bot tokens, and `my_session.session` private. The credentials file and session file are ignored by Git; do not share or commit them.
- The API credentials that were previously embedded in `user_chats.py` have been removed. Rotate those credentials if they were real, since they were present in source history; use only your new values in `credentials.json`.
- The session file grants access to the signed-in user account. Store it securely and revoke active sessions through Telegram if it is lost or exposed.