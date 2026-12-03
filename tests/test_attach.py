import os
import tempfile
import unittest

from ctfnotes import attach, store
from ctfnotes import challenges as ch
from ctfnotes.store import NotesError
from ctfnotes.writeup import challenge_section


class AttachTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = self.tmp.name
        self.data = store.create(self.root, "T")
        ch.add(self.data, "Baby RSA")
        self.src = os.path.join(self.root, "solve.py")
        with open(self.src, "w") as handle:
            handle.write("print(1)\n")

    def tearDown(self):
        self.tmp.cleanup()

    def test_attach_copies_and_records(self):
        stored = attach.attach(self.root, self.data, "baby rsa", self.src)
        self.assertTrue(os.path.isfile(os.path.join(self.root, stored)))
        files = self.data["challenges"]["baby-rsa"]["files"]
        self.assertEqual(files[0]["path"], ".ctfnotes/files/baby-rsa/solve.py")

    def test_duplicate_refused(self):
        attach.attach(self.root, self.data, "baby rsa", self.src)
        with self.assertRaises(NotesError):
            attach.attach(self.root, self.data, "baby rsa", self.src)

    def test_missing_file_and_challenge(self):
        with self.assertRaises(NotesError):
            attach.attach(self.root, self.data, "baby rsa", os.path.join(self.root, "nope"))
        with self.assertRaises(NotesError):
            attach.attach(self.root, self.data, "nope", self.src)

    def test_writeup_links_files(self):
        attach.attach(self.root, self.data, "baby rsa", self.src)
        text = challenge_section(self.data["challenges"]["baby-rsa"])
        self.assertIn("[solve.py](.ctfnotes/files/baby-rsa/solve.py)", text)


if __name__ == "__main__":
    unittest.main()
