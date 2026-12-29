# PubMed harvest search strategy, dates and coverage

MCK-383. On Oct 30, 2026, Shawn recorded that the PubMed harvest of papers matching cannabis keywords up to July 2026 was complete. This document reconstructs what can be recovered from the repository at `5ec90ca5`, its git history, and an existing database snapshot. No original harvest manifest or run log was found. Details that could not be recovered are marked **unknown**.

## Original harvest

| Item | Record |
|---|---|
| Database | PubMed, according to Shawn's Oct 30 statement. The code also supported Semantic Scholar, manual PDF uploads and manual harvests, so the stored corpus is not necessarily PubMed-only. |
| Exact search terms and Boolean syntax | **Unknown.** |
| Date the original search was run | **Unknown.** The earliest `date_harvested` value in the snapshot below is June 1, 2026. |
| Publication or Entrez date limits | **Unknown.** The reported coverage is "up to July 2026"; the exact cutoff date and the date field used are not recorded. |
| Language, species or publication-type limits | **Unknown.** No language or species limit is hard-coded in the initial or current harvest pipeline. |
| Number of PubMed hits and number excluded during the original run | **Unknown.** |

The separate file `data/pubmed_metadata_split_v0.1.json` is not a record of the original search. It contains bibliographic metadata fetched for 27 PMIDs from a split manifest on Oct 30, 2026 UTC.

## Queries recorded in the code

The daily scheduler has used this query since the first commit, `960e19b` (June 3, 2026):

```text
cannabis OR cannabinoid OR marijuana
```

This is evidence of the configured daily query. It is not evidence that the original bulk harvest used the same query. The harvest dialog in that first commit gave the same query as a suggestion. Admins supply their own query for manual harvests, and those historical queries were not recovered. `config/harvest_query.txt`, mentioned in the [daily harvest design note](../pipeline/daily-pubmed-harvest-design.md), is not present in the repository or its history.

| Period | Configured daily harvest |
|---|---|
| Initial commit, June 3, 2026, through at least July 15, 2026 (`30ca6ab`) | Ran the daily query with `max_results=200`, skipped existing PMIDs, and passed no date range. It then ran `purge_unrelated`. The scheduler checked hourly and ran when the stored daily-run date differed from the current date. |
| Change of Aug 26, 2026 (`0fe10a5`) onward | Added a PubMed Entrez-date filter. This is after the July 2026 cutoff. |
| Current main (`daily_harvest.py`) | Same query, with `max_results=0` to request the full window, subject to `HARVEST_ABSOLUTE_MAX` (default 50,000). The window starts at the last recorded daily run, or three days before today if there is no such date, and ends today. Both ends are inclusive: `(cannabis OR cannabinoid OR marijuana) AND (YYYY/MM/DD:YYYY/MM/DD[edat])`. |

## Retrieval and filtering in the code

The initial `harvest.py` already searched PubMed through NCBI E-utilities, using the history server to fetch records in batches of up to 500 and falling back to a direct search limited to 9,999 results. It also searched Semantic Scholar to broaden the corpus. It merged records by PMID, DOI or title and skipped PMIDs already in the catalog when updating.

Before ingestion, `is_cannabis_related` in `extractor.py` checks the title and abstract and removes records with no cannabis-related term or with acronym collisions, such as other meanings of "CBD". The daily scheduler then runs `purge_unrelated.py`. The exact versions of these filters used for the original bulk harvest are unknown.

The annotation guide separately excludes surveys, market studies and re-analyses of earlier trials from CRN study sets (Shawn, Oct 29, 2026). That is a later study-set rule, not a documented filter on the original PubMed search.

## Coverage observed in a later database snapshot

These counts come from an existing copy of the `papers` table taken on Nov 1, 2026. Only rows whose stored `date_harvested` is on or before July 31, 2026 are included. Because the copy is later, rows deleted before Nov 1 are missing, and rows updated later may have changed. The counts therefore describe the retained rows, not the total originally retrieved.

| Stored harvest date | Retained rows |
|---|---:|
| June 1, 2026 | 21,030 |
| June 2–30, 2026 | 383 |
| July 1–31, 2026 | 230 |
| **Total** | **21,643** |

- Publication years among these rows range from 2007 to 2026. This is the observed range; it does not establish that the search started in 2007.
- Some rows with stored publication dates after July 2026 have harvest dates on or before July 31, 2026, so the stored data do not show a strict July 31, 2026 publication-date cutoff.
- The latest stored harvest date in July is July 17, 2026. The next retained rows are dated Aug 24, 2026. Rows could have been added and later removed, so this gap alone does not prove that no search ran between those dates.
- The full snapshot also contains later harvests; those are outside the table above.

This reconstruction does not establish that the corpus contains every PubMed paper about cannabis through July 2026. Completing the missing details would require the original search log or a record from the person who ran that harvest.
