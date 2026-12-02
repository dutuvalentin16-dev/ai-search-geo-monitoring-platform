# Architecture

```mermaid
flowchart LR
 A[Deterministic prompt panel] --> B[Python entity extraction]
 B --> C[SQLite run, mention and citation tables]
 D[Independent GSC fixture tables] --> E[Canonical public snapshot]
 F[Referral fixture] --> E
 C --> E
 E --> G[Static enterprise dashboard]
 E --> H[Read-only reporting API]
 I[Authorized GSC CSV] --> J[Private normalization]
 K[Authorized response JSONL] --> J
 J --> L[Ignored private JSON reports]
 M[Unit/API/Chromium/Docker CI] --> N[Verified Pages artifact]
 G --> N
```

## Boundaries

The public exporter regenerates the canonical fixture independently and requires exact equality before writing any file. The API independently regenerates only canonical synthetic rows. Private imports do not call the public renderer; their output paths must resolve within `private/`. Do not commit any private input files. The browser only reads embedded JSON and never calls providers; Google Fonts are optional and have system fallbacks.

## Model

`run`: one scheduled response sample, unique on date × engine × prompt × repeat. Failed runs are explicitly retained. `mention`: one tracked brand per successful answer, with first mention order. `citation`: one explicit URL per successful answer, preserving first source order. Foreign keys and unique constraints enforce the grains. GSC Search dates/country/device are property-grain totals; Search pages are URL-grain. Discover is page-aggregated across dimensions. Each exported table is separate. Query groups are independent category-level observations with interval-valued share. Referral sessions and conversions are at date × source grain. No synthetic joins between Google query groups and tracked prompts. The exact URL evidence table is a side-by-side comparison, not click attribution.

## Validation

Raw extraction totals are checked against the SQLite aggregates. The Python validator checks observations, repeated sample keys, successful denominator, mention ordering, citation identity, own brand and source totals, GSC count bounds, query-group bands and referral metrics. Browser checks independently verify eight invariants before rendering. CI also checks generated-output drift, local API behavior and Docker health. The dashboard is static and does not expose a production service.
