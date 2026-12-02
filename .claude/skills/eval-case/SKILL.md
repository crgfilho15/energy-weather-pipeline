---
name: eval-case
description: Add one evaluation question to eval/questions.jsonl from the owner's own wording. Use when the owner dictates a new test question for the assistant.
argument-hint: "[question text]"
disable-model-invocation: true
---
Add a line to `eval/questions.jsonl` following the schema in `eval/README.md`. The question is: $ARGUMENTS.
Ask the owner for the expected answer and the expected source (or "unanswerable" if the assistant should say it does not know). Do not propose or fill in the expected answer yourself. Keep ids sequential (`q001`, `q002`, ...). Validate the file is still valid JSONL afterwards.
