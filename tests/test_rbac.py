import unittest
from datetime import datetime

from justinvest import rbac


def at(hour, minute=0):
    return datetime(2026, 1, 5, hour, minute)


class TestRbac(unittest.TestCase):
    def test_permission_counts(self):
        counts = {r: len(rbac.permissions_for(r, at(12))) for r in rbac.PERMISSIONS}
        self.assertEqual(counts, {rbac.CLIENT: 3, rbac.PREMIUM: 5, rbac.ADVISOR: 4,
                                  rbac.PLANNER: 5, rbac.TELLER: 2})

    def test_boundaries_between_roles(self):
        self.assertFalse(rbac.is_allowed(rbac.CLIENT, "modify investment portfolio"))
        self.assertFalse(rbac.is_allowed(rbac.ADVISOR, "view money market instruments"))
        self.assertTrue(rbac.is_allowed(rbac.PLANNER, "view money market instruments"))

    def test_unknown_role_denied(self):
        self.assertFalse(rbac.is_allowed("Teller", "view client account balance", at(12)))

    def test_teller_hours(self):
        for when, expected in ((at(8, 59), False), (at(9), True),
                               (at(17), True), (at(17, 1), False)):
            self.assertEqual(rbac.is_allowed(rbac.TELLER, "view client account balance",
                                             when), expected, when)


if __name__ == "__main__":
    unittest.main()
