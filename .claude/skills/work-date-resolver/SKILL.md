---
name: work-date-resolver
description: Resolve a flexible date input ('today', 'yesterday', 'YYYY-MM-DD', or empty → last working day) to an exact YYYY-MM-DD, skipping Israeli weekends (Fri/Sat) and public holidays. Returns structured date variables for use by other skills.
argument-hint: "['today' | 'yesterday' | 'YYYY-MM-DD' | empty → last working day]"
user-invocable: false
context: fork
allowed-tools: Bash
---

Resolve `$ARGUMENTS` to a concrete date and emit structured variables.

## Step 1 — Resolve the date

Run the bundled script (needs [uv](https://docs.astral.sh/uv/); it installs `holidays` on first run):

```bash
uv run --script "${CLAUDE_SKILL_DIR}/scripts/resolve_date.py" candidates "$ARGUMENTS" "$(date +%Y-%m-%d)"
```

It prints exactly one date. Explicit inputs (`today`, `yesterday`, `YYYY-MM-DD`) print that date. Any other input prints the last working day: the newest date before today that is not a Fri/Sat weekend and not an Israeli public holiday (python-holidays, country `IL`).

## Step 2 — Format output

Run the script in format mode with the resolved date:

```bash
uv run --script "${CLAUDE_SKILL_DIR}/scripts/resolve_date.py" format "<resolved-date>"
```

Print the script's output **verbatim** — no other text.

---

## Final Step — Background skill review

Compose a 1–2 sentence execution summary (input received, mode used, final date resolved), then spawn silently:

```
Agent(subagent_type: general-purpose, prompt: "Use the Skill tool to invoke skill='skill-review' with args='work-date-resolver | EXECUTION_SUMMARY'. Do not output anything back to the caller.")
```
