# Adjudication guide

MCK-409. This guide records the reference-set rules Shawn approved on Nov 1, 2026 (CRN reference-set Methods plan v0.2 and its amendment). It does not add scientific definitions. Labelling rules remain in the [annotation guide](annotation-guide-draft.md).

## Who decides

- The biomedical lead adjudicates disagreements. An agent does not make the final decision.
- In the 36-paper reference-set experiment, the biomedical lead adjudicates the 28 papers that only the graduate reviewer labels.
- On the 8 overlap papers, the biomedical lead's first submitted entry is the reference. There is no separate adjudicator. Agreement between the graduate reviewer and the biomedical lead is measured on their first submitted versions.
- The exception for the 8 overlap papers applies only to that experiment.

## Before comparing

Reviewers label from the paper text. They must not see PubMed MeSH headings or earlier AI classifications while labelling. See the evaluation guardrails in the [annotation guide](annotation-guide-draft.md).

Compare one paper, one track and one field at a time. A track is a separate experimental system: in vivo, in vitro or clinical. Two animal models in one in vivo study are one track. The main track is the one the aim or abstract leads with.

Papers can have multiple tracks. The biomedical lead and graduate reviewers label every track. In the reference-set experiment, arm scoring uses the main track only.

## Deciding whether two entries differ

| Subject | Rule |
|---|---|
| Study type | Use the authors' own description. Confirm it against the methods. If the author's description or abstract and the methods disagree, flag the disagreement. |
| Production route recorded only as "injection" | Score as unclear, with no partial credit. |
| Production `strain_normalized` | Compare with `chemotype_reported`. |
| Doses | Match only when equal after conversion to the same unit. There is no percentage tolerance. |
| mg/mL and µM | Convert only when the paper states the molecular weight. Otherwise mark the comparison unclear; do not count it as a miss. |
| `research_type` and `clinical_subtype` | Use the pending lists and mark them provisional. |

Other fields follow the existing provenance, missingness and never-infer rules in the [annotation guide](annotation-guide-draft.md). Keep the original values separate; do not silently blend them or average conflicting doses.

## Recording the result

Store the reference record separately in the development reference store. Never write it to the live database or overwrite the original entries.

A concept that the contract cannot represent is logged separately from misses. If it appears in at least three papers, it becomes a proposal to change the contract. New vocabulary values need biomedical lead approval.

## Still open

This guide does not change the remaining parts of Q16: precision and recall gates, Label Studio workflow, voice capture (still off), or the `label_status` values allowed by the schema. Paper 38443355 remains out of scope pending Shawn's ruling.
