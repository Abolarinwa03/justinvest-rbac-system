"""Roles, permissions and access decisions. This is the only place they are defined."""
from datetime import datetime, time

CLIENT = "Clients"
PREMIUM = "Premium Clients"
ADVISOR = "Financial Advisors"
PLANNER = "Financial Planners"
TELLER = "Tellers"

_CLIENT = (
    "view account balance",
    "view investment portfolio",
    "view financial advisor contact details",
)
_ADVISOR = (
    "view client account balance",
    "view client investment portfolio",
    "modify client investment portfolio",
    "view private consumer instruments",
)

PERMISSIONS = {
    CLIENT: _CLIENT,
    PREMIUM: _CLIENT + (
        "modify investment portfolio",
        "view financial planner contact details",
    ),
    ADVISOR: _ADVISOR,
    PLANNER: _ADVISOR + ("view money market instruments",),
    TELLER: ("view client account balance", "view client investment portfolio"),
}

WORK_HOURS = {TELLER: (time(9, 0), time(17, 0))}


def permissions_for(role, now=None):
    """Permissions the role may use at `now` (default: the local time)."""
    if role in WORK_HOURS:
        start, end = WORK_HOURS[role]
        current = (now or datetime.now()).time()
        if not start <= current <= end:
            return ()
    return PERMISSIONS.get(role, ())


def is_allowed(role, action, now=None):
    """Deny by default: unknown roles and actions are refused."""
    return action in permissions_for(role, now)
