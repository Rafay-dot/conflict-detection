"""Run every prompting strategy on every paper pair and save the JSON outputs.

Example:
    python src/run.py --provider openai --model gpt-4o-mini
    python src/run.py --provider openai --model gpt-4o-mini --swap          # A/B order swapped
    python src/run.py --provider openai --model gpt-4o-mini --input excerpt # abstract + key sections
    python src/run.py --provider mock --model none                          # test without API key
"""
import argparse
import datetime as dt
import glob
import json
import os
import re

from llm import call_llm

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
STRATEGIES = ["s1_naive", "s2_foundational", "s3_fewshot", "s4_cot"]
LABELS = {"contradictory_results", "methodological_disagreement", "replication_failure",
          "definition_scope_mismatch", "effect_size_disagreement", "outdated_information"}


def read(path):
    with open(path, encoding="utf-8") as f:
        return f.read()


def paper_text(paper, input_mode):
    if input_mode == "abstract":
        return paper["abstract"]
    if input_mode == "excerpt":
        return paper["abstract"] + "\n\nKey sections:\n" + paper["excerpt"]
    if input_mode == "title":  # contamination check: does the model already "know" the papers?
        return "(Only the title is given.)"
    raise ValueError(input_mode)


def build_prompt(strategy, pair, input_mode, swap):
    a, b = (pair["paper_b"], pair["paper_a"]) if swap else (pair["paper_a"], pair["paper_b"])
    template = read(os.path.join(ROOT, "prompts", f"{strategy}.txt"))
    user = (template.replace("{{A_TITLE}}", a["title"]).replace("{{A_TEXT}}", paper_text(a, input_mode))
                    .replace("{{B_TITLE}}", b["title"]).replace("{{B_TEXT}}", paper_text(b, input_mode)))
    system = "" if strategy == "s1_naive" else read(os.path.join(ROOT, "prompts", "system.txt")).strip()
    return system, user


def parse_json(raw):
    """Return (parsed_dict or None, error message or None)."""
    match = re.search(r"\{.*\}", raw, re.S)
    if not match:
        return None, "no JSON object found"
    try:
        obj = json.loads(match.group(0))
    except json.JSONDecodeError as e:
        return None, f"invalid JSON: {e}"
    missing = [k for k in ("conflicting_claim", "conflict_type", "explanation") if k not in obj]
    if missing:
        return obj, f"missing keys: {missing}"
    label = str(obj["conflict_type"]).strip().lower()
    obj["conflict_type"] = label
    if label not in LABELS:
        return obj, f"conflict_type '{label}' is not an allowed label"
    return obj, None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--provider", default="openai", choices=["openai", "anthropic", "mock"])
    ap.add_argument("--model", required=True)
    ap.add_argument("--strategies", nargs="+", default=STRATEGIES)
    ap.add_argument("--input", default="abstract", choices=["abstract", "excerpt", "title"])
    ap.add_argument("--swap", action="store_true", help="give Paper B first (position-bias check)")
    ap.add_argument("--temperature", type=float, default=0.0)
    ap.add_argument("--samples", type=int, default=1, help="repeat each call (use with temperature > 0)")
    args = ap.parse_args()

    pairs = [json.loads(read(p)) for p in sorted(glob.glob(os.path.join(ROOT, "data", "pairs", "*.json")))]
    condition = args.input + ("_swap" if args.swap else "")
    for strategy in args.strategies:
        for pair in pairs:
            for s in range(args.samples):
                system, user = build_prompt(strategy, pair, args.input, args.swap)
                raw = call_llm(args.provider, args.model, system, user, temperature=args.temperature)
                parsed, error = parse_json(raw)
                record = {
                    "pair_id": pair["pair_id"], "strategy": strategy, "condition": condition,
                    "sample": s, "provider": args.provider, "model": args.model,
                    "temperature": args.temperature, "timestamp": dt.datetime.now().isoformat(),
                    "output": parsed, "parse_error": error, "raw_response": raw,
                    "prompt": {"system": system, "user": user},
                }
                out_dir = os.path.join(ROOT, "outputs", condition, strategy)
                os.makedirs(out_dir, exist_ok=True)
                name = pair["pair_id"] + (f"_s{s}" if args.samples > 1 else "") + ".json"
                with open(os.path.join(out_dir, name), "w", encoding="utf-8") as f:
                    json.dump(record, f, indent=2, ensure_ascii=False)
                label = parsed.get("conflict_type") if parsed else None
                print(f"{condition:14s} {strategy:16s} {pair['pair_id']:16s} -> {label}"
                      + (f"   [!] {error}" if error else ""))


if __name__ == "__main__":
    main()
