"""Interactive login and signup."""
from getpass import getpass

from . import rbac
from .store import UserStore


def signup(store):
    username = input("Choose a username: ").strip()
    password = getpass("Choose a password: ")
    if getpass("Confirm password: ") != password:
        print("Passwords do not match.")
        return
    try:
        store.add_user(username, password)
    except ValueError as error:
        print(error)
        return
    print("Signup successful. You can now log in.")


def login(store):
    username = input("Username: ").strip()
    password = getpass("Password: ")
    role = store.authenticate(username, password)
    if role is None:
        print("Login failed. Check your details, or wait a few minutes and retry.")
        return
    session(role, username)


def session(role, username):
    print("\nLogged in as {} ({})".format(username, role))
    while True:
        actions = rbac.permissions_for(role)
        if not actions:
            print("No actions are available for your role at this time.")
            return
        for number, action in enumerate(actions, 1):
            print("  {}. {}".format(number, action))
        choice = input("Choose an action, or q to log out: ").strip()
        if choice.lower() == "q":
            return
        if not (choice.isdecimal() and 1 <= int(choice) <= len(actions)):
            print("Invalid choice.")
            continue
        action = actions[int(choice) - 1]
        # Checked again here: working hours may have ended since the menu was shown.
        if rbac.is_allowed(role, action):
            print("Access granted: " + action + " (demo, no real data)")
        else:
            print("Access denied: " + action)


def main():
    store = UserStore()
    print("=== Welcome to justInvest ===\n1. Login\n2. Signup")
    choice = input("Enter your choice: ").strip()
    if choice == "1":
        login(store)
    elif choice == "2":
        signup(store)
    else:
        print("Invalid choice.")
