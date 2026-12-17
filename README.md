<p align="center">
  <a href="https://arxiv.org/abs/2611.24867"><img src="assets/impf-ai.png" width="370" alt="Institute of Medical Philosophy &amp; Future AI (IMPF-AI)"></a>
</p>

<h1 align="center">Choosing What to Observe</h1>
<p align="center">
  <strong>Budget-Paired Audits of Visual Agents</strong>
</p>
<p align="center">
  Ruiqi Liu &nbsp; · &nbsp; Jinming Li &nbsp; · &nbsp; Mo Wang &nbsp; · &nbsp; Yang Lu &nbsp; · &nbsp; Yanlan Kang
</p>
<p align="center">
  <a href="paper/choosing-what-to-observe.pdf"><strong>Revised paper (PDF)</strong></a> &nbsp; · &nbsp;
  <a href="https://arxiv.org/abs/2611.24867">arXiv</a> &nbsp; · &nbsp;
  <a href="original-records/">Original tables</a> &nbsp; · &nbsp;
  <a href="data/">Data</a> &nbsp; · &nbsp;
  <a href="https://github.com/rachael1216/choosing-what-to-observe/raw/refs/heads/main/reproducibility.zip">Reproduction package (ZIP)</a>
</p>

An invoice has two price tables. An entry at the top tells you which one applies. With time to read two entries, you would begin at the top. **Where would you begin if you could read only one?**

<p align="center">
  <a href="paper/choosing-what-to-observe.pdf"><img src="assets/teaser.jpg" width="100%" alt="With two reads the route leads to the right table. With one read a table gives 75% expected accuracy and the route gives 50%. The panels compare five models, three-read searches and thirty scanned forms."></a>
</p>

## The same invoice, twice

Two models chose the route on all forty two-read trials. Both also chose it every time they had just one read. Across [five open-weight models](data/anchor_choices.csv), none made the best opening choice at both budgets on a single matched pair.

The [three-read searches](data/hierarchy_losses.csv) tell us when the reader went astray. For each of three models, the first decision cost less than one percentage point in expected accuracy. The next two together cost 22 to 27 points.

On [thirty scanned forms](records/page-analysis.md), Qwen3-VL-8B picked a successful crop on twelve of the fourteen pages where the choice mattered. Under the same curated scoring rule, reading the whole page once gave 25 correct answers, one more than selecting a crop.

## Research materials

- [Original tables](original-records/) and [source manifest](original-records/manifest.csv) preserve eight numerical tables from [the first arXiv submission](https://arxiv.org/src/2611.24867v1).
- [Data](data/) and the [column guide](records/data.md) cover first choices, search histories, page outcomes and reading costs. The [protocols](records/protocols.md) describe the experiments and scoring rules.
- [Download the reproduction package](https://github.com/rachael1216/choosing-what-to-observe/raw/refs/heads/main/reproducibility.zip) to check the calculations, including the four switching thresholds and eight paired intervals. The archive contains the data, numerical checks and reference output. Full model replies and inference logs are unavailable.
