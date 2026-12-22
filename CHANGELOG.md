# Changelog

## Unreleased

## 1.0.0 — 2026-12-22

- 1.0.0 marks the post-pilot stable contract.

### Fixed

- Allow exact slashless-to-slash 301 redirects to their built directory index while retaining all other Astro redirect shadow checks.

- Validate local Astro splat destinations and dynamic-only CSV targets as nonempty directory prefixes, allowing uploads without an index while retaining exact-target checks.

## 0.2.0 - 2026-12-20

- Verify astro-kit Workers redirects in every Astro environment and mirror build: require generated output, compare CSV sources/statuses, enforce uniqueness and Workers limits, and retain destination checks with explicit splat handling.
- Reject site-owned public redirects, redirect-source HTML and meta refreshes to redirect targets.
- Prepared only; hosted consumer validation and tagging remain release gates.

## 0.1.0 - 2026-12-20

### Fixed

- Check Astro output with `SITE_ENV` genuinely unset as well as explicit preview and production; keep Unlighthouse production-only. Include `.htm` mirror pages and decode legacy HTML safely so indexing failures produce clear assertions. Empty preview sitemap URL sets remain valid.
- Honor the caller's pnpm `packageManager` pin in Astro and Statamic CI, resolving Astro's manifest under `working-directory` and falling back to pnpm 12 only when no pnpm declaration exists.
- Align Astro redirect validation with astro-kit's Bulk Redirects contract: require absolute HTTP(S) targets, validate source URLs and normalized duplicates, and reject self-redirects and conflicting query flags while retaining same-site `dist/` checks.

### Added

- Reusable Astro workflow with caller `.nvmrc` support, pnpm 12, preview and production builds, sitemap and redirect-target validation, and preview indexing checks.
- Reusable Statamic workflow with PHP 8.4 minimum, Pest 5 verification, Composer audit, Pint, frontend build, tests, full static-cache warming, and cached-preview checks.
- Configurable Unlighthouse budgets and an optional production audit in both workflows.
- SHA-pinned actions and an actionlint 1.7.12 self-lint workflow.
- Caller integration requirements and immutable release-tag instructions.
