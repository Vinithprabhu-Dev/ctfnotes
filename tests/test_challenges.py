import unittest

from ctfnotes import challenges as ch
from ctfnotes.store import NotesError


def fresh():
    return {"event": "T", "created": "x", "challenges": {}}


class ChallengeTests(unittest.TestCase):
    def test_add_and_duplicate(self):
        data = fresh()
        slug = ch.add(data, "Baby RSA", "Crypto", 100)
        self.assertEqual(slug, "baby-rsa")
        self.assertEqual(data["challenges"][slug]["category"], "crypto")
        with self.assertRaises(NotesError):
            ch.add(data, "baby rsa")

    def test_negative_points(self):
        with self.assertRaises(NotesError):
            ch.add(fresh(), "x", points=-1)

    def test_unknown_challenge(self):
        with self.assertRaises(NotesError):
            ch.get(fresh(), "nope")

    def test_note_moves_todo_to_working(self):
        data = fresh()
        ch.add(data, "a")
        ch.add_note(data, "a", "tried base64")
        self.assertEqual(data["challenges"]["a"]["status"], "working")
        self.assertEqual(len(data["challenges"]["a"]["notes"]), 1)

    def test_empty_note(self):
        data = fresh()
        ch.add(data, "a")
        with self.assertRaises(NotesError):
            ch.add_note(data, "a", "  ")

    def test_solve_sets_flag_and_time(self):
        data = fresh()
        ch.add(data, "a", points=50)
        chal = ch.solve(data, "a", " flag{x} ")
        self.assertEqual(chal["flag"], "flag{x}")
        self.assertEqual(chal["status"], "solved")
        self.assertIsNotNone(chal["solved_at"])

    def test_cannot_unsolve(self):
        data = fresh()
        ch.add(data, "a")
        ch.solve(data, "a", "flag{x}")
        with self.assertRaises(NotesError):
            ch.set_status(data, "a", "todo")

    def test_bad_status(self):
        data = fresh()
        ch.add(data, "a")
        with self.assertRaises(NotesError):
            ch.set_status(data, "a", "done")

    def test_stats(self):
        data = fresh()
        ch.add(data, "a", "web", 100)
        ch.add(data, "b", "web", 200)
        ch.add(data, "c", "pwn", 300)
        ch.solve(data, "b", "flag{b}")
        result = ch.stats(data)
        self.assertEqual(result["categories"]["web"], {"total": 2, "solved": 1, "points": 300, "earned": 200})
        self.assertEqual(result["overall"], {"total": 3, "solved": 1, "points": 600, "earned": 200})

    def test_listing_order_and_filters(self):
        data = fresh()
        ch.add(data, "a", "web", 100)
        ch.add(data, "b", "web", 200)
        ch.add(data, "c", "crypto", 50)
        ch.solve(data, "c", "flag{c}")
        self.assertEqual([s for s, _ in ch.listing(data)], ["c", "b", "a"])
        self.assertEqual([s for s, _ in ch.listing(data, status="solved")], ["c"])
        self.assertEqual([s for s, _ in ch.listing(data, category="WEB")], ["b", "a"])

    def test_flag_matches(self):
        self.assertTrue(ch.flag_matches("picoCTF{...}", "picoCTF{abc}"))
        self.assertFalse(ch.flag_matches("picoCTF{...}", "picoCTF{}"))
        self.assertFalse(ch.flag_matches("picoCTF{...}", "flag{abc}"))
        self.assertFalse(ch.flag_matches("picoCTF{...}", "picoCTF{abc"))
        self.assertTrue(ch.flag_matches("exact", "exact"))

    def test_tags(self):
        data = fresh()
        ch.add(data, "a")
        ch.add(data, "b")
        ch.add_tags(data, "a", ["RSA", " rsa ", "small-n", ""])
        self.assertEqual(data["challenges"]["a"]["tags"], ["rsa", "small-n"])
        self.assertEqual([s for s, _ in ch.listing(data, tag="RSA")], ["a"])

    def test_listing_old_files_without_tags(self):
        data = fresh()
        ch.add(data, "a")
        self.assertEqual(ch.listing(data, tag="rsa"), [])

    def test_remove(self):
        data = fresh()
        ch.add(data, "a")
        ch.remove(data, "a")
        self.assertEqual(data["challenges"], {})

    def test_search_finds_note_and_tag(self):
        data = fresh()
        ch.add(data, "Baby RSA", "crypto", 100)
        ch.add_tags(data, "baby rsa", ["rsa"])
        ch.add_note(data, "baby rsa", "n is tiny, try factoring")
        ch.add(data, "Hidden", "stego", 50)
        rows = ch.search(data, "factoring")
        self.assertEqual([s for s, _, _ in rows], ["baby-rsa"])
        self.assertEqual(rows[0][2], ["note: n is tiny, try factoring"])
        rows = ch.search(data, "RSA")
        self.assertEqual(rows[0][2], ["name", "tag rsa"])

    def test_search_matches_flag(self):
        data = fresh()
        ch.add(data, "a")
        ch.solve(data, "a", "flag{nice}")
        self.assertEqual([m for _, _, m in ch.search(data, "nice")], [["flag"]])

    def test_search_no_match_and_empty_query(self):
        data = fresh()
        ch.add(data, "a")
        self.assertEqual(ch.search(data, "zzz"), [])
        with self.assertRaises(NotesError):
            ch.search(data, "  ")


if __name__ == "__main__":
    unittest.main()
