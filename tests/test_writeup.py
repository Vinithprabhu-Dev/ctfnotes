import unittest

from ctfnotes import challenges as ch
from ctfnotes.writeup import challenge_section, event_report


def sample():
    data = {"event": "DemoCTF", "created": "x", "challenges": {}}
    ch.add(data, "Baby RSA", "crypto", 100)
    ch.add(data, "Login Bypass", "web", 200)
    ch.add_note(data, "Baby RSA", "n is tiny, factor it")
    ch.solve(data, "Baby RSA", "flag{small_n}")
    return data


class WriteupTests(unittest.TestCase):
    def test_solved_section_has_flag_and_notes(self):
        data = sample()
        text = challenge_section(data["challenges"]["baby-rsa"])
        self.assertIn("## Baby RSA", text)
        self.assertIn("`flag{small_n}`", text)
        self.assertIn("n is tiny, factor it", text)

    def test_tags_in_section(self):
        data = sample()
        ch.add_tags(data, "baby rsa", ["rsa", "small-n"])
        self.assertIn("- Tags: rsa, small-n", challenge_section(data["challenges"]["baby-rsa"]))

    def test_time_in_section(self):
        data = sample()
        data["challenges"]["baby-rsa"]["seconds"] = 330
        self.assertIn("- Time spent: 5m 30s", challenge_section(data["challenges"]["baby-rsa"]))

    def test_flag_can_be_hidden(self):
        data = sample()
        self.assertNotIn("flag{", challenge_section(data["challenges"]["baby-rsa"], include_flag=False))

    def test_unsolved_without_notes(self):
        data = sample()
        text = challenge_section(data["challenges"]["login-bypass"])
        self.assertIn("_No notes yet._", text)
        self.assertNotIn("Flag", text)

    def test_report_summary(self):
        report = event_report(sample())
        self.assertTrue(report.startswith("# DemoCTF"))
        self.assertIn("Solved 1 of 2 challenges, 100 of 300 points.", report)
        self.assertIn("| crypto | 1/1 | 100/100 |", report)
        self.assertIn("| web | 0/1 | 0/200 |", report)

    def test_report_without_flags(self):
        self.assertNotIn("flag{", event_report(sample(), include_flags=False))


if __name__ == "__main__":
    unittest.main()
