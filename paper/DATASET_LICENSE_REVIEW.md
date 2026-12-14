# Dataset licence review — Fraunhofer FIOT / LC laboratory release

Reviewed 8 December 2026. Read-only: no one was contacted, no account was used,
and no permission has been requested or obtained. This is an evidence record,
**not legal advice**; where the sources do not settle a point it is marked
BLOCKED rather than interpreted.

**Status: BLOCKED (unresolved at source).** Every structured Zenodo field
states CC BY-SA 4.0; the only free-text licence statement — repeated in the
Zenodo description and in the upstream README — states CC BY-NC-SA 4.0. No
licence file, second record version or publisher policy breaks the tie.

## 1. Evidence (all accessed 2026-12-08)

| # | Source | Field | Finding |
|---|---|---|---|
| 1 | [Zenodo API record 21333335](https://zenodo.org/api/records/21333335) | `metadata.license` | `{"id": "cc-by-sa-4.0"}`; no `rights` field |
| 2 | Same record | `metadata.description`, "License" | "This work is licensed under a CC BY-NC-SA 4.0: Creative Commons Attribution-Noncommercial-ShareAlike" (link text is the CC BY-NC-SA URL; its `href` points to the GitHub repository) |
| 3 | [Zenodo landing page](https://zenodo.org/records/21333335) | "Rights" sidebar | "Creative Commons Attribution Share Alike 4.0 International"; the description on the same page shows the BY-NC-SA sentence |
| 4 | Zenodo exports (DataCite, Dublin Core, JSON-LD, DCAT) | `rightsList` | CC BY-SA 4.0 only (`rightsIdentifier: cc-by-sa-4.0`) |
| 5 | [Zenodo versions](https://zenodo.org/api/records/21333335/versions) | versions | One version (concept DOI 10.5281/zenodo.21333334), published 2026-07-13, `resource_type` "Data paper", access "open" |
| 6 | Zenodo record files | files | One 221,844-byte ZIP holding the repository snapshot and Git-LFS pointers, **not** the binary data |
| 7 | [README at pinned commit `2ae2c4d`](https://raw.githubusercontent.com/FelixOtt94/FIOT_LC_laboratory/2ae2c4d092db5a86de3ecdc058d8c3f2cbf97c26/README.md) | "License" | Same BY-NC-SA 4.0 sentence; header "Latest update: 2024-10-30" |
| 8 | Repository tree at the pinned commit (= `master` = tag `dataset`) | 14 files | No `LICENSE`, `COPYING`, `CITATION.cff` or `.zenodo.json`; the two `data.7z` archives are Git-LFS objects (FIOT: 364,187,305 B, SHA-256 `f1a062cc…a2d8`; LC: 2,216,728 B) |
| 9 | README "References" | citation request | "please consider citing" Brieger et al., ION GNSS+ 2022, doi 10.33012/2022.18586 |
| 10 | [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/legalcode) / [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/legalcode) | §1(a), §2(a)(1), §3 | The two licences differ only in the NonCommercial element. Both require attribution when the material is shared and ShareAlike when *Adapted Material* is shared; "Adapted Material" is defined by reference to what requires permission under copyright |
| 11 | [CC FAQ](https://creativecommons.org/faq/) | dual licensing; adaptation; data mining | Deliberate dual licensing lets a reuser choose; whether a use is an adaptation "depends primarily on the applicable copyright law"; mining that does not exercise an exclusive right does not rely on the licence. The FAQ has **no entry** on contradictory or accidental licence statements |
| 12 | [Zenodo policies](https://about.zenodo.org/policies/), [terms](https://about.zenodo.org/terms/) | licences | Reuse "is subject to the license under which the data objects were deposited"; the uploader is responsible; Zenodo does not monitor compliance. No rule on precedence between the licence field and the description was found |

Not obtained: the GitHub API `license` field (HTTP 403 from this session's
proxy), the Fraunhofer GitLab project pages (connection refused/reset),
`support.zenodo.org`, and IEEE DataPort listings of sibling datasets.

## 2. Established and open

Established: the two statements genuinely conflict; there is a single record
version; the binary archives used here are distributed through GitHub LFS next
to the README that says BY-NC-SA, not as Zenodo files; the authors ask for the
ION GNSS+ 2022 citation.

Open (cannot be settled from the sources): which licence the rights holders
intend; whether the BY-SA field was deliberate; which statement governs the
LFS-hosted archives; whether trained weights, per-recording score tables or
down-scaled images are "Adapted Material".

## 3. Asset-by-asset position

"Stricter reading" = treat the data as CC BY-NC-SA 4.0 until the owners say
otherwise. The project follows it.

| Asset | Source | Declared licence | Conflicting evidence | Intended use | Permission status |
|---|---|---|---|---|---|
| Raw FIOT/LC archives (`data.7z`), extracted `.npy` images | Publisher (GitHub LFS, pinned commit) | BY-NC-SA 4.0 (README, description) | BY-SA 4.0 (Zenodo fields) | Local non-commercial research only | **Use: permitted under either reading. Redistribution: not done.** Not in Git, not in supplementary material |
| Publisher split lists (`train_FIOT.txt`, `test_FIOT.txt`) | Publisher | Same conflict | Same | Read locally; only their SHA-256 values are recorded | Not redistributed. Hashes and counts are facts about the files |
| Derived model inputs (`3×128×64` down-scaled images) | This project, from publisher images | Would inherit ShareAlike if they are Adapted Material and are shared | Whether they are Adapted Material is jurisdiction-dependent | Local only | **BLOCKED for release.** Not shared |
| Figures showing publisher spectrogram images | — | — | — | None exist: no figure in the paper reproduces a publisher image | Not applicable; **do not add one** while the licence is unresolved |
| Trained weights (FIOT fits) | This project | Unclear whether Adapted Material | Same conflict would decide NC | Local only | **BLOCKED for release.** Kept outside Git |
| Per-recording score tables keyed by publisher recording ID | This project | Unclear | — | Local audit | Kept outside Git (conservative); aggregate statistics only are committed |
| Aggregate statistics (counts, accuracy, AUROC, intervals), result figures drawn from them | This project | Not copies of the licensed material | — | Paper tables/figures, repository | Published with attribution to the dataset DOI and to Brieger et al. 2022. Considered low-risk under either licence; **not confirmed by the owners** |
| Source code (`research/public_data/`, `research/geo_pub/`) | This project | Project code; contains no publisher data | — | Repository | No dataset constraint. The repository itself has no top-level licence file — an author decision (see `AUTHOR_METADATA_REQUIRED.md`) |
| Manuscript text | Authors | Authors' choice at submission | A venue requiring CC BY for all content is compatible only because no publisher image or file is reproduced | Submission | Open pending venue choice; choose a licence that does not purport to relicense third-party data. An arXiv licence choice is irrevocable |
| Simulated GEO observations and their score tables | This project's simulator | Project's own | None | Repository (score tables), local (raw arrays) | No third-party constraint |

## 4. What unblocks this

A written statement from the dataset owners, or a corrected public record, that
answers: (a) CC BY-SA 4.0 or CC BY-NC-SA 4.0 for the two `data.7z` archives, the
split/label files and the README; (b) whether the BY-SA Zenodo entry was
intended; (c) whether academic publication of aggregate results is regarded as
NonCommercial; (d) whether trained weights or derived features are regarded as
Adapted Material; (e) preferred attribution (Zenodo DOI, ION GNSS+ 2022 paper,
or both). Public contacts listed in the README: Felix Ott, Lucas Heublein and
Tobias Brieger, Fraunhofer IIS, Nürnberg. **Sending this request needs the
authors' explicit decision; it has not been sent.**

Until then the paper states the discrepancy, cites both the Zenodo record and
the requested ION GNSS+ 2022 paper, and releases no publisher image, split file,
derived image, per-recording table or FIOT-trained weight.
