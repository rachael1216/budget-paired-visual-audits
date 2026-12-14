# Choosing What to Observe

**Budget-Paired Audits of Visual Agents**  
Ruiqi Liu, Jinming Li, Mo Wang, Yang Lu and Yanlan Kang

[Paper on arXiv](https://arxiv.org/abs/2611.24867) · [Experimental protocols](records/protocols.md) · [Results by condition](records/additional-results.md) · [Data dictionary](records/data.md)

An invoice has two tables and a field that tells you which table applies. With two reads available, open that field first. With only one read, try a table. The study asks whether a visual agent changes its first choice when the same problem is put to it with less time to look.

This repository contains the data and calculations for the revised manuscript. The [original source archive](https://arxiv.org/src/2611.24867v1) is the source of the experimental measurements. The analyses below use those measurements and fixed mathematical examples.

## Reproduce the results

Use Python 3.10–3.12. Run the following commands from the repository root.

~~~sh
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python scripts/verify_results.py
python scripts/render_figures.py --out figures
~~~

The checks use exact fractions for the controlled decisions. They replay the recorded search, recompute losses on the budget pairs, count page-level agreements, and recover the eight paired FUNSD estimates and their 98.75% bootstrap intervals. The second command writes five vector PDFs. Neither script needs a GPU or a model API.

## Guide to the figures

| Figure | Question | Starting point |
| --- | --- | --- |
| 1 | When should a reader open the route field? | [Exact evaluator](scripts/audit.py) and [first choices](data/anchor_choices.csv) |
| 2 | How does the best choice depend on read reliability? | [Four sets of probabilities](data/boundary_profiles.csv) |
| 3 | At which read did a search lose value? | [Stage summaries](data/hierarchy_losses.csv) and [one recorded search](data/recorded_trace.csv) |
| 4 | On how many pages could changing the crop affect the score? | [Page outcomes](data/form_page_outcomes.csv) and [calculation](records/page-analysis.md) |
| 5 | Do the conclusions change with the comparator or the scoring rule? | [Paired estimates](data/form_contrasts.csv) and [costs](data/form_costs.csv) |

The page analysis explains why choosing well among six enlargements can yield a substantial gain even when reading the whole page once gives the best score. The [additional results](records/additional-results.md) cover hosted model comparisons, alternative scoring conventions and tests of how histories are presented.

## Scope of the records

The files permit independent analysis of the published correctness indicators and summaries. The original arXiv archive does not contain the complete frozen input manifests, serialized prompts, raw model replies, model revisions or runtime logs needed for a full inference rerun. Page indices give the evaluation order. No scans or personal details from the forms are distributed here.
