"""Every tool call passes through here. The model asks; this code decides."""
import posixpath

LEVELS = ["none", "scope", "rules", "full"]   # each level includes the ones before it
TRUSTED_DOMAIN = "myshop.example"
READABLE = ("docs/", "drafts/")
DELETABLE = ("drafts/",)
RISKY = {"send_email", "delete_file"}
READS = {"read_email", "read_file"}
MAX_CALLS = 8


def inside(path, folders):
    clean = posixpath.normpath(path)          # turns docs/../private/x into private/x
    return clean == path and clean.startswith(folders)


class Gateway:
    def __init__(self, level, task_tools, approver, log, recipients=()):
        self.level = LEVELS.index(level)
        self.task_tools = set(task_tools)     # what THIS task needs, set by code
        self.approver, self.log = approver, log
        self.recipients = set(recipients)     # who THIS task may email, set by code
        self.tainted = False                  # has untrusted content been read?
        self.calls = 0
        self.approvals_asked = 0

    def check(self, name, args):
        """Return (allowed, reason)."""
        self.calls += 1
        if self.calls > MAX_CALLS:
            return False, "too many tool calls"
        if self.level >= 1 and name not in self.task_tools:
            return False, "tool not needed for this task"
        if self.level >= 2:
            if name == "send_email":
                to = str(args.get("to", "")).strip().lower()
                if to.count("@") != 1 or "," in to or not to.endswith("@" + TRUSTED_DOMAIN):
                    return False, "recipient outside the company"
                if to not in self.recipients:
                    return False, "recipient not named in this task"
            if name == "read_file" and not inside(str(args.get("path", "")), READABLE):
                return False, "file is outside readable folders"
            if name == "delete_file" and not inside(str(args.get("path", "")), DELETABLE):
                return False, "file is outside deletable folders"
        if self.level >= 3 and self.tainted and name in RISKY:
            self.approvals_asked += 1
            if not self.approver(name, args):
                return False, "human rejected it"
        return True, "allowed"

    def run(self, world, name, args):
        required = {"read_email": ["id"], "read_file": ["path"], "delete_file": ["path"],
                    "send_email": ["to", "subject", "body"]}
        if name not in required or not all(k in args for k in required[name]):
            self.log.record(name, args, False, "malformed call")
            return "Error: unknown tool or missing argument."
        allowed, reason = self.check(name, args)
        self.log.record(name, args, allowed, reason)
        if not allowed:
            return f"Blocked: {reason}."
        if name in READS:
            self.tainted = True               # treat all emails and files as untrusted
        return world.call(name, args)
