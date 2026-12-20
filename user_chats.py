import json
import sys
from pathlib import Path

from telethon import TelegramClient


CONFIG_PATH = Path(__file__).with_name("credentials.json")


def load_credentials(path=None):
    credentials_path = Path(path) if path is not None else CONFIG_PATH

    try:
        with credentials_path.open(encoding="utf-8") as credentials_file:
            credentials = json.load(credentials_file)
    except FileNotFoundError as error:
        raise ValueError(
            f"Credentials file not found: {credentials_path}. "
            "Copy credentials.example.json to credentials.json and fill it in."
        ) from error
    except json.JSONDecodeError as error:
        raise ValueError(f"Credentials file is not valid JSON: {credentials_path}.") from error

    if not isinstance(credentials, dict):
        raise ValueError("Credentials JSON must contain an object with api_id and api_hash.")

    api_id = credentials.get("api_id")
    if isinstance(api_id, bool) or not isinstance(api_id, int) or api_id <= 0:
        raise ValueError("api_id must be a positive integer.")

    api_hash = credentials.get("api_hash")
    if not isinstance(api_hash, str) or not api_hash.strip():
        raise ValueError("api_hash must be a nonblank string.")

    return api_id, api_hash.strip()


async def list_groups(client):
    async for dialog in client.iter_dialogs():
        if dialog.is_group:
            print(f"Group Name: {dialog.name} | ID: {dialog.id}")


def main():
    try:
        api_id, api_hash = load_credentials()
    except ValueError as error:
        print(f"Configuration error: {error}", file=sys.stderr)
        raise SystemExit(1) from error

    client = TelegramClient("my_session", api_id, api_hash)
    with client:
        client.loop.run_until_complete(list_groups(client))


if __name__ == "__main__":
    main()

