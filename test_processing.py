import os
import tempfile
import unittest
from unittest.mock import patch

import main


class FakeSender:
    def __init__(self, status="ok"):
        self.status = status
        self.calls = []

    def __call__(self, link):
        self.calls.append(link)
        return self.status


class BatchProcessingTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.old_paths = (main.LINKS_PATH, main.PROCESSED_PATH)
        main.LINKS_PATH = os.path.join(self.temp.name, "telegram_links.txt")
        main.PROCESSED_PATH = os.path.join(self.temp.name, "processed_links.txt")
        for path in (main.LINKS_PATH, main.PROCESSED_PATH):
            open(path, "w", encoding="utf-8").close()

    def tearDown(self):
        main.LINKS_PATH, main.PROCESSED_PATH = self.old_paths
        self.temp.cleanup()

    def test_fetch_links_filters_boundary_and_sorts_newest_first(self):
        class Response:
            status_code = 200
            text = " ".join(
                f"/muen2025/{number}"
                for number in (15657, 15659, 15658, 15656, 15660)
            )

        with patch.object(main.requests, "get", return_value=Response()):
            self.assertEqual(
                main.fetch_links(),
                [
                    "https://t.me/muen2025/15660",
                    "https://t.me/muen2025/15659",
                    "https://t.me/muen2025/15658",
                ],
            )

    def test_pull_once_saves_only_new_links_and_orders_newest_first(self):
        batch = [
            "https://t.me/muen2025/15659",
            "https://t.me/muen2025/15661",
            "https://t.me/muen2025/15658",
            "https://t.me/muen2025/15657",
        ]
        with patch.object(main, "fetch_links", return_value=batch):
            selected = main.pull_once()

        expected = [
            "https://t.me/muen2025/15661",
            "https://t.me/muen2025/15659",
            "https://t.me/muen2025/15658",
        ]
        self.assertEqual(selected, expected)
        self.assertEqual(main.read_lines(main.LINKS_PATH), expected)
        self.assertEqual(main.read_lines(main.PROCESSED_PATH), expected)

    def test_pull_once_does_not_replay_processed_links(self):
        link = "https://t.me/muen2025/15660"
        with open(main.PROCESSED_PATH, "w", encoding="utf-8") as file:
            file.write(link + "\n")
        with open(main.LINKS_PATH, "w", encoding="utf-8") as file:
            file.write(link + "\n")

        with patch.object(main, "fetch_links", return_value=[link]):
            self.assertEqual(main.pull_once(), [])

        self.assertEqual(main.read_lines(main.LINKS_PATH), [])

    def test_run_browser_send_processes_each_link_once_and_clears_queue(self):
        links = [
            "https://t.me/muen2025/15661",
            "https://t.me/muen2025/15660",
        ]
        main.write_lines(main.LINKS_PATH, links)
        sender = FakeSender()

        self.assertEqual(main.run_browser_send(sender, links), 0)
        self.assertEqual(sender.calls, links)
        self.assertEqual(main.read_lines(main.LINKS_PATH), [])

    def test_fatal_stop_removes_attempted_link_but_keeps_remaining_queue(self):
        links = [
            "https://t.me/muen2025/15661",
            "https://t.me/muen2025/15660",
        ]
        main.write_lines(main.LINKS_PATH, links)
        sender = FakeSender("fatal")

        self.assertEqual(main.run_browser_send(sender, links), 1)
        self.assertEqual(sender.calls, [links[0]])
        self.assertEqual(main.read_lines(main.LINKS_PATH), [links[1]])


if __name__ == "__main__":
    unittest.main()
