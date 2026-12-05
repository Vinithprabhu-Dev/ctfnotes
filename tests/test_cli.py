import contextlib
import io
import json
import os
import tempfile
import unittest

from ctfnotes.cli import main


class CliTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.old = os.getcwd()
        os.chdir(self.tmp.name)

    def tearDown(self):
        os.chdir(self.old)
        self.tmp.cleanup()

    def run_cli(self, *argv):
        out, err = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            code = main(list(argv))
        return code, out.getvalue(), err.getvalue()

    def test_full_flow(self):
        self.assertEqual(self.run_cli("init", "Demo")[0], 0)
        self.assertEqual(self.run_cli("add", "Baby RSA", "-c", "crypto", "-p", "100")[0], 0)
        self.assertEqual(self.run_cli("note", "baby rsa", "n", "is", "tiny")[0], 0)
        code, out, _ = self.run_cli("solve", "baby rsa", "flag{ok}")
        self.assertEqual(code, 0)
        self.assertIn("+100", out)
        _, out, _ = self.run_cli("list", "--json")
        rows = json.loads(out)
        self.assertEqual(rows[0]["flag"], "flag{ok}")
        self.assertEqual(rows[0]["notes"][0]["text"], "n is tiny")

    def test_error_exit_code(self):
        code, _, err = self.run_cli("list")
        self.assertEqual(code, 1)
        self.assertIn("ctfnotes init", err)

    def test_report_to_file_without_flags(self):
        self.run_cli("init", "Demo")
        self.run_cli("add", "a", "-p", "10")
        self.run_cli("solve", "a", "flag{secret}")
        self.run_cli("report", "--no-flags", "-o", "out.md")
        with open("out.md") as handle:
            text = handle.read()
        self.assertIn("# Demo", text)
        self.assertNotIn("flag{secret}", text)

    def test_stats_json(self):
        self.run_cli("init", "Demo")
        self.run_cli("add", "a", "-c", "web", "-p", "10")
        _, out, _ = self.run_cli("stats", "--json")
        self.assertEqual(json.loads(out)["overall"]["total"], 1)

    def test_status_command(self):
        self.run_cli("init", "Demo")
        self.run_cli("add", "a")
        self.assertEqual(self.run_cli("status", "a", "stuck")[0], 0)
        _, out, _ = self.run_cli("list", "--status", "stuck")
        self.assertIn("a", out)

    def test_writeup_file(self):
        self.run_cli("init", "Demo")
        self.run_cli("add", "Baby RSA", "-c", "crypto")
        self.run_cli("note", "baby rsa", "factor n")
        code, out, _ = self.run_cli("writeup", "baby rsa")
        self.assertEqual(code, 0)
        with open(os.path.join("writeups", "baby-rsa.md")) as handle:
            self.assertIn("factor n", handle.read())

    def test_writeup_unknown(self):
        self.run_cli("init", "Demo")
        self.assertEqual(self.run_cli("writeup", "nope")[0], 1)

    def test_flag_format_warning_still_records(self):
        self.run_cli("init", "Demo", "--flag-format", "picoCTF{...}")
        self.run_cli("add", "a")
        code, _, err = self.run_cli("solve", "a", "flag{wrong}")
        self.assertEqual(code, 0)
        self.assertIn("does not match", err)
        _, _, err = self.run_cli("solve", "a", "picoCTF{right}")
        self.assertEqual(err, "")

    def test_tag_and_filter(self):
        self.run_cli("init", "Demo")
        self.run_cli("add", "a")
        self.run_cli("add", "b")
        self.run_cli("tag", "a", "sqli", "login")
        _, out, _ = self.run_cli("list", "--tag", "sqli")
        self.assertIn(" a", out)
        self.assertNotIn(" b", out)

    def test_import_command(self):
        self.run_cli("init", "Demo")
        with open("chals.json", "w") as handle:
            json.dump([{"name": "A", "points": 5}, {"name": "B"}], handle)
        code, out, _ = self.run_cli("import", "chals.json")
        self.assertEqual(code, 0)
        self.assertIn("added 2", out)
        _, out, _ = self.run_cli("import", "chals.json")
        self.assertIn("skipped 2", out)

    def test_start_stop(self):
        self.run_cli("init", "Demo")
        self.run_cli("add", "a")
        self.assertEqual(self.run_cli("start", "a")[0], 0)
        self.assertEqual(self.run_cli("start", "a")[0], 1)
        code, out, _ = self.run_cli("stop")
        self.assertEqual(code, 0)
        self.assertIn("a: +", out)
        self.assertEqual(self.run_cli("stop")[0], 1)

    def test_rm(self):
        self.run_cli("init", "Demo")
        self.run_cli("add", "a")
        self.run_cli("rm", "a")
        _, out, _ = self.run_cli("list")
        self.assertEqual(out, "")

    def test_search(self):
        self.run_cli("init", "Demo")
        self.run_cli("add", "Baby RSA", "-c", "crypto", "-p", "100")
        self.run_cli("note", "baby rsa", "n", "is", "tiny")
        code, out, _ = self.run_cli("search", "tiny")
        self.assertEqual(code, 0)
        self.assertIn("baby-rsa", out)
        code, out, _ = self.run_cli("search", "zzz")
        self.assertEqual(code, 1)
        _, out, _ = self.run_cli("search", "--json", "crypto")
        self.assertEqual(json.loads(out)[0]["matches"], ["category"])

    def test_export(self):
        self.run_cli("init", "Demo")
        self.run_cli("add", "Baby RSA", "-c", "crypto", "-p", "100")
        self.run_cli("solve", "baby rsa", "flag{n_is_tiny}")
        code, out, _ = self.run_cli("export")
        self.assertEqual(code, 0)
        data = json.loads(out)
        self.assertEqual(data["event"], "Demo")
        self.assertEqual(data["challenges"]["baby-rsa"]["flag"], "flag{n_is_tiny}")

    def test_export_to_file(self):
        self.run_cli("init", "Demo")
        self.run_cli("add", "a")
        code, out, _ = self.run_cli("export", "-o", "backup.json")
        self.assertEqual(code, 0)
        self.assertIn("wrote backup.json", out)
        with open("backup.json") as handle:
            data = json.load(handle)
        self.assertEqual(data["challenges"]["a"]["name"], "a")

    def test_rename(self):
        self.run_cli("init", "Demo")
        self.run_cli("add", "Baby RSA", "-c", "crypto", "-p", "100")
        self.run_cli("note", "baby rsa", "n", "is", "tiny")
        self.run_cli("solve", "baby rsa", "flag{n_is_tiny}")
        code, out, _ = self.run_cli("rename", "baby rsa", "Small RSA")
        self.assertEqual(code, 0)
        self.assertIn("baby-rsa -> small-rsa", out)
        data = json.loads(self.run_cli("export")[1])
        chal = data["challenges"]["small-rsa"]
        self.assertEqual(chal["flag"], "flag{n_is_tiny}")
        self.assertEqual(chal["notes"][0]["text"], "n is tiny")
        self.assertEqual(chal["status"], "solved")

    def test_rename_to_existing_fails(self):
        self.run_cli("init", "Demo")
        self.run_cli("add", "a")
        self.run_cli("add", "b")
        self.assertEqual(self.run_cli("rename", "a", "b")[0], 1)


if __name__ == "__main__":
    unittest.main()
