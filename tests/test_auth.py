import hashlib
import json
import tempfile
import unittest
from pathlib import Path

from justinvest import passwords, rbac
from justinvest.store import LOCK_SECONDS, MAX_FAILURES, UserStore

GOOD = "Zebra#4821"


class TestAuth(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.dir = Path(tmp.name)
        self.now = 1000.0
        self.store = UserStore(self.dir / "users.json", clock=lambda: self.now)

    def test_signup_login_and_no_plaintext(self):
        self.store.add_user("sam", GOOD)
        self.assertEqual(self.store.authenticate("sam", GOOD), rbac.CLIENT)
        self.assertIsNone(self.store.authenticate("sam", "Wrong#1234"))
        self.assertIsNone(self.store.authenticate("nobody", GOOD))
        self.assertNotIn(GOOD, self.store.path.read_text())

    def test_rejects_bad_input(self):
        for name in ("", "a:b", "a\nb", "x" * 33):
            with self.assertRaises(ValueError):
                self.store.add_user(name, GOOD)
        for password in ("Ab1!", "alllower1!", "ALLUPPER1!", "NoDigits!!",
                         "NoSpecial12", "Password1!", "Xsam#12345", "Aa1!" * 4):
            with self.assertRaises(ValueError, msg=password):
                self.store.add_user("sam", password)

    def test_duplicate_ignores_case(self):
        self.store.add_user("sam", GOOD)
        with self.assertRaises(ValueError):
            self.store.add_user("SAM", GOOD)

    def test_lockout_and_expiry(self):
        self.store.add_user("sam", GOOD)
        for _ in range(MAX_FAILURES):
            self.store.authenticate("sam", "Wrong#1234")
        self.assertIsNone(self.store.authenticate("sam", GOOD))
        self.now += LOCK_SECONDS + 1
        self.assertEqual(self.store.authenticate("sam", GOOD), rbac.CLIENT)

    def test_legacy_import_and_upgrade(self):
        digest = hashlib.sha512(("abcd" + GOOD).encode()).hexdigest()
        legacy = self.dir / "passwd.txt"
        legacy.write_text("old:abcd:{}:Tellers\r\nbroken:ab:12:Clients\r\n".format(digest))
        self.assertEqual(self.store.import_legacy(legacy), (["old"], ["broken"]))
        self.assertEqual(self.store.authenticate("old", GOOD), rbac.TELLER)
        stored = json.loads(self.store.path.read_text())["old"]["password"]
        self.assertFalse(passwords.needs_upgrade(stored))
        self.assertEqual(self.store.authenticate("old", GOOD), rbac.TELLER)

    def test_set_role(self):
        self.store.add_user("sam", GOOD)
        self.store.set_role("sam", rbac.PLANNER)
        self.assertEqual(self.store.authenticate("sam", GOOD), rbac.PLANNER)
        with self.assertRaises(ValueError):
            self.store.set_role("sam", "Admin")


if __name__ == "__main__":
    unittest.main()
