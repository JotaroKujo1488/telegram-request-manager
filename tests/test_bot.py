"""Unit tests for request storage and ownership rules."""

import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import bot


class RequestStorageTests(unittest.TestCase):
    def setUp(self) -> None:
        self.temp_dir = tempfile.TemporaryDirectory()
        database_path = Path(self.temp_dir.name) / "requests.sqlite3"
        self.database_patch = patch.object(bot, "DATABASE_PATH", database_path)
        self.database_patch.start()
        bot.initialize_database()

    def tearDown(self) -> None:
        self.database_patch.stop()
        self.temp_dir.cleanup()

    def test_request_is_saved_and_only_visible_to_its_owner(self) -> None:
        request_id = bot.save_request(101, "Website", "Please update the homepage")

        self.assertEqual(len(bot.get_user_requests(101)), 1)
        self.assertEqual(bot.get_user_requests(202), [])
        self.assertEqual(bot.get_request(request_id)[1], 101)

    def test_status_can_be_updated_for_an_existing_request(self) -> None:
        request_id = bot.save_request(101, "Website", "Please update the homepage")

        self.assertTrue(bot.set_request_status(request_id, "in_progress"))
        self.assertEqual(bot.get_request(request_id)[4], "in_progress")
        self.assertFalse(bot.set_request_status(request_id + 100, "closed"))

    def test_user_can_delete_only_their_own_request(self) -> None:
        request_id = bot.save_request(101, "Website", "Please update the homepage")

        self.assertFalse(bot.delete_user_request(request_id, 202))
        self.assertIsNotNone(bot.get_request(request_id))
        self.assertTrue(bot.delete_user_request(request_id, 101))
        self.assertIsNone(bot.get_request(request_id))

    def test_request_text_is_stored_as_data(self) -> None:
        title = "'); DROP TABLE requests; --"
        request_id = bot.save_request(101, title, "sample")

        self.assertEqual(bot.get_request(request_id)[2], title)
        self.assertEqual(len(bot.get_recent_requests()), 1)


if __name__ == "__main__":
    unittest.main()
