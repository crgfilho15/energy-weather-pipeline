---
name: phase-gate
description: Check whether the current roadmap phase gate is met and say what is missing. Use when the user asks if a phase is done or what to do next.
disable-model-invocation: true
allowed-tools: Read Bash(git log *) Bash(git status) Bash(python -m pytest *) Bash(ruff check *)
---
1. Read `docs/ROADMAP.md` and find the `Current phase` line and its gate checklist.
2. Verify each gate item against the repo (files exist, tests pass, ruff clean, README sections present). Run the checks; do not assume.
3. Report as a table: item, status (met / not met / unknown), evidence.
4. If all met, propose moving `Current phase` forward and wait for the owner's approval before editing the file.
5. If not, list the smallest next step for the first unmet item.
