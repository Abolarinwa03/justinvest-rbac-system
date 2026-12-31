"""Password policy and hashing."""
import hashlib
import hmac
import os
from pathlib import Path

EXCLUSION_FILE = Path(__file__).resolve().parent.parent / "passwd_exclusions.txt"
SPECIAL_CHARACTERS = "!@#$%?*."
_N, _R, _P = 2 ** 14, 8, 5


def policy_error(username, password):
    """Return why the password is unacceptable, or None if it is fine."""
    lowered = password.lower()
    if not 8 <= len(password) <= 12:
        return "Password must be between 8 and 12 characters."
    words = EXCLUSION_FILE.read_text().split()
    if any(word.lower() in lowered for word in words):
        return "Password is too weak or common."
    if not any(c.isupper() for c in password):
        return "Password must contain at least one uppercase letter."
    if not any(c.islower() for c in password):
        return "Password must contain at least one lowercase letter."
    if not any(c.isdigit() for c in password):
        return "Password must contain at least one digit."
    if not any(c in SPECIAL_CHARACTERS for c in password):
        return "Password must contain one of: " + SPECIAL_CHARACTERS
    if username and username.lower() in lowered:
        return "Password cannot include the username."
    return None


def _scrypt(password, salt):
    return hashlib.scrypt(password.encode(), salt=salt, n=_N, r=_R, p=_P,
                          maxmem=64 * 1024 * 1024, dklen=32)


def hash_password(password):
    salt = os.urandom(16)
    return "scrypt${}${}".format(salt.hex(), _scrypt(password, salt).hex())


def verify_password(password, stored):
    """Check scrypt hashes, plus legacy sha512 ones awaiting upgrade."""
    scheme, salt, digest = stored.split("$")
    if scheme == "scrypt":
        actual = _scrypt(password, bytes.fromhex(salt)).hex()
    elif scheme == "sha512":
        actual = hashlib.sha512((salt + password).encode()).hexdigest()
    else:
        return False
    return hmac.compare_digest(actual, digest)


def needs_upgrade(stored):
    return not stored.startswith("scrypt$")
