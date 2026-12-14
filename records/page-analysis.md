# When a choice of crop can affect the score

Each row of the [page outcomes](../data/form_page_outcomes.csv) concerns one model, one question and one scoring rule. The six crop responses were obtained before comparison. A policy receives the score of its selected response. Drawing uniformly from the same six responses gives an exact baseline on the page.

## Which pages count toward the gain?

Let $k_i$ denote the number of correct crop responses on page $i$. When $k_i=0$ or $k_i=6$, every choice receives the same score. The table counts the remaining pages as mixed. The classification refers to **correctness**. Six distinct incorrect strings still give $k_i=0$.

| Reader | Scorer | Six correct | Mixed | None correct | Chosen on mixed pages | All probes on mixed pages |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| Qwen3-VL-8B | Curated | 12 | 14 | 4 | 12/14 | 28/84 |
| Qwen3-VL-8B | Original | 9 | 8 | 13 | 6/8 | 17/48 |
| InternVL3.5-8B | Curated | 20 | 3 | 7 | 2/3 | 3/18 |
| InternVL3.5-8B | Original | 13 | 2 | 15 | 1/2 | 2/12 |

For $m$ mixed pages out of $n$, let $s$ count the selected correct responses on those pages and let $h$ count all correct probes on them. Measured in percentage points, the gain over a uniform draw is $100(s-h/6)/n$. A reader who knew all the outcomes in advance could obtain at most $100(m-h/6)/n$ from the same responses.

| Reader | Scorer | Observed gain (pp) | Maximum possible gain (pp) |
| --- | --- | ---: | ---: |
| Qwen3-VL-8B | Curated | 24.44 | 31.11 |
| Qwen3-VL-8B | Original | 10.56 | 17.22 |
| InternVL3.5-8B | Curated | 5.00 | 8.33 |
| InternVL3.5-8B | Original | 2.22 | 5.56 |

This calculation uses the outcome of every menu entry. It describes the opportunities on the recorded pages after the experiment. A reader deciding where to look does not know which pages will be mixed. Both the gain and the bootstrap estimates use all 30 pages.

## What does the whole image recover?

The native and crop systems saw the same thirty questions. These paired counts use the curated references.

| Reader | Procedure compared with native | Both correct | Crop only | Native only | Neither |
| --- | --- | ---: | ---: | ---: | ---: |
| Qwen3-VL-8B | One crop | 23 | 1 | 2 | 4 |
| Qwen3-VL-8B | Two crops | 20 | 1 | 5 | 4 |
| InternVL3.5-8B | One crop | 22 | 0 | 3 | 5 |
| InternVL3.5-8B | Two crops | 22 | 0 | 3 | 5 |

For instance, Qwen gained one and lost five when using two crops. The net change was $100(1-5)/30=-13.33$ pp. This comparison includes the full cost and input differences between procedures. See [deployment counts](../data/form_costs.csv) for calls, input tokens and decoded image area.

## How to check the arithmetic

Run the [verification script](../scripts/verify_results.py) from the repository root. Its page summary checks that on constant-score pages the chosen response has the common score. It verifies the mixed-page counts and prints all four paired outcomes under both reference definitions. The [figure script](../scripts/render_figures.py) reads the same unaggregated rows for Figure 4. Additional [overview and coverage counts](../data/form_controls.csv) describe the fixed readers and selected rectangles. These are published aggregates, so they cannot identify which particular crop returned a given string.
