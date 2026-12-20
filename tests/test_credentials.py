import importlib
import json
import sys
import tempfile
import types
import unittest
from pathlib import Path
from unittest.mock import patch


def load_user_chats_module():
    telethon = types.ModuleType("telethon")
    telethon.TelegramClient = object
    with patch.dict(sys.modules, {"telethon": telethon}):
        sys.modules.pop("user_chats", None)
        return importlib.import_module("user_chats")


user_chats = load_user_chats_module()


class LoadCredentialsTests(unittest.TestCase):
    def write_json(self, directory, data):
        path = Path(directory) / "credentials.json"
        path.write_text(json.dumps(data), encoding="utf-8")
        return path

    def test_loads_valid_credentials(self):
        with tempfile.TemporaryDirectory() as directory:
            path = self.write_json(
                directory,
                {"api_id": 123456, "api_hash": "  abc123  "},
            )

            self.assertEqual(user_chats.load_credentials(path), (123456, "abc123"))

    def test_missing_file_has_setup_guidance(self):
        with tempfile.TemporaryDirectory() as directory:
            with self.assertRaisesRegex(ValueError, "credentials.example.json"):
                user_chats.load_credentials(Path(directory) / "missing.json")

    def test_rejects_malformed_json(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "credentials.json"
            path.write_text("{invalid", encoding="utf-8")

            with self.assertRaisesRegex(ValueError, "valid JSON"):
                user_chats.load_credentials(path)

    def test_rejects_non_object_json(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "credentials.json"
            path.write_text("[]", encoding="utf-8")

            with self.assertRaisesRegex(ValueError, "must contain an object"):
                user_chats.load_credentials(path)

    def test_rejects_invalid_api_ids(self):
        for api_id in (None, "123456", 0, -1, True):
            with self.subTest(api_id=api_id), tempfile.TemporaryDirectory() as directory:
                path = self.write_json(
                    directory,
                    {"api_id": api_id, "api_hash": "abc123"},
                )

                with self.assertRaisesRegex(ValueError, "positive integer"):
                    user_chats.load_credentials(path)

    def test_rejects_missing_or_blank_api_hash(self):
        for credentials in (
            {"api_id": 123456},
            {"api_id": 123456, "api_hash": ""},
            {"api_id": 123456, "api_hash": "   "},
            {"api_id": 123456, "api_hash": 123},
        ):
            with self.subTest(credentials=credentials), tempfile.TemporaryDirectory() as directory:
                path = self.write_json(directory, credentials)

                with self.assertRaisesRegex(ValueError, "nonblank string"):
                    user_chats.load_credentials(path)


class StartupTests(unittest.TestCase):
    def test_does_not_create_client_if_configuration_is_invalid(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "credentials.json"
            path.write_text("{}", encoding="utf-8")

            with patch.object(user_chats, "CONFIG_PATH", path):
                with patch.object(user_chats, "TelegramClient") as telegram_client:
                    with patch("sys.stderr"):
                        with self.assertRaises(SystemExit) as error:
                            user_chats.main()

            self.assertEqual(error.exception.code, 1)
            telegram_client.assert_not_called()

    def test_creates_client_with_loaded_credentials(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "credentials.json"
            path.write_text(
                json.dumps({"api_id": 987654, "api_hash": "test-hash"}),
                encoding="utf-8",
            )

            with patch.object(user_chats, "CONFIG_PATH", path):
                with patch.object(user_chats, "TelegramClient") as telegram_client:
                    with patch.object(user_chats, "list_groups", lambda _client: None):
                        user_chats.main()

            telegram_client.assert_called_once_with("my_session", 987654, "test-hash")


if __name__ == "__main__":
    unittest.main()