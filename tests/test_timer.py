import unittest

from ctfnotes import challenges as ch
from ctfnotes import timer
from ctfnotes.store import NotesError


def fresh():
    data = {"event": "T", "created": "x", "challenges": {}}
    ch.add(data, "a")
    ch.add(data, "b")
    return data


class TimerTests(unittest.TestCase):
    def test_start_stop_accumulates(self):
        data = fresh()
        timer.start(data, "a", at="2026-01-01T10:00:00+00:00")
        _, secs = timer.stop(data, at="2026-01-01T10:05:30+00:00")
        self.assertEqual(secs, 330)
        timer.start(data, "a", at="2026-01-01T11:00:00+00:00")
        timer.stop(data, at="2026-01-01T11:00:30+00:00")
        self.assertEqual(data["challenges"]["a"]["seconds"], 360)
        self.assertNotIn("timer", data)

    def test_start_moves_todo_to_working(self):
        data = fresh()
        timer.start(data, "a")
        self.assertEqual(data["challenges"]["a"]["status"], "working")

    def test_second_start_refused(self):
        data = fresh()
        timer.start(data, "a")
        with self.assertRaises(NotesError):
            timer.start(data, "b")

    def test_stop_without_timer(self):
        with self.assertRaises(NotesError):
            timer.stop(fresh())

    def test_stop_after_removal(self):
        data = fresh()
        timer.start(data, "a", at="2026-01-01T10:00:00+00:00")
        ch.remove(data, "a")
        chal, secs = timer.stop(data, at="2026-01-01T10:01:00+00:00")
        self.assertIsNone(chal)
        self.assertEqual(secs, 60)

    def test_negative_clock_skew_is_zero(self):
        data = fresh()
        timer.start(data, "a", at="2026-01-01T10:00:00+00:00")
        self.assertEqual(timer.stop(data, at="2026-01-01T09:00:00+00:00")[1], 0)

    def test_total_and_format(self):
        data = fresh()
        data["challenges"]["a"]["seconds"] = 3700
        data["challenges"]["b"]["seconds"] = 20
        self.assertEqual(timer.total_seconds(data), 3720)
        self.assertEqual(timer.fmt(3720), "1h 02m")
        self.assertEqual(timer.fmt(330), "5m 30s")
        self.assertEqual(timer.fmt(9), "9s")


if __name__ == "__main__":
    unittest.main()
