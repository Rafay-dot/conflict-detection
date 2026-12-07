# Detecting Scientific Conflicts with Prompting

Assignment 1 · Engineering with Generative AI · WS 2026/27 · Rafay Siddiqui

This project gives an LLM the abstracts of two research papers and asks it to find where they disagree. The model answers in JSON with three fields: `conflicting_claim`, `conflict_type` and `explanation`. I tested four prompting strategies and compared the answers with my own gold labels.

## Where to find things

| What | Where |
|---|---|
| **Gold labels (one JSON per pair)** | `gold/siddiqui-pair1.json`, `gold/siddiqui-pair2.json`, `gold/siddiqui-pair3.json` |
| Paper texts given to the model | `data/pairs/` |
| Prompts | `prompts/` (`s1_naive.txt`, `s2_foundational.txt`, `s3_fewshot.txt`, `s4_cot.txt`, plus `system.txt`) |
| Model outputs (JSON) | `outputs/abstract/<strategy>/<pair>.json` |
| Results table | `results/results_table.md` |
| My manual scores | `results/manual_scores.csv` |
| Code | `src/run.py` (runs the model), `src/evaluate.py` (scores the results) |

## Paper pairs

| Pair | Paper A | Paper B | Conflict type |
|---|---|---|---|
| 1 | Nguyen et al. (2018), ConvKB | Sun et al. (2020), A Re-evaluation of Knowledge Graph Completion Methods | methodological disagreement |
| 2 | Gilovich, Vallone & Tversky (1985), The Hot Hand in Basketball | Miller & Sanjurjo (2018), Surprised by the Hot Hand Fallacy? | methodological disagreement |
| 3 | Bloom et al. (2013), Does Working from Home Work? | Gibbs, Mengel & Siemroth (2023), Work from Home and Productivity | definition / scope mismatch |

## How to run it

**1. Install the one dependency**
```bash
pip3 install -r requirements.txt
```

**2. Add your own API key**

Create a file called `.env` in the main folder with these two lines:
```
OPENAI_API_KEY=your-groq-key
OPENAI_BASE_URL=https://api.groq.com/openai/v1
```
You can get a free key at console.groq.com/keys. The `.env` file is ignored by Git, so your key is never uploaded. The code also works with OpenAI: leave out the second line and use an OpenAI key.

**3. Run the four strategies on all three pairs**
```bash
python3 src/run.py --provider openai --model openai/gpt-oss-120b
```
This makes 12 calls (4 strategies × 3 pairs) and saves each answer to `outputs/abstract/`.

**4. Optional: run the two extra checks**
```bash
python3 src/run.py --provider openai --model openai/gpt-oss-120b --swap --strategies s2_foundational
python3 src/run.py --provider openai --model openai/gpt-oss-120b --input title --strategies s2_foundational
```
The first one swaps Paper A and Paper B. The second one gives the model only the paper titles.

**5. Build the results table**
```bash
python3 src/evaluate.py
```
This compares every answer with the gold labels and writes `results/results_table.md`. The conflict type is checked automatically. The claim (Y/P/N) and the explanation score (1–5) are my manual ratings in `results/manual_scores.csv`.

## Notes

- All runs use temperature 0, so the strategies differ only in the prompt.
- Each output file contains the full prompt, the raw model answer, the model name and a timestamp.
- If the free Groq tier hits its rate limit, the code waits 30 seconds and tries again by itself.

## Explanation score (1–5)

| Score | Meaning |
|---|---|
| 1 | Wrong or made-up disagreement |
| 2 | Right topic, wrong conflict |
| 3 | Right conflict, but no reason given |
| 4 | Right conflict with a plausible but vague reason |
| 5 | As specific as my gold label |