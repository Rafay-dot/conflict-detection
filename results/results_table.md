| Condition | Strategy | Pair | Gold type | Predicted type | Type ✓ | Claim (Y/P/N) | Claim token-F1 | Explanation (1-5) |
|---|---|---|---|---|---|---|---|---|
| abstract | s1_naive | siddiqui-pair1 | methodological_disagreement | methodological_disagreement | ✓ | Y | 0.19 | 4 |
| abstract | s1_naive | siddiqui-pair2 | methodological_disagreement | contradictory_results | ✗ | Y | 0.36 | 4 |
| abstract | s1_naive | siddiqui-pair3 | definition_scope_mismatch | contradictory_results | ✗ | Y | 0.27 | 3 |
| abstract | s2_foundational | siddiqui-pair1 | methodological_disagreement | methodological_disagreement | ✓ | Y | 0.67 | 4 |
| abstract | s2_foundational | siddiqui-pair2 | methodological_disagreement | methodological_disagreement | ✓ | Y | 0.34 | 5 |
| abstract | s2_foundational | siddiqui-pair3 | definition_scope_mismatch | definition_scope_mismatch | ✓ | Y | 0.92 | 4 |
| abstract | s3_fewshot | siddiqui-pair1 | methodological_disagreement | methodological_disagreement | ✓ | Y | 0.62 | 4 |
| abstract | s3_fewshot | siddiqui-pair2 | methodological_disagreement | methodological_disagreement | ✓ | Y | 0.47 | 5 |
| abstract | s3_fewshot | siddiqui-pair3 | definition_scope_mismatch | methodological_disagreement | ✗ | Y | 0.92 | 5 |
| abstract | s4_cot | siddiqui-pair1 | methodological_disagreement | methodological_disagreement | ✓ | Y | 0.63 | 4 |
| abstract | s4_cot | siddiqui-pair2 | methodological_disagreement | methodological_disagreement | ✓ | Y | 0.41 | 5 |
| abstract | s4_cot | siddiqui-pair3 | definition_scope_mismatch | definition_scope_mismatch | ✓ | Y | 0.92 | 4 |
| abstract_swap | s2_foundational | siddiqui-pair1 | methodological_disagreement | methodological_disagreement | ✓ | Y | 0.67 | 4 |
| abstract_swap | s2_foundational | siddiqui-pair2 | methodological_disagreement | methodological_disagreement | ✓ | Y | 0.35 | 5 |
| abstract_swap | s2_foundational | siddiqui-pair3 | definition_scope_mismatch | methodological_disagreement | ✗ | Y | 0.67 | 5 |
| title | s2_foundational | siddiqui-pair1 | methodological_disagreement | contradictory_results | ✗ | Y | 0.18 | 3 |
| title | s2_foundational | siddiqui-pair2 | methodological_disagreement | contradictory_results | ✗ | Y | 0.26 | 2 |
| title | s2_foundational | siddiqui-pair3 | definition_scope_mismatch | definition_scope_mismatch | ✓ | Y | 1.0 | 4 |

| Condition | Strategy | Type accuracy | Claims correct (Y) | Mean explanation score |
|---|---|---|---|---|
| abstract | s1_naive | 1/3 | 3/3 | 3.7 |
| abstract | s2_foundational | 3/3 | 3/3 | 4.3 |
| abstract | s3_fewshot | 2/3 | 3/3 | 4.7 |
| abstract | s4_cot | 3/3 | 3/3 | 4.3 |
| abstract_swap | s2_foundational | 2/3 | 3/3 | 4.7 |
| title | s2_foundational | 1/3 | 3/3 | 3.0 |
