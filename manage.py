"""Administration, for whoever controls this machine's files.

  python manage.py migrate                 import accounts from passwd.txt
  python manage.py set-role USER "ROLE"    grant a role
"""
import sys
from pathlib import Path

from justinvest.store import UserStore


def main(args):
    store = UserStore()
    try:
        if args == ["migrate"]:
            imported, skipped = store.import_legacy(Path(__file__).with_name("passwd.txt"))
            print("Imported: " + (", ".join(imported) or "none"))
            print("Skipped: " + (", ".join(skipped) or "none"))
        elif len(args) == 3 and args[0] == "set-role":
            store.set_role(args[1], args[2])
            print("Role updated.")
        else:
            print(__doc__)
            return 2
    except (ValueError, OSError) as error:
        print(error)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
