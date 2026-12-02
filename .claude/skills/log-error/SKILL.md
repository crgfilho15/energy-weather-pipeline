---
name: log-error
description: Log a wrong or weak assistant answer in docs/ERRORS.md with a category. Use after an eval run when the owner reviews failures.
argument-hint: "[eval question id]"
disable-model-invocation: true
---
For eval id $ARGUMENTS, read the latest result in `eval/results/` and append a row to the table in `docs/ERRORS.md`: id, what the assistant said, what was expected, category (retrieval miss / wrong tool / hallucination / bad refusal / formatting), and a proposed fix. The owner decides the category; propose one and ask. After 5 or more rows, summarize the most frequent category.
