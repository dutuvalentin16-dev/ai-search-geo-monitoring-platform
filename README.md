# AI Search & GEO Intelligence Platform

Independent SEO/GEO portfolio project that combines repeatable AI-response analysis, brand/competitor visibility, source citation intelligence, Google Search Console generative AI reporting, referral analytics and evidence-based content opportunities. Python, SQLite, FastAPI and an enterprise light/dark dashboard. **All public data is synthetic.** No affiliation with Google, Peec AI or any model provider.

[Architecture](ARCHITECTURE.md) · [Data contracts](DATA_CONTRACTS.md) · [Interactive demo (after Pages deployment)](https://dutuvalentin16-dev.github.io/ai-search-geo-monitoring-platform/)

## Why it matters

Google's December 1, 2026 Search Console update introduced AI clicks and CTR for Search and Discover and started a gradual rollout of AI query groups with impression-share bands. This workspace demonstrates how to interpret these reports alongside, but not conflate them with, sampled AI answers and independent analytics sessions. The visibility and citation modules are independently implemented, inspired by the measurement concepts used in tools such as Peec AI; no code or proprietary data is copied.

## Reproducible demo

- 12 prompts × 5 fictional engine-label datasets × 2 repeats × 30 days = 3,600 scheduled samples; 3,507 successful, 93 failed.
- 6,914 unique brand-answer mention pairs and 7,774 unique answer-URL citation pairs. Four fictional brands and reserved `.test` domains.
- Ten interactive views: overview, competitors, prompts, citations, GSC AI performance, query groups, referrals, GEO opportunities, data quality and methodology.
- Separate Search AI (AI Overviews + AI Mode) and Discover AI tables for date, page, country and Search-only device; weighted CTR, independent table scope, and explicit coverage caveats.
- Query-group impression-share bands; never convert bands to precise observations.
- Exact URL evidence matrix comparing GSC page metrics and sampled own citations without attributing clicks to individual prompts.
- Transparent rule-based review queue, not predicted uplift or a causal model.
- Private CSV and JSONL import tools; human sentiment labels accepted and unlabeled mentions remain unclassified.

## Run locally

Python 3.11+; the core pipeline uses the standard library.

```bash
python -m geo.pipeline
python -m http.server 8000 --directory docs
```

Open `http://localhost:8000` or `docs/index.html`. The dashboard uses an embedded, read-only snapshot. Engine, topic and time filters apply only to prompt-sample views; independent GSC and referral views retain their own scope.

## Import actual authorized data locally

Export the dedicated generative AI report in English from Search Console. Import **one report dimension at a time**. Use only a consistent property, date range and search type for comparisons; do not merge date, page, country and device marginal exports as if they were a fact table. Save real files exclusively under ignored `private/`.

```bash
python -m geo.import_gsc examples/gsc_dates.csv --surface search_ai --dimension date --output private/gsc.json
python -m geo.import_observations examples/observations.jsonl --brand 'Aster Workspace' --brand 'Cobalt Desk' --owned-host aster.example.test --output private/observations.json
```

The GSC importer accepts English count columns and recomputes CTR. The second importer accepts authorized responses from external tools after mapping to the documented JSONL contract. It deduplicates brand mentions and explicit citations, distinguishes failure from absence, and aggregates optional human labels. These outputs are private JSON reports; the public dashboard does not display imported live data. The currently documented Search Analytics API has no dedicated generative AI `type`; no fictitious API filter or Peec integration is claimed.

## API and CI

```bash
pip install -r requirements-dev.txt
uvicorn geo.api:app --host 127.0.0.1 --port 8000
```

Open `/docs` for OpenAPI. Read-only endpoints: `/health`, `/v1/visibility?engine=Gemini`, `/v1/gsc?surface=search_ai&dimension=page`, `/v1/observations?limit=20`, `/v1/query-groups`, `/v1/referrals`. No raw external answers, ingestion endpoints or credentials are exposed.

```bash
python -m unittest discover -s tests -v
python -m playwright install chromium
python tests/browser_smoke.py
docker build -t geo-demo .
docker run --rm -p 127.0.0.1:8000:8000 geo-demo
```

The 48 Python/API tests cover extraction, denominators, reconciliation, weighted CTR, import rejection, sentiment labels, canonical-only rendering and API scope. Chromium acceptance covers desktop/mobile, both themes, navigation, filters, evidence inspection and exports. CI rebuilds and compares generated files, runs browser tests, smoke-tests Docker and deploys static files to Pages only after the test job passes. Set Pages source to GitHub Actions on first setup. The `.gitattributes` file marks generated HTML as generated code for honest language statistics.

## Limitations

No live ChatGPT, Gemini, Perplexity, AI Mode, AI Overviews, GSC, GA4 or Peec AI API calls are made. The November fixture is a hypothetical replay under the new December reporting schema, not evidence that these metrics were accessible in November. No automated sentiment classifier or claim of population confidence is made. Brand matching is literal and may miss aliases, misspellings or contextual meanings. Position is order of first mention, not search rank. Citation rate counts explicit owned URLs, not every retrieved source. Referral revenue is not incrementality. The platform does not promise ranking changes, generate low-value pages or misrepresent simulated numbers as client outcomes.

## References (checked December 2, 2026)

- [Google Search Central: Dec 1 reporting update](https://developers.google.com/search/blog/2026/12/search-generative-ai-insights)
- [Search Console generative AI report](https://support.google.com/webmasters/answer/16984139?hl=en)
- [Search Analytics API contract](https://developers.google.com/webmaster-tools/v1/searchanalytics/query)
- [Peec AI visibility measurement concepts](https://peec.ai/product/ai-visibility)
