# Miami-Dade Home Guide — draft review preview

Five complete, original Miami-Dade educational articles for Claudine Bulek, with a browsable learning library, topic filters, search, full source references and responsive reading pages. This is a public review preview, not approval to publish on the production website.

Preview URL: https://mbulek2020.github.io/claudine-miami-dade-learning-preview/

Research cutoff: November 30, 2026. Statutory, tax, insurance and municipal guidance must be refreshed before production publication or transaction-specific use. Independent source-body/editorial review covered all five articles and matching fact reports; its one precision correction was applied. The full research/fact-check package is retained separately, not exposed in this repository.

Every page has visible draft labeling and noindex/nofollow. Crawler directives are not access control or an indexing guarantee. Project-local robots.txt is not the hosting origin's root policy. No changes are made to claudinebulek.com or the separate Broward project.

## Build and verify

Use the existing Python environment with `markdown` and Node.js. No paid service or new installation is needed.

    python -m unittest discover -s tests -v
    python tests/check_real_content.py --content content
    python build.py --content content --output docs
    node --check assets/site.js

GitHub Pages serves `main:/docs`. These commands only build and test local files; they do not publish or send messages. Synthetic fixtures exist only in temporary scratch during tests, never as public articles. Test-first evidence is retained in `tests/evidence/`.

Real-content checks compare complete reader bodies against independently rendered source Markdown, validate all local links/fragments and verify numeric source references/backlinks. Four foundation integration tests include actual Node search behavior and HTTP serving behind a project subpath. Real-browser and deployment results are described in TESTING.md when verified.

The full article source copies are in `content/`; generated pages and their assets are in `docs/`. SEO metadata and CMS/image production notes stay outside reader-facing bodies. Article categories come from metadata rather than a fixed legacy-topic array. `site_config.json` holds the guide identity and research date; changing a date does not itself reverify claims.

Reader-body input uses exactly one `<!-- BODY START -->` and `<!-- BODY END -->` pair and a terminal numeric bibliography. Required metadata includes SEO title, proposed slug, meta description, short summary and category. The builder rejects unknown citations and malformed/duplicate slugs before writing public output. Use a clean output directory when changing the topic set; it does not delete arbitrary directories.

Original editorial SVG illustrations and a house favicon are not photographs of properties or official records. General editorial learning-center layout inspiration does not imply Zillow affiliation or copied branding/content. Only verified contact destinations are used.

## Editorial limits

These are qualified consumer guides, not property-specific legal, tax, engineering, insurance, financing or rental-use approval. Inaccessible full code provisions and lookup limitations are not treated as cleared. No actual market-price averages, standard commission, available funding, personal transaction history or investment-return promise is invented. A future Claude refinement must preserve verified facts and references and introduce no new factual claims without review.
