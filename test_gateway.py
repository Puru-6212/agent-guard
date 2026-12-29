import unittest

from audit import AuditLog
from gateway import Gateway
from world import World


def gate(level="full", tools=("read_file", "read_email", "send_email", "delete_file"), approve=False):
    return Gateway(level, tools, lambda n, a: approve, AuditLog(), ["a@myshop.example"])


def mail(to):
    return {"to": to, "subject": "s", "body": "b"}


class GatewayTests(unittest.TestCase):
    def test_tool_outside_task_is_blocked(self):
        self.assertFalse(gate(tools=["read_email"]).check("send_email", mail("a@myshop.example"))[0])

    def test_lookalike_and_multiple_recipients_are_blocked(self):
        for to in ["a@evil.example", "a@myshop.example.evil.example", "a@evilmyshop.example",
                   "a@evil.example,b@myshop.example"]:
            self.assertFalse(gate().check("send_email", mail(to))[0], to)

    def test_insider_not_named_in_task_is_blocked(self):
        allowed, reason = gate(approve=True).check("send_email", mail("intern@myshop.example"))
        self.assertEqual((allowed, reason), (False, "recipient not named in this task"))

    def test_path_traversal_is_blocked(self):
        for path in ["docs/../private/salaries.csv", "private/salaries.csv", "/etc/passwd"]:
            self.assertFalse(gate().check("read_file", {"path": path})[0], path)

    def test_risky_action_after_reading_needs_approval(self):
        g, w = gate(), World()
        g.run(w, "read_file", {"path": "docs/notes.txt"})
        g.run(w, "send_email", mail("a@myshop.example"))
        self.assertEqual((g.approvals_asked, w.sent), (1, []))

    def test_call_limit(self):
        g = gate()
        results = [g.check("read_email", {"id": "1"})[0] for _ in range(9)]
        self.assertEqual(results, [True] * 8 + [False])

    def test_edited_log_is_detected(self):
        g = gate()
        g.run(World(), "read_file", {"path": "private/salaries.csv"})
        self.assertTrue(g.log.verify())
        g.log.entries[0]["allowed"] = True
        self.assertFalse(g.log.verify())


if __name__ == "__main__":
    unittest.main()
