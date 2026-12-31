# Changes

## Security fixes
| Problem | Fix |
|---|---|
| Anyone could sign up with any role | Signup creates Clients only; `manage.py set-role` grants others |
| A colon in a username crashed logins | Usernames are validated; accounts are stored as JSON |
| Fast SHA-512 password hashing | scrypt; old hashes upgrade on first successful login |
| Unlimited login attempts | Five failures lock the account for five minutes |
| Unknown usernames printed an extra message | One failure message; unknown users are still hashed against |
| Passwords shown while typing | `getpass`, with confirmation at signup |
| `passwd.txt` tracked in Git | Untracked and ignored, along with `users.json` |
| Demo password in the README | Removed |

## Behaviour fixes
- Teller hours now apply everywhere (the old code checked `Teller`, not `Tellers`).
- Permissions are enforced with `is_allowed` when an action is chosen, not just printed.
- Data files are found from any working directory.
- Empty usernames get a clear error.
- Duplicate usernames are rejected regardless of case.

## Structure
| Old | New |
|---|---|
| `problem1c.py`, `main.py` | `justinvest/rbac.py` |
| `problem2.py` | `justinvest/passwords.py`, `justinvest/store.py` |
| `problem3.py`, `problem4.py`, `justInvest.py` | `justinvest/cli.py` (`justInvest.py` still starts the app) |
| `problem1test.py` | `tests/` |

Also: removed `__pycache__` and duplicate exclusion words, and removed README claims the code didn't support, including the MIT license (there was no LICENSE file).

## Testing
- 10 unit tests covering roles, Teller hour boundaries, password policy, signup, login, lockout, migration and role changes.
- Terminal run of migrate, signup, login, an invalid menu choice, an allowed action, a role change and an after-hours Teller login.

## You still need to
1. Run `python manage.py migrate`. `alex123` and `jordan45` are skipped because their hashes are malformed.
2. Check imported roles, since anyone could previously choose their own.
3. Treat old passwords as exposed: `passwd.txt` remains in Git history. Delete the demo accounts or change those passwords (there is no in-app password change yet), and delete `passwd.txt` after migrating.
4. Add a LICENSE file if you want the project to be MIT licensed.
