"""User accounts, stored in a JSON file."""
import json
import os
import re
import tempfile
import time
from pathlib import Path

from . import passwords, rbac

DEFAULT_PATH = Path(__file__).resolve().parent.parent / "users.json"
USERNAME = re.compile(r"[A-Za-z0-9_.-]{1,32}")
HEX128 = re.compile(r"[0-9a-f]{128}")
MAX_FAILURES = 5
LOCK_SECONDS = 300


class UserStore:
    def __init__(self, path=DEFAULT_PATH, clock=time.time):
        self.path = Path(path)
        self.clock = clock
        # Checked for unknown usernames so they take as long as real ones.
        self._dummy = passwords.hash_password("not-a-real-password")

    def _load(self):
        if not self.path.exists():
            return {}
        return json.loads(self.path.read_text())

    def _save(self, users):
        fd, tmp = tempfile.mkstemp(dir=self.path.parent, suffix=".tmp")
        with os.fdopen(fd, "w") as f:
            json.dump(users, f, indent=2)
        os.replace(tmp, self.path)  # atomic: no half-written user file

    def add_user(self, username, password, role=rbac.CLIENT):
        """Create an account. Raises ValueError with a readable reason."""
        if not USERNAME.fullmatch(username):
            raise ValueError("Username must be 1-32 letters, digits, '_', '.' or '-'.")
        if role not in rbac.PERMISSIONS:
            raise ValueError("Unknown role.")
        error = passwords.policy_error(username, password)
        if error:
            raise ValueError(error)
        users = self._load()
        if username.lower() in (name.lower() for name in users):
            raise ValueError("That username is taken.")
        users[username] = {"role": role, "password": passwords.hash_password(password)}
        self._save(users)

    def authenticate(self, username, password):
        """Return the user's role, or None on failure or lockout."""
        users = self._load()
        user = users.get(username)
        if user is None:
            passwords.verify_password(password, self._dummy)
            return None
        if self.clock() < user.get("locked_until", 0):
            return None
        if not passwords.verify_password(password, user["password"]):
            user["failures"] = user.get("failures", 0) + 1
            if user["failures"] >= MAX_FAILURES:
                user["failures"] = 0
                user["locked_until"] = self.clock() + LOCK_SECONDS
            self._save(users)
            return None
        user.pop("failures", None)
        user.pop("locked_until", None)
        if passwords.needs_upgrade(user["password"]):
            user["password"] = passwords.hash_password(password)
        self._save(users)
        return user["role"]

    def set_role(self, username, role):
        users = self._load()
        if username not in users:
            raise ValueError("No such user.")
        if role not in rbac.PERMISSIONS:
            raise ValueError("Unknown role.")
        users[username]["role"] = role
        self._save(users)

    def import_legacy(self, legacy_path):
        """Import old passwd.txt records. Returns (imported, skipped) names."""
        users, imported, skipped = self._load(), [], []
        for line in Path(legacy_path).read_text().splitlines():
            if not line.strip():
                continue
            fields = line.strip().split(":")
            name = fields[0]
            valid = (len(fields) == 4 and USERNAME.fullmatch(name)
                     and HEX128.fullmatch(fields[2]) and "$" not in fields[1]
                     and fields[3] in rbac.PERMISSIONS
                     and name.lower() not in (u.lower() for u in users))
            if not valid:
                skipped.append(name)
                continue
            users[name] = {"role": fields[3],
                           "password": "sha512${}${}".format(fields[1], fields[2])}
            imported.append(name)
        self._save(users)
        return imported, skipped
