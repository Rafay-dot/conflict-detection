"""Compare model outputs with the gold labels and build the results table.

Automatic:  conflict_type exact match (L05: exact match / accuracy)
            token F1 between predicted and gold conflicting_claim (L05: token F1, partial credit)
Manual:     claim_correct (Y / P / N) and explanation_score (1-5, rubric in README)
            -> you fill these in results/manual_scores.csv, then re-run this script.

    python src/evaluate.py                    # all conditions found in outputs/
    python src/evaluate.py --condition abstract
"""
import argparse
import csv
import glob
import json
import os
import re
from collections import defaultdict

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MANUAL = os.path.join(ROOT, "results", "manual_scores.csv")
MANUAL_FIELDS = ["condition", "strategy", "pair_id", "sample", "claim_correct", "explanation_score", "notes"]


def tokens(text):
    return re.findall(r"[a-z0-9]+", (text or "").lower())


def token_f1(pred, gold):
    p, g = tokens(pred), tokens(gold)
    if not p or not g:
        return 0.0
    common = 0
    g_counts = defaultdict(int)
    for t in g:
        g_counts[t] += 1
    for t in p:
        if g_counts[t] > 0:
            common += 1
            g_counts[t] -= 1
    if common == 0:
        return 0.0
    precision, recall = common / len(p), common / len(g)
    return 2 * precision * recall / (precision + recall)


def load_manual():
    if not os.path.exists(MANUAL):
        return {}
    with open(MANUAL, encoding="utf-8") as f:
        return {(r["condition"], r["strategy"], r["pair_id"], r["sample"]): r for r in csv.DictReader(f)}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--condition", default=None)
    args = ap.parse_args()

    gold = {}
    for path in glob.glob(os.path.join(ROOT, "gold", "*.json")):
        with open(path, encoding="utf-8") as f:
            g = json.load(f)
        gold[g["pair_id"]] = g

    manual = load_manual()
    rows = []
    for path in sorted(glob.glob(os.path.join(ROOT, "outputs", "*", "*", "*.json"))):
        with open(path, encoding="utf-8") as f:
            rec = json.load(f)
        if args.condition and rec["condition"] != args.condition:
            continue
        g = gold[rec["pair_id"]]
        out = rec.get("output") or {}
        key = (rec["condition"], rec["strategy"], rec["pair_id"], str(rec["sample"]))
        m = manual.get(key, {})
        rows.append({
            "condition": rec["condition"], "strategy": rec["strategy"], "pair_id": rec["pair_id"],
            "sample": str(rec["sample"]), "model": rec["model"],
            "gold_type": g["conflict_type"], "pred_type": out.get("conflict_type", ""),
            "type_correct": int(out.get("conflict_type") == g["conflict_type"]),
            "claim_token_f1": round(token_f1(out.get("conflicting_claim"), g["conflicting_claim"]), 2),
            "claim_correct": m.get("claim_correct", ""), "explanation_score": m.get("explanation_score", ""),
            "parse_error": rec.get("parse_error") or "",
            "pred_claim": out.get("conflicting_claim", ""), "pred_explanation": out.get("explanation", ""),
        })

    os.makedirs(os.path.join(ROOT, "results"), exist_ok=True)
    if not rows:
        print("No outputs found. Run src/run.py first.")
        return

    # 1) full automatic results
    with open(os.path.join(ROOT, "results", "auto_results.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)

    # 2) manual scoring sheet: keep what you already typed, add new rows
    for r in rows:
        key = (r["condition"], r["strategy"], r["pair_id"], r["sample"])
        manual.setdefault(key, {"condition": r["condition"], "strategy": r["strategy"],
                                "pair_id": r["pair_id"], "sample": r["sample"],
                                "claim_correct": "", "explanation_score": "", "notes": ""})
    with open(MANUAL, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=MANUAL_FIELDS)
        w.writeheader()
        for key in sorted(manual):
            w.writerow({k: manual[key].get(k, "") for k in MANUAL_FIELDS})

    # 3) markdown table for the report: one row per pair x strategy, plus a summary per strategy
    lines = ["| Condition | Strategy | Pair | Gold type | Predicted type | Type ✓ | Claim (Y/P/N) | Claim token-F1 | Explanation (1-5) |",
             "|---|---|---|---|---|---|---|---|---|"]
    for r in rows:
        lines.append(f"| {r['condition']} | {r['strategy']} | {r['pair_id']} | {r['gold_type']} | "
                     f"{r['pred_type'] or '—'} | {'✓' if r['type_correct'] else '✗'} | {r['claim_correct'] or '?'} | "
                     f"{r['claim_token_f1']} | {r['explanation_score'] or '?'} |")
    lines += ["", "| Condition | Strategy | Type accuracy | Claims correct (Y) | Mean explanation score |",
              "|---|---|---|---|---|"]
    groups = defaultdict(list)
    for r in rows:
        groups[(r["condition"], r["strategy"])].append(r)
    for (cond, strat), rs in sorted(groups.items()):
        acc = sum(r["type_correct"] for r in rs)
        ys = sum(r["claim_correct"].strip().upper() == "Y" for r in rs)
        scores = [float(r["explanation_score"]) for r in rs if r["explanation_score"].strip()]
        mean = f"{sum(scores) / len(scores):.1f}" if scores else "?"
        lines.append(f"| {cond} | {strat} | {acc}/{len(rs)} | {ys}/{len(rs)} | {mean} |")
    table = "\n".join(lines)
    with open(os.path.join(ROOT, "results", "results_table.md"), "w", encoding="utf-8") as f:
        f.write(table + "\n")
    print(table)
    print("\nWrote results/auto_results.csv, results/manual_scores.csv, results/results_table.md")


if __name__ == "__main__":
    main()
