# justInvest: role-based access control

A command-line RBAC demo for a fictional investment firm, written for a Network and Software Security course. It uses only the Python standard library. Actions are simulated: there is no real financial data.

## Run

Needs Python 3.8+ built with OpenSSL 1.1+ (for `hashlib.scrypt`).

```bash
python justInvest.py                                  # sign up or log in
python manage.py set-role USERNAME "Financial Advisors"  # grant a staff role
python manage.py migrate                              # import an old passwd.txt, once
python -m unittest discover                           # tests
```

## Roles

| Role | Actions |
|---|---|
| Clients | View balance, portfolio and advisor contact |
| Premium Clients | Client actions, plus modify portfolio and view planner contact |
| Financial Advisors | View client balances and portfolios, modify client portfolios, view private consumer instruments |
| Financial Planners | Advisor actions, plus view money market instruments |
| Tellers | View client balances and portfolios, 09:00 to 17:00 only |

New accounts are always Clients. Other roles are granted with `manage.py`.

## Security

- Passwords are hashed with salted scrypt and compared in constant time.
- Passwords are 8 to 12 characters with upper case, lower case, a digit and one of `!@#$%?*.`; they can't contain the username or a listed common word.
- Five failed logins lock the account for five minutes.
- Access is denied by default.

## Layout

```
justinvest/rbac.py       roles, permissions, working hours
justinvest/passwords.py  password policy and hashing
justinvest/store.py      accounts (users.json)
justinvest/cli.py        signup, login, session menu
manage.py                admin commands
tests/                   unit tests
```

## Known limitations

- The 12-character maximum is restrictive; current guidance favours allowing long passphrases.
- Anyone who knows a username can lock that account temporarily.
- Signup reveals whether a username is taken.
- Imported accounts keep their old SHA-512 hash until their first successful login.
- No file locking, so simultaneous writes can lose updates.
- Working hours use the machine's local clock.
- No audit log or multi-factor authentication.
