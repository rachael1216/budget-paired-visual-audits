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

The checks replay the recorded three-read example, compute losses on the budget pairs, check the program references and recover all eight paired FUNSD contrasts and their 98.75% bootstrap intervals. The default drawing command writes seven PDFs. Neither script needs a GPU or a model API.

### Reproduce all nine figures

Figures 2 and 6 also use the source images. Obtain `confirmation/assets/confirm_00.png` from the [original arXiv source](https://arxiv.org/src/2611.24867v1) and `dataset.zip` from the [FUNSD authors](https://guillaumejaume.github.io/FUNSD/download/). Keep the FUNSD archive intact. With the two files in the current directory, run

~~~sh
python scripts/render_figures.py --out figures --stimulus confirm_00.png --funsd dataset.zip
~~~

The script checks the image hashes before plotting. The figure PDFs preserve vector labels and geometry. The archived window rendering and document scans remain raster data. See [image sources](records/data.md#illustrated-examples) for the meaning of each overlay.

## Guide to the figures

| Figure | Question | Starting point |
| --- | --- | --- |
| 1 | When should a reader open the route field? | [First choices](data/anchor_choices.csv) and [exact evaluator](scripts/audit.py) |
| 2 | Which allowance accounts for the difference between input formats? | [Hosted pairs](data/hosted_pairs.csv) |
| 3 | How does the best choice depend on read reliability? | [Four parameter profiles](data/boundary_profiles.csv) |
| 4 | Which gate leads to the answer? | [Hierarchy](data/hierarchy_profiles.csv) and [program comparisons](data/programs.csv) |
| 5 | At which read did a search lose value? | [Stage summaries](data/hierarchy_losses.csv) and [one recorded search](data/recorded_trace.csv) |
| 6 | Where does a field end? | [Two annotated FUNSD examples](records/data.md#illustrated-examples) |
| 7 | On how many pages could changing the crop affect the score? | [Page outcomes](data/form_page_outcomes.csv) and [calculation](records/page-analysis.md) |
| 8 | What changes with the comparator or scoring rule? | [Paired estimates](data/form_contrasts.csv) |
| 9 | How do calls and input tokens compare with whole-page reading? | [Costs](data/form_costs.csv) and [page outcomes](data/form_page_outcomes.csv) |

The [additional results](records/additional-results.md) cover hosted model comparisons, alternative scoring conventions and tests of how histories are presented.

## Scope of the records

The files permit independent analysis of the published correctness indicators and summaries. The original arXiv archive does not contain the complete frozen input manifests, serialized prompts, raw model replies, model revisions or runtime logs needed for a full inference rerun. Page indices give the evaluation order. No scans or personal details from the forms are distributed here.
