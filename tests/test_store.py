import os
import tempfile
import unittest

from ctfnotes import store


class StoreTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = self.tmp.name

    def tearDown(self):
        self.tmp.cleanup()

    def test_create_and_load(self):
        store.create(self.root, "PicoCTF")
        data = store.load(self.root)
        self.assertEqual(data["event"], "PicoCTF")
        self.assertEqual(data["challenges"], {})

    def test_create_twice_fails(self):
        store.create(self.root, "A")
        with self.assertRaises(store.NotesError):
            store.create(self.root, "B")

    def test_find_root_from_subdirectory(self):
        store.create(self.root, "A")
        sub = os.path.join(self.root, "web", "deep")
        os.makedirs(sub)
        self.assertEqual(store.find_root(sub), os.path.abspath(self.root))

    def test_find_root_missing(self):
        with self.assertRaises(store.NotesError):
            store.find_root(self.root)

    def test_corrupt_file(self):
        store.create(self.root, "A")
        with open(store.path_for(self.root), "w") as handle:
            handle.write("{nope")
        with self.assertRaises(store.NotesError):
            store.load(self.root)

    def test_save_leaves_no_temp_files(self):
        store.create(self.root, "A")
        files = os.listdir(os.path.join(self.root, store.DIRNAME))
        self.assertEqual(files, [store.FILENAME])

    def test_slugify(self):
        self.assertEqual(store.slugify("  Baby RSA #2! "), "baby-rsa-2")
        with self.assertRaises(store.NotesError):
            store.slugify("!!!")


if __name__ == "__main__":
    unittest.main()
