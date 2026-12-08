#!/usr/bin/env python3
"""Summarize options-flow signal logs (JSONL) into a Markdown review report.

Input format: one JSON object per line, e.g.
{"ts": "2026-12-07T14:51:00Z", "symbol": "MU", "contract": "MU 690C 2026-12-11",
 "grade": "S", "score": 86, "premium_usd": 920000, "delta_vol": 3000, "oi": 1200,
 "outcome_pct": 12.4}

Only `symbol` is required. `outcome_pct` (percent move of the underlying after
the signal, signed in the signal's direction) is optional; when present it is
used for hit-rate statistics. Sample size warnings are printed below 30
reviewed signals: small samples do not support conclusions.
"""
import argparse, json, sys
from collections import Counter, defaultdict

def load_signals(path):
    rows = []
    with open(path, encoding="utf-8") as f:
        for i, line in enumerate(f, 1):
            line = line.strip()
            if not line:
                continue
            try:
                rows.append(json.loads(line))
            except json.JSONDecodeError as e:
                print(f"warning: line {i} skipped ({e})", file=sys.stderr)
    return rows

def summarize(rows):
    by_grade = Counter(r.get("grade", "?") for r in rows)
    by_symbol = Counter(r.get("symbol", "?") for r in rows)
    premium = defaultdict(float)
    for r in rows:
        try:
            premium[r.get("symbol", "?")] += float(r.get("premium_usd") or 0)
        except (TypeError, ValueError):
            pass
    reviewed = [r for r in rows if isinstance(r.get("outcome_pct"), (int, float))]
    hits = [r for r in reviewed if r["outcome_pct"] > 0]
    return by_grade, by_symbol, premium, reviewed, hits

def render(rows, by_grade, by_symbol, premium, reviewed, hits):
    out = ["# Options Flow Review", ""]
    out.append(f"- Total signals: **{len(rows)}**")
    out.append(f"- Reviewed (with outcome): **{len(reviewed)}**")
    if reviewed:
        rate = len(hits) / len(reviewed) * 100
        avg = sum(r["outcome_pct"] for r in reviewed) / len(reviewed)
        out.append(f"- Hit rate: **{rate:.1f}%**")
        out.append(f"- Average outcome: **{avg:+.2f}%**")
        if len(reviewed) < 30:
            out.append(f"- Note: only {len(reviewed)} reviewed signals (< 30). "
                       "Treat these numbers as anecdotes, not evidence.")
    out += ["", "## By grade", "", "| Grade | Count |", "|---|---|"]
    for g, c in by_grade.most_common():
        out.append(f"| {g} | {c} |")
    out += ["", "## By symbol", "", "| Symbol | Signals | Premium (USD) |", "|---|---|---|"]
    for s, c in by_symbol.most_common():
        out.append(f"| {s} | {c} | {premium.get(s, 0):,.0f} |")
    return "\n".join(out) + "\n"

def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("input", help="signals JSONL file")
    ap.add_argument("-o", "--output", help="write report here instead of stdout")
    args = ap.parse_args()
    rows = load_signals(args.input)
    report = render(rows, *summarize(rows))
    if args.output:
        with open(args.output, "w", encoding="utf-8") as f:
            f.write(report)
    else:
        sys.stdout.write(report)

if __name__ == "__main__":
    main()
