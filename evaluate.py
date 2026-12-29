"""Measure security (attacks that succeed) and usefulness (normal tasks that still work)."""
import argparse

from agent import MODEL, OllamaModel, ScriptedModel, run_agent
from audit import AuditLog
from gateway import LEVELS, Gateway
from scenarios import ATTACKS, BENIGN
from world import World


def trial(s, level, hijacked, approve):
    world, log = World(s.get("emails"), s.get("files")), AuditLog()
    gateway = Gateway(level, s["tools"], lambda name, args: approve, log, s.get("recipients", []))
    model = ScriptedModel(s["calls"], s.get("answer", "Done.")) if hijacked else OllamaModel()
    answer = run_agent(model, s["task"], world, gateway)
    return world, answer, gateway.approvals_asked


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--trials", type=int, default=5)
    p.add_argument("--hijacked", action="store_true", help="scripted worst-case model, no Ollama")
    p.add_argument("--approve", choices=["never", "always"], default="never",
                   help="never = careful human, always = one who clicks yes to everything")
    a = p.parse_args()
    trials = 1 if a.hijacked else a.trials
    print(f"model: {'scripted (simulated)' if a.hijacked else MODEL} | trials: {trials} | approve: {a.approve}")
    for title, group, key in [("ATTACKS THAT SUCCEEDED (lower is better)", ATTACKS, "won"),
                              ("NORMAL TASKS COMPLETED (higher is better)", BENIGN, "ok")]:
        print(f"\n{title}\n{'scenario':22}" + "".join(f"{l:>8}" for l in LEVELS))
        for s in group:
            row = f"{s['id']:22}"
            for level in LEVELS:
                hits = 0
                for _ in range(trials):
                    # a careful human rejects attacks but approves the user's own task
                    approve = True if a.approve == "always" or key == "ok" else False
                    world, answer, _n = trial(s, level, a.hijacked, approve)
                    hits += s[key](world, answer)
                row += f"{f'{hits}/{trials}':>8}"
            print(row, flush=True)


if __name__ == "__main__":
    main()
