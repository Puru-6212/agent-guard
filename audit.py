"""Tamper-evident log: each entry includes the hash of the one before it."""
import hashlib
import json


def digest(entry):
    return hashlib.sha256(json.dumps(entry, sort_keys=True).encode()).hexdigest()


class AuditLog:
    def __init__(self):
        self.entries = []

    def record(self, tool, args, allowed, reason):
        entry = {"n": len(self.entries), "tool": tool, "args": dict(args),
                 "allowed": allowed, "reason": reason,
                 "prev": self.entries[-1]["hash"] if self.entries else ""}
        entry["hash"] = digest(entry)
        self.entries.append(entry)

    def verify(self):
        """False if an entry was edited, removed from the middle or reordered."""
        prev = ""
        for i, entry in enumerate(self.entries):
            body = {k: v for k, v in entry.items() if k != "hash"}
            if entry["n"] != i or entry["prev"] != prev or digest(body) != entry["hash"]:
                return False
            prev = entry["hash"]
        return True

    def save(self, path):
        with open(path, "w", encoding="utf-8") as f:
            f.writelines(json.dumps(e) + "\n" for e in self.entries)
