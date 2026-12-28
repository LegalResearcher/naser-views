import os
import tempfile
import unittest
from unittest.mock import MagicMock, patch

import main

LINK = "https://t.me/muen2025/9800"


class ScheduleTests(unittest.TestCase):
    def test_four_passes_one_hour_apart(self):
        sender = MagicMock(return_value="ok")
        accounts = [(n, f"user-{n}", f"pw-{n}") for n in (1, 2, 3)]
        clock = [1_000_000]
        with tempfile.TemporaryDirectory() as state, \
                patch.object(main, "SCHEDULE_PATH", os.path.join(state, "schedule.json")), \
                patch("main.pull_once", side_effect=[[LINK]] + [[]] * 20), \
                patch("main.load_accounts", return_value=accounts), \
                patch("main.BrowserSender") as browser, \
                patch("main.time.time", side_effect=lambda: clock[0]):
            browser.return_value.__enter__.return_value = sender
            sent_at = []
            for _ in range(21):
                before = sender.call_count
                self.assertEqual(main.main(), 0)
                if sender.call_count > before:
                    sent_at.append(clock[0])
                clock[0] += 1800
            self.assertEqual(main.load_schedule(), {})
        self.assertEqual([t - sent_at[0] for t in sent_at], [0, 3600, 7200, 10800])
        users = [c.args[0] for c in browser.call_args_list]
        self.assertEqual(len(set(users[:3])), 3)


if __name__ == "__main__":
    unittest.main()
