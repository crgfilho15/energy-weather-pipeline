---
paths:
  - "src/assistant/**"
  - "eval/**"
---
# LLM assistant and evaluation rules
- Call the provider SDK directly. No agent framework until the owner decides and records it in `docs/DECISIONS.md`.
- Tools are plain Python functions with typed inputs: query forecast, query history, search docs.
- Retrieval answers must include the source chunk id. If nothing relevant is retrieved, answer "I don't know" and say what is missing.
- Never write expected answers for `eval/questions.jsonl` yourself; the owner writes them. You may build the runner and scoring script.
- Include "should say I don't know" cases (at least 20 percent of the set).
- Put LLM calls behind one small interface so tests can use a fake client; tests never call the network.
