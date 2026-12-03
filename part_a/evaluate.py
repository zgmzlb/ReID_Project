#!/usr/bin/env python3
"""Evaluate Rank-1 results for the CV project.

Inputs:
  --answers answers.csv: query_id,correct_id,query_modality
  --results results.csv: method,query_id,predicted_id,status[,predicted_modality,tool]

A failed/invalid/unknown result remains in the denominator and is counted as a miss.
"""
from __future__ import annotations
import argparse
import csv
from collections import defaultdict
from pathlib import Path


def read_csv(path: str):
    with open(path, newline="", encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))


def norm(x):
    return (x or "").strip().upper()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--answers", required=True)
    ap.add_argument("--results", required=True)
    ap.add_argument("--method", default=None, help="Only evaluate one method")
    ap.add_argument("--out", default=None, help="Optional summary CSV")
    args = ap.parse_args()

    answers = {norm(r["query_id"]): r for r in read_csv(args.answers)}
    rows = read_csv(args.results)
    if args.method:
        rows = [r for r in rows if r.get("method", "") == args.method]

    grouped = defaultdict(list)
    for r in rows:
        grouped[r.get("method", "")].append(r)

    summaries = []
    for method, method_rows in sorted(grouped.items()):
        total = hits = failures = 0
        route_correct = route_total = 0
        for r in method_rows:
            qid = norm(r.get("query_id"))
            if qid not in answers:
                raise ValueError(f"Result query_id {qid!r} is absent from answers.csv")
            total += 1
            correct = norm(answers[qid].get("correct_id"))
            predicted = norm(r.get("predicted_id"))
            status = (r.get("status") or "").strip().lower()
            if status in {"ok", "success", "valid"} and predicted == correct:
                hits += 1
            if status not in {"ok", "success", "valid"}:
                failures += 1
            if "predicted_modality" in r:
                route_total += 1
                if norm(r.get("predicted_modality")) == norm(answers[qid].get("query_modality")):
                    route_correct += 1
        rank1 = hits / total if total else 0.0
        summary = {
            "method": method,
            "queries": total,
            "hits": hits,
            "rank1": f"{rank1:.4f}",
            "rank1_percent": f"{rank1 * 100:.2f}%",
            "failures": failures,
        }
        if route_total:
            summary.update({
                "route_total": route_total,
                "route_correct": route_correct,
                "route_accuracy": f"{route_correct / route_total:.4f}",
            })
        summaries.append(summary)

    fields = ["method", "queries", "hits", "rank1", "rank1_percent", "failures",
              "route_total", "route_correct", "route_accuracy"]
    print(",".join(fields))
    for s in summaries:
        print(",".join(str(s.get(k, "")) for k in fields))
    if args.out:
        with open(args.out, "w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=fields)
            w.writeheader(); w.writerows(summaries)


if __name__ == "__main__":
    main()
