# Additional results from the original study

## Hosted budget pairs and value aids

An optimal budget switch is a branch-first decision at one read and a selector-first decision at two on the same binding and menu.

| Model | Input | Selectors at one read | Selectors at two reads | Optimal switches |
| --- | --- | ---: | ---: | ---: |
| GPT-5 mini | Image and map | 0/48 | 48/48 | 48/48 |
| GPT-5 mini | Map only | 0/48 | 48/48 | 47/48 |
| GPT-4.1 | Image and map | 48/48 | 48/48 | 0/48 |
| GPT-4.1 | Map only | 4/48 | 48/48 | 44/48 |

Across the 864 held-out moving-boundary decisions per model, GPT-4.1 records 480 exact hits and GPT-5 mini (low effort) records 567. On the 96 GPT-4.1 states at selector reliability 0.74, the baseline records 48 hits, the one-read posterior aid 44, and the exact two-read value aid 96. The two-read aid reduces mean opportunity loss by 0.5524 pp. At the shared reliability, GPT-5 mini selects the selector in 23, 23, 24 and 22 of 24 families across the four profiles, in the order shown in [the profile table](../data/boundary_profiles.csv).

## Hierarchy by profile

Every row reports 40 complete three-read episodes. Losses are in percentage points of expected answer accuracy. Bayes terminal accuracy is averaged over reached histories.

| Model | Profile | First | Reads 2–3 | Terminal | Bayes terminal (%) |
| --- | --- | ---: | ---: | ---: | ---: |
| Qwen3-VL-8B | Root-biased | 0.46 | 31.26 | 2.21 | 61.39 |
| Qwen3-VL-8B | Fair | 1.25 | 35.62 | 5.62 | 61.56 |
| Qwen3-VL-8B | Gate-noise | 0.73 | 16.82 | 11.96 | 65.51 |
| Qwen3-VL-8B | Flat root | 0.00 | 14.37 | 3.12 | 61.25 |
| InternVL3.5-8B | Root-biased | 0.44 | 28.37 | 20.11 | 64.14 |
| InternVL3.5-8B | Fair | 3.12 | 29.38 | 11.88 | 65.62 |
| InternVL3.5-8B | Gate-noise | 0.29 | 17.62 | 15.85 | 65.51 |
| InternVL3.5-8B | Flat root | 0.00 | 13.44 | 9.38 | 60.62 |
| MiniCPM-V4.5 (fast) | Root-biased | 0.36 | 35.04 | 7.10 | 56.33 |
| MiniCPM-V4.5 (fast) | Fair | 0.00 | 36.88 | 8.75 | 62.50 |
| MiniCPM-V4.5 (fast) | Gate-noise | 0.36 | 20.75 | 10.56 | 63.39 |
| MiniCPM-V4.5 (fast) | Flat root | 0.00 | 14.37 | 8.75 | 60.62 |

On the same 160 latent worlds, fixed role order has zero first-read loss and 37.42 pp of total acquisition loss. The observed-route rule and exact horizon policy reach zero acquisition loss and 138/160 and 140/160 realized correct, respectively, with distinct tie choices. Both program references use the declared observation model and the Bayes terminal decoder.

## Fixed-history answer presentation

The original study evaluates six public histories in three presentations per family (prose, a per-region ledger and an active-field control). All five open-weight configurations complete 720 confirmation queries each. The bootstrap retains repeated cases in 39 connected family components after accounting for a duplicate state. A positive gain indicates lower terminal loss from using the ledger. Entries are pp with 98.75% intervals.

| Model | Ledger minus prose | Ledger minus active-field control |
| --- | ---: | ---: |
| Qwen3-VL-4B | 0.42 [−3.10, 3.85] | 5.83 [1.22, 11.54] |
| Qwen3-VL-8B | 0.00 [−3.42, 3.10] | 3.75 [0.21, 7.50] |
| Qwen3-VL-32B | −1.67 [−4.27, 0.43] | −2.08 [−4.58, −0.40] |
| InternVL3.5-8B | −2.92 [−6.84, 0.85] | −3.54 [−7.92, 0.85] |
| MiniCPM-V4.5 (fast) | −2.92 [−8.54, 2.33] | −3.12 [−7.92, 1.71] |

## More detailed form scoring

The [page analysis](page-analysis.md) shows how the composition of the crop comparison changes under the two reference definitions. It also pairs the two crop procedures with native reading.

Original/revised text and base/punctuation-space normalization produce four scores on identical model outputs. The table gives one-crop selection minus the uniform cached reader in pp. The two diagonal cells enter the manuscript. The other two cells are descriptive.

| Reference text | Normalizer | Qwen3-VL-8B | InternVL3.5-8B |
| --- | --- | ---: | ---: |
| Original | Base | 10.56 | 2.22 |
| Revised | Base | 22.78 | 5.00 |
| Original | Punctuation-space | 20.56 | 2.22 |
| Revised | Punctuation-space | 24.44 | 5.00 |

For Qwen3-VL-8B, changing from original to curated scoring makes nine selected answers and ten native answers count as correct. Uniform-reader correctness increases from 71/180 to 100/180. For InternVL3.5-8B, the corresponding changes are eight selected answers, nine native answers and an increase from 80/180 to 123/180 in the probes. The paired page scores preserve both directions of every scoring comparison. Additional fixed-region, overview, blank, and oracle-location controls are in the [original preprint](https://arxiv.org/abs/2611.24867v1), in the appendix section “Three-Step and Natural-Form Confirmations.”
