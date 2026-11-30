# Verification report — Miami-Dade draft learning preview

Verified November 30, 2026. This is a public draft review preview, not production publication approval.

## Actual executed checks

- Four Python integration tests passed using `python -m unittest discover -s tests -v`. They include metadata validation, arbitrary five-topic categories, source-body preservation, the six-page link/fragment graph, numeric citations/backlinks, noindex, responsive/native contents markup and actual HTTP serving behind a repository subpath.
- The actual JavaScript search code passed its Node contract tests, including multiword/case-insensitive search, combined category/query behavior, counts, empty state, reset/focus and harmless article-page initialization.
- The real-content validator passed against the five final Markdown sources. All complete reader bodies and references remain present; SEO/CMS production instructions remain outside reader HTML.
- JavaScript syntax check passed with `node --check assets/site.js`.
- Thirty-eight real Chrome checks passed locally after the final editorial correction, and 38 passed on the live HTTPS GitHub Pages URL. No check failures were returned.
- All 16 public HTML/asset/robots files returned HTTP 200 and were byte-identical to the tested generated files. The `.nojekyll` build-control marker is not counted as a reader asset.
- GitHub Pages build/deployment run 46430350990 succeeded for the initial content commit 80216fa1a133ba84fe9c97739535b33baeecc33a. Pages source was read back as main:/docs, status built, HTTPS enforced and no custom domain. Later documentation-only commits do not change generated site bytes; final deployment/source/bytes are rechecked before delivery completion.
- The separate Broward remote head was checked against the preservation record and remained 3e940332e0d5cd6856cdadeb64e141b7a28de02f. No production-domain changes were made.

## Browser coverage

Actual isolated Chrome/158.0.8127.37, not a DOM-only simulation: 1440-pixel desktop and 390-pixel mobile viewports; all five article pages; loaded illustrations; no horizontal overflow; visible draft/noindex state; valid source anchors; mobile contents collapsed/open behavior; table-of-contents navigation; search/filter/empty/reset behavior; library reading with JavaScript disabled; article-page errors monitored.

Desktop and mobile screenshots were inspected for clipped/overlapping text, missing images, draft/date/market identity and readable layout. Original editorial SVG art is labeled and is not a property photograph or official record. Browser QA artifacts remain local rather than exposing protocol helpers or private research in this repository.

## Content review boundary

Separate independent editorial/factual review read all five articles and matching fact reports and inspected supporting passages across 33 cited source bodies. Its one low-severity correction (parcel owners versus parcels) was applied in both the rental article and matching report before public generation and testing. All ten documents passed citation/bibliography/evidence gates. Research details and separate reports remain in the dedicated content workspace.

These gates are not certification of exhaustive current law, zoning/parcel permission, engineering condition, plagiarism clearance, physical-device behavior or assistive-technology compliance. Mobile viewport emulation is not physical iPhone/iPad testing. Noindex/nofollow and project-local robots directives are not access control or a guarantee against indexing. Source currentness is bounded by November 30, 2026 and must be refreshed before production publication or transaction-specific application.

## Reproduce local checks

    python -m unittest discover -s tests -v
    python tests/check_real_content.py --content content
    python build.py --content content --output docs
    node --check assets/site.js

The actual browser/HTTP evidence and Telegram delivery receipt are retained separately in the content project's research records. No paid service, installation, production-domain write or automatic Claude editorial API submission was used.
