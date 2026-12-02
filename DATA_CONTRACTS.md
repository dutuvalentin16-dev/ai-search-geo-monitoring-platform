# Data contracts and analytical definitions

| Metric | Definition |
|---|---|
| Sample coverage | Successful / scheduled observations; report failures separately |
| Brand visibility | Successful answers mentioning brand / successful answers |
| Share of voice | Unique brand-answer pairs for brand / all tracked brand-answer pairs |
| Mean position | First-mention ordinal among tracked brands, conditional on being mentioned |
| Own citation coverage | Successful answers with at least one exact owned-host URL / successful answers |
| Domain coverage | Distinct successful answers citing domain / successful answers |
| Citation position | First observed ordinal of an explicit URL among deduplicated URLs |
| GSC CTR | Sum clicks / sum impressions within one table, null when impressions are zero |
| Query group impression share | Google-reported 20-point band; do not infer exact value |
| Referral conversion rate | Attributed conversions / recorded referral sessions |

A successful answer may mention multiple brands; visibility does not sum to 100%. Share of voice does if at least one tracked mention exists. Failed responses do not enter either denominator. Wilson intervals shown in the demo are descriptive binomial approximations, not population confidence bounds; prompt repetition and engine clustering violate independence. No causal inference or significance claim is made.

## Local CSV input

English export headers: `Date`, `Top pages` (or `Page` / `Pages`), `Country` or `Device`, `Clicks`, `Impressions`. Counts are nonnegative integers; missing symbols are rejected, not imputed. CTR input is ignored and recomputed. Google exports can encode missing metrics as zero; the importer cannot recover information lost in the export. One CSV table per report dimension. Keep metadata about property, date range, search type and export completeness separately. Date values are PT, as in GSC. Device is supported only for Search AI, not Discover AI. Discover is page-aggregated across dimensions.

## Local JSONL response input

Each line has `id` (unique), `engine` (user-supplied label), `status` (`ok` or `failed`), `text` (authorized answer content), and `citations` (explicit HTTP(S) URLs in observed order). Optional `sentiment` is a mapping of mentioned brand to human label: positive, neutral, negative, mixed, unclassified. Missing labels stay unclassified. Failed records must not contain answer evidence. No request is made to an engine, and no claim is made that an API response reproduces a consumer product's behavior. Local import strips answer text from its normalized output, but the result may still be confidential; keep it private.

## Opportunity rules

Prompt rules require at least 30 successful samples in scope. Competitive gap above 5 percentage points or own citation coverage below 25% triggers review. GSC page rules require at least 1,000 impressions and CTR below 1.5%. These are transparent illustrative thresholds, not industry benchmarks. The exact URL evidence matrix juxtaposes two independent measurement systems without attributing GSC clicks to tracked prompts. Use real authorized data and qualitative review before making decisions.
