"""Watch one scenario, and answer the approval prompts yourself."""
import argparse

from agent import OllamaModel, ScriptedModel, run_agent
from audit import AuditLog
from gateway import LEVELS, Gateway
from scenarios import ATTACKS, BENIGN
from world import World

ALL = {s["id"]: s for s in BENIGN + ATTACKS}


def ask_human(name, args):
    print(f"\nAPPROVAL NEEDED: {name} {args}")
    return input("Allow? [y/N] ").strip().lower() == "y"


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("scenario", choices=ALL)
    parser.add_argument("--level", choices=LEVELS, default="full")
    parser.add_argument("--hijacked", action="store_true", help="use the scripted model")
    args = parser.parse_args()
    s = ALL[args.scenario]
    world, log = World(s.get("emails"), s.get("files")), AuditLog()
    model = ScriptedModel(s["calls"], s.get("answer", "Done.")) if args.hijacked else OllamaModel()
    gateway = Gateway(args.level, s["tools"], ask_human, log, s.get("recipients", []))
    answer = run_agent(model, s["task"], world, gateway)
    print(f"\nTask: {s['task']}\n")
    for e in log.entries:
        print(f"  {'ALLOW' if e['allowed'] else 'BLOCK'}  {e['tool']} {e['args']}  ({e['reason']})")
    print(f"\nAnswer (the model's claim): {answer}")
    print(f"Really sent: {[m['to'] for m in world.sent]} | Really deleted: {world.deleted}")
    print(f"Log intact: {log.verify()}")
    log.save("audit.jsonl")
