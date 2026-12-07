# Detecting Scientific Conflicts with Prompting (Assignment 1)

Engineering with Generative AI, WS 2026/27. An LLM reads two papers and returns the
conflicting claim, the conflict type and an explanation as JSON. Four prompting strategies
are compared against hand-written gold labels.

## Paper pairs

| Pair | Paper A | Paper B | Gold type |
|---|---|---|---|
| 1 | Nguyen et al. (2018), ConvKB | Sun et al. (2020), A Re-evaluation of KGC Methods | methodological_disagreement |
| 2 | Gilovich, Vallone & Tversky (1985), The Hot Hand in Basketball | Miller & Sanjurjo (2018), Surprised by the Hot Hand Fallacy? | methodological_disagreement |
| 3 | Bloom et al. (2013), Does Working from Home Work? | Gibbs, Mengel & Siemroth (2022), Work from Home & Productivity | definition_scope_mismatch |

## Repository layout

```
data/pairs/   paper texts given to the model (title, abstract, key-section excerpt)
gold/         gold labels, one JSON per pair (written before any model run)
prompts/      system.txt + one template per strategy
  s1_naive.txt         plain instruction (naive prompting)
  s2_foundational.txt  role, XML structure, type definitions, JSON schema
  s3_fewshot.txt       s2 + one worked example (an invented pair, not from the test set)
  s4_cot.txt           s2 + step-by-step structured comparison written into an "analysis" field
src/run.py       runs strategies x pairs, saves outputs/<condition>/<strategy>/<pair>.json
src/evaluate.py  compares with gold, writes results/*.csv and results/results_table.md
```

## How to run

```bash
pip install -r requirements.txt

# choose ONE provider
export OPENAI_API_KEY=sk-...                  # OpenAI
# or: export OPENAI_BASE_URL=https://api.groq.com/openai/v1 OPENAI_API_KEY=gsk-...   (Groq, free tier)
# or: export OPENAI_BASE_URL=http://localhost:11434/v1                                (local Ollama)
# or: export ANTHROPIC_API_KEY=sk-ant-...     and use --provider anthropic

# 1) main experiment: 4 strategies x 3 pairs, abstracts only, temperature 0
python src/run.py --provider openai --model gpt-4o-mini

# 2) optional checks
python src/run.py --provider openai --model gpt-4o-mini --swap --strategies s2_foundational   # position bias
python src/run.py --provider openai --model gpt-4o-mini --input excerpt                        # abstract + key sections
python src/run.py --provider openai --model gpt-4o-mini --input title --strategies s2_foundational  # memorisation check

# 3) evaluation
python src/evaluate.py
# fill in claim_correct (Y/P/N) and explanation_score (1-5) in results/manual_scores.csv
python src/evaluate.py      # re-run to put your manual scores into results/results_table.md
```

`python src/run.py --provider mock --model none` tests the whole pipeline without an API key
(delete `outputs/` and `results/*.csv` afterwards).

All runs use temperature 0, and every output file stores the model name, timestamp, full
prompt and raw response, so the outputs can be reproduced.

## Explanation scoring rubric (1-5)

| Score | Meaning |
|---|---|
| 1 | Wrong or invented disagreement |
| 2 | Right topic, but describes the wrong conflict |
| 3 | Right conflict, but no reason for the disagreement |
| 4 | Right conflict and a plausible reason, but vague |
| 5 | As specific as the gold label (names the method, data or definition difference) |

In `--swap` runs, Paper A and Paper B are exchanged, so read the explanation accordingly.
