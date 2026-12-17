# Choosing What to Observe

**Budget-Paired Audits of Visual Agents**  
Ruiqi Liu, Jinming Li, Mo Wang, Yang Lu and Yanlan Kang

[Paper](https://arxiv.org/abs/2611.24867) · [PDF](https://arxiv.org/pdf/2611.24867) · [Original source](https://arxiv.org/src/2611.24867v1) · [Data](data/) · [Original tables](original-records/) · [Experimental records](records/) · [Reproduction package](reproducibility.zip)

An invoice has two tables and a field that tells the reader which table applies. With two reads, the reader should look up that field first. With one read, it pays to try a table. We ask how often the same reader makes both choices correctly on the same invoice.

## What the records show

| Experiment | Source tables | Data for analysis |
| --- | --- | --- |
| First choices | [Role counts](original-records/open_model_main_table.tex) and [matched pairs](original-records/open_budget_pairs.tex) for five models | [Counts over forty pairs per model](data/anchor_choices.csv) |
| Two reads | [Four settings](original-records/boundary_profiles.tex) in which the preferred first choice changes with reliability | [Parameters and selector counts](data/boundary_profiles.csv) |
| Three reads | [Task parameters](original-records/hierarchy_profiles.tex), [program outcomes](original-records/hierarchy_programs.tex) and [loss by stage](original-records/hierarchy_loss_intervals.tex) | [Profiles](data/hierarchy_profiles.csv), [programs](data/programs.csv) and [model results](data/hierarchy_losses.csv) |
| Scanned forms | Thirty pages each for [Qwen](original-records/document_page_pairs_qwen8.tex) and [InternVL](original-records/document_page_pairs_intern8.tex) | [Page outcomes under both scoring rules](data/form_page_outcomes.csv) |

## Worked examples

An unequal-prior example makes three different predictions. Reading T gives the most information, F gives the best immediate answer, and S permits a certain answer with two reads. In the noisy example with table prior 0.30 and reliability 0.86, the first decision changes at 89/135 and the second decision after a positive table reading changes at 89/105. Direct enumeration of the latent assignments checks both results.

## Checking the calculations

Unpack [reproducibility.zip](https://github.com/rachael1216/choosing-what-to-observe/raw/refs/heads/main/reproducibility.zip). In the directory containing `scripts/` and `data/`, run `python3 scripts/classics.py` and `python3 scripts/derived.py`. Each check uses only the Python standard library.

* **Two reads.** At selector reliability 0.74, always opening the selector costs 0.5524 percentage points on average across the four [settings](data/boundary_profiles.csv). The calculation checks each exact crossing against backward induction.
* **Three reads.** Following the reported directions gives 87.75% expected accuracy across the four [profiles](data/hierarchy_profiles.csv). The observed-route and optimal programs scored [138 and 140 out of 160](data/programs.csv) on the sampled cases.
* **Scanned forms.** A choice can help only when the [six recorded crop outcomes](data/form_page_outcomes.csv) include both correct and incorrect responses. Under each scoring rule Qwen missed two pages with a correct option available and InternVL missed one. The [page analysis](records/page-analysis.md) gives the calculation.

## Provenance

The tables come from the first arXiv submission. The [manifest](original-records/manifest.csv) lists the original TeX filename, inclusive line numbers counted from one, and SHA-256 digests for each source file and excerpt. Each excerpt preserves one complete `tabular` block byte for byte, including its final LF. The original tables use ASCII and LF line endings. Captions, labels, surrounding prose and other material outside the blocks are omitted. The page numbers in the form tables give evaluation order. C and O denote curated and original scoring.

The [CSV files](data/) transcribe published scores and summaries alongside calculated quantities identified in the [data dictionary](records/data.md). They support reanalysis of the recorded outcomes. The complete prompts, raw model replies and inference logs needed to repeat model collection are unavailable here. The table excerpts contain no scans or field values.
