# Author metadata required before submission

**Status: PENDING — submission blocker.** The manuscript carries a visible
placeholder instead of an author line. Nothing below has been confirmed by a
person; no name, affiliation, ORCID, funding source or contribution has been
inferred or invented. Git commit history is **not** used to assign authorship:
commits show who pushed code (including automated assistants), not who meets
authorship criteria.

## Confirmed from repository evidence

| Item | Value | Basis |
|---|---|---|
| Repository | `mythril33/Payload-Aware-Open-Set-Interference-Recognition-for-GEO-Transponders` | Git remote |
| AI assistance | Code, experiments, analysis scripts and manuscript drafts were produced with AI coding assistants (commit trailers) under researcher direction | Commit history; most venues require this to be disclosed and do not accept AI tools as authors |
| Third-party data | Fraunhofer FIOT release, Zenodo 10.5281/zenodo.21333335 | Protocol files |

## Required from the researcher(s) — fill in and confirm

```yaml
# Every field needs human confirmation. Leave unknown fields empty; do not guess.
authors:
  - full_name:            # as it should be printed
    affiliation:          # department, institution, city, country
    email:
    orcid:                # optional
    corresponding: false
    credit_roles: []      # from the CRediT list below; only roles actually performed
    approved_final_manuscript: false
corresponding_author:     # exactly one
funding:                  # grant numbers, or the exact sentence "This research received no external funding."
conflicts_of_interest:    # or "The authors declare no conflict of interest."
acknowledgements:         # people/organisations who helped but are not authors (their consent is needed)
ai_tool_disclosure:       # wording required by the chosen venue; see the draft below
data_availability_statement_approved: false
code_licence:             # the repository has no LICENSE file; choose one before citing it as "available"
preprint_licence:         # irrevocable on arXiv; must not relicense third-party data
```

CRediT roles to choose from: Conceptualization; Data curation; Formal analysis;
Funding acquisition; Investigation; Methodology; Project administration;
Resources; Software; Supervision; Validation; Visualization; Writing – original
draft; Writing – review & editing.

## Decisions only the authors can make

1. Who qualifies as an author (substantial contribution, drafting/revision,
   final approval, accountability) and in what order.
2. Whether the institution(s) must approve publication (employer clearance,
   export-control or defence-related review may apply to satellite-interference
   work; this cannot be assessed from the repository).
3. Whether to send the licence clarification request to the Fraunhofer dataset
   owners (`DATASET_LICENSE_REVIEW.md` §4).
4. Code licence and whether the simulated score tables are released under an
   open data licence.
5. Target venue and article category (`PUBLICATION_READINESS.md`).

## Draft AI-use disclosure (edit to the venue's required wording)

> Generative AI coding assistants were used to write and refactor code, run the
> pre-specified experiments, and draft and edit text. The authors reviewed and
> verified all code, results and text and take full responsibility for the
> content.

This sentence is a draft: it becomes true only once the authors have in fact
reviewed and verified the work.
