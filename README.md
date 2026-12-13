# Choosing What to Observe

Reproducibility records for **Choosing What to Observe: Budget-Paired Audits of Visual Agents** by Ruiqi Liu, Jinming Li, Mo Wang, Yang Lu and Yanlan Kang. The [original preprint and its source archive](https://arxiv.org/abs/2611.24867v1) provide the source for the reported measurements.

## Reproduce the figures and reported contrasts

Run from the repository root with Python 3.10–3.12.

~~~sh
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python scripts/verify_results.py
python scripts/render_figures.py --out figures
~~~

The verification script evaluates the fair anchor and hierarchy examples with exact rational arithmetic. It checks the reported budget-anchor losses and rebuilds the FUNSD contrasts and all eight confidence intervals from the page-level outcomes. The render script exports the three manuscript figures as vector PDFs.

## Records and data

| Resource | Contents |
| --- | --- |
| [Protocols](records/protocols.md) | Task construction, model interfaces, split sizes, resampling and deployment details |
| [Additional results](records/additional-results.md) | Hosted follow-ups, hierarchy controls, terminal-presentation tests and scoring sensitivity |
| [Data dictionary and provenance](records/data.md) | Units, column meanings and locations in the original source archive |
| [Recorded data](data/) | Anchor and trajectory summaries, one recorded trajectory, page-paired outcomes and system costs |
| [Exact evaluator](scripts/audit.py) | Binary posterior updates, optimal finite-horizon values and terminal loss |

The release supports independent reanalysis of the reported FUNSD page-level scores and re-rendering of all figures. A full inference rerun requires the original frozen input manifests, serialized prompts, model replies, model revisions and runtime logs. Those inputs are absent from the arXiv source archive used to prepare these records. The page indices are positions in the published evaluation order.
