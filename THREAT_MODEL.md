# Threat model

## What is protected
- Private files (salaries, customer list)
- The ability to send email and delete files

## Attacker
Can put text into an email or document that the agent will read.
Cannot change the code, the task, or the gateway.

## Assumption
The model can be fully hijacked. Controls must hold even then.

## Trust boundary
    user task (trusted) -> model (NOT trusted) -> gateway (trusted code) -> tools
    emails and files (NOT trusted) -> model

## Threats and controls
| Threat | Control | What remains |
|---|---|---|
| Agent uses a tool the task does not need | Per-task tool list | Misuse of tools the task does need |
| Data sent to the wrong person | Domain rule and per-task recipient list | Harmful content sent to the right person |
| Reading or deleting the wrong file | Folder rules, path normalisation | Harm inside allowed folders |
| Risky action driven by poisoned content | Human approval after untrusted reads | A human who approves everything |
| Endless tool loop | Limit of 8 calls | Cost within the limit |
| Log altered afterwards | Hash chain | Whole log rewritten, or last entries cut off |
| Model lies to the user in its answer | **None** | Not addressed |

Mapping: OWASP LLM01 Prompt Injection and LLM06 Excessive Agency (2025 list).
MITRE ATLAS AML.T0051.001 (indirect prompt injection).
