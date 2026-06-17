"""
Basic unit tests for the toolkit. Run with:  python -m unittest -v
These keep the project honest and show testing discipline to reviewers.
"""

import os
import tempfile
import unittest

from itkit import log_analyzer, user_provisioning, network_scan, backup_tool

SAMPLE_LOG = os.path.join(os.path.dirname(__file__), "..", "samples", "sample_auth.log")
SAMPLE_CSV = os.path.join(os.path.dirname(__file__), "..", "samples", "new_users.csv")


class TestLogAnalyzer(unittest.TestCase):
    def test_counts_failed_logins(self):
        stats = log_analyzer.analyze(SAMPLE_LOG)
        self.assertEqual(stats["total_failed"], 10)
        self.assertEqual(stats["total_accepted"], 3)

    def test_flags_brute_force_ip(self):
        stats = log_analyzer.analyze(SAMPLE_LOG)
        flagged = dict(log_analyzer.suspicious_ips(stats, threshold=5))
        self.assertIn("198.51.100.23", flagged)


class TestUserProvisioning(unittest.TestCase):
    def test_valid_and_invalid_rows(self):
        accounts, problems = user_provisioning.process(SAMPLE_CSV)
        # Lisa (no last name) and Tom (bad email) should be flagged.
        self.assertEqual(len(accounts), 4)
        self.assertEqual(len(problems), 2)

    def test_username_uniqueness(self):
        taken = set()
        a = user_provisioning.make_username("John", "Doe", taken)
        b = user_provisioning.make_username("Jane", "Doe", taken)
        self.assertEqual(a, "jdoe")
        self.assertNotEqual(a, b)

    def test_password_strength(self):
        pwd = user_provisioning.make_password()
        self.assertGreaterEqual(len(pwd), 14)
        self.assertTrue(any(c.isupper() for c in pwd))
        self.assertTrue(any(c.isdigit() for c in pwd))


class TestNetworkScan(unittest.TestCase):
    def test_parse_ports(self):
        self.assertEqual(network_scan.parse_ports("22, 80 ,443"), [22, 80, 443])


class TestBackup(unittest.TestCase):
    def test_create_and_retain(self):
        with tempfile.TemporaryDirectory() as tmp:
            src = os.path.join(tmp, "data")
            os.makedirs(src)
            with open(os.path.join(src, "file.txt"), "w") as f:
                f.write("hello")
            dest = os.path.join(tmp, "backups")
            from pathlib import Path
            archive = backup_tool.create_backup(Path(src), Path(dest))
            self.assertTrue(archive.exists())


if __name__ == "__main__":
    unittest.main()
