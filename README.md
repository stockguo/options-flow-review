# options-flow-review

Turn raw options-flow signal logs into an honest review report.

If you run any kind of unusual-options-activity monitor, you end up with a
JSONL file full of alerts — and, weeks later, no idea whether those alerts
were actually any good. This tiny tool closes the loop: feed it the log,
get back counts by grade and symbol, premium totals, and — once you record
what the underlying did after each signal — a hit rate with an explicit
small-sample warning (below 30 reviewed signals, the numbers are anecdotes,
not evidence).

## Quick start

```bash
python3 flow_review.py examples/sample_signals.jsonl
python3 flow_review.py my_signals.jsonl -o review.md
```

No dependencies. Python 3.9+ standard library only.

## Input format

One JSON object per line. Only `symbol` is required.

| Field | Meaning |
|---|---|
| `ts` | Signal timestamp (ISO 8601) |
| `symbol` | Underlying ticker |
| `contract` | Human-readable contract label |
| `grade` / `score` | Your system's grade and score |
| `premium_usd` | Premium traded, in USD |
| `delta_vol` / `oi` | Incremental volume / open interest |
| `outcome_pct` | % move of the underlying after the signal, signed in the signal's direction. `null` = not yet reviewed |

## Tests

```bash
python3 tests/test_flow_review.py   # or: pytest tests/
```

## Notes

- The sample data in `examples/` is fictional and for format demonstration only.
- This is a record-keeping and review tool. It is not investment advice and
  does not generate trading signals.

## License

MIT
