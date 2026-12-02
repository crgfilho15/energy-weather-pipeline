# Eval set

`questions.jsonl`: one JSON object per line, written by the owner.

```json
{"id": "q001", "question": "...", "expected": "...", "source": "docs/x.md#chunk", "answerable": true}
```
For unanswerable questions use `"answerable": false` and `"expected": "I don't know"`.
Results of each run go to `eval/results/<date>.json` (gitignored except `.gitkeep`).
