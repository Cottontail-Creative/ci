# Cottontail CI

Reusable GitHub Actions workflows for Astro and Statamic sites. Both build and check preview and production output. They require no caller secrets and do not deploy anything. This repository is public so both public templates and private sites can call it.

## Call a workflow

Add `.github/workflows/ci.yml` to an Astro site:

```yaml
name: CI

on:
  push:
    branches: [main]
  pull_request:

permissions:
  contents: read

jobs:
  ci:
    uses: Cottontail-Creative/ci/.github/workflows/astro.yml@v1.0.0
    with:
      unlighthouse: false
      budget: 90
```

For a Statamic site, use the same triggers and permissions with this job:

```yaml
jobs:
  ci:
    uses: Cottontail-Creative/ci/.github/workflows/statamic.yml@v1.0.0
    with:
      unlighthouse: false
      budget: 90
```

Sites pin an exact release tag, as shown with `v1.0.0` above. There is no floating `v0` tag, and published tags never move. With the shared Renovate preset installed, sites receive reviewable workflow-version updates:

```json
{
  "$schema": "https://docs.renovatebot.com/renovate-schema.json",
  "extends": ["github>Cottontail-Creative/renovate-config"]
}
```

Sites in this workspace set `unlighthouse: false` and run Lighthouse by hand per the workspace’s `docs/testing.md`. The optional audit input remains available.

## Astro inputs

| Input | Type | Default | Behavior |
| --- | --- | --- | --- |
| `budget` | number | `90` | Minimum Unlighthouse score, between 1 and 100. |
| `node-version` | string | `'24'` | Fallback when the caller has no `.nvmrc`; must satisfy its dependencies. |
| `unlighthouse` | boolean | `true` | Run the production audit. `false` skips only the audit. |
| `working-directory` | string | `'.'` | Site directory relative to the caller repository root. |

The workflow uses the site's `.nvmrc`, then the caller repository root's `.nvmrc`, then `node-version`. It installs the pnpm version declared in the site's `package.json` `packageManager` field, falling back to pnpm 12 when no pnpm declaration exists. The manifest is resolved under `working-directory`. It restores the pnpm cache, installs with `--frozen-lockfile`, and runs `pnpm build` separately with `SITE_ENV` unset, `SITE_ENV=preview`, and `SITE_ENV=production`. The unset case removes the variable from the build and check processes to match Laravel Cloud previews.

Sites SHOULD pin `packageManager` to `pnpm@<exact>` in `package.json` so local development and CI use the same version. Both workflows leave the action's `version` input empty when this field declares pnpm, allowing [pnpm/action-setup](https://github.com/pnpm/action-setup/tree/v6.1.1#inputs) to use the caller's pin without a conflicting version input.

The caller must commit `package.json`, `pnpm-lock.yaml`, and preferably `.nvmrc` containing `24`. Its `build` script must emit `dist/`. No secret or production service is needed to build the fixture.

The output checks require:

- HTML output (`.html` and `.htm`, case-insensitive) and `dist/robots.txt` in all three builds. HTML is decoded as UTF-8 with replacement for invalid bytes so legacy mirror encodings still receive indexing checks.
- Both unset and explicit preview HTML with `noindex, nofollow` in the head, robots disallowing all crawling without crawler exceptions, and no page URLs in preview sitemaps. Empty `<urlset/>` sitemaps are accepted, including those emitted by mirror previews.
- Production robots that do not disallow all crawling, and a nonempty sitemap for Astro sites. Every `<loc>` in `sitemap*.xml` must resolve to a file in `dist/`, including sitemap-index references. Directory `index.html` and flat `.html` routes are supported. Sites with a `mirror/` directory may omit a sitemap; any sitemap they emit is still checked.
- If present, a valid `redirects.csv` with no header and 2–7 columns in this order: `source,target,status,preserve_query_string,include_subdomains,subpath_matching,preserve_path_suffix`. Trailing columns may be omitted. Sources use `host/path` without a scheme, credentials, port, query, fragment, or literal path brackets. Targets must be absolute HTTP(S) URLs without credentials, including same-site targets. URLs cannot contain raw whitespace, control characters, or backslashes. Status is empty or 301/302/307/308; flags are empty or uppercase `TRUE`/`FALSE`. Normalized duplicate sources, direct self-redirects, and target queries combined with `preserve_query_string=TRUE` fail. Quoted CSV fields, doubled quotes, BOM, CRLF, and blank lines are supported. Same-site targets, identified by sitemap and redirect-source hosts, must exist in `dist/`; other hosts are external. These rules match astro-kit's redirect format.

The production audit serves `dist/` on port 4321 and runs `unlighthouse-ci@0.20.0` with the input budget. The workflow validates Workers static-assets redirects but the local audit server does not execute them.

## Statamic inputs

| Input | Type | Default | Behavior |
| --- | --- | --- | --- |
| `budget` | number | `90` | Minimum Unlighthouse score, between 1 and 100. |
| `php-version` | string | `'8.4'` | PHP 8.4 or newer, compatible with the caller's lockfile. |
| `unlighthouse` | boolean | `true` | Run the production audit. `false` skips only the audit. |

The workflow installs PHP dependencies, runs `composer audit` and `vendor/bin/pint --test`, verifies Pest major version 5, builds frontend assets, and runs `vendor/bin/pest`. Node comes from the caller's `.nvmrc`, falling back to 24; pnpm uses the root `package.json` `packageManager` pin, falling back to major version 12 when no pnpm declaration exists. Sites SHOULD pin `packageManager` to `pnpm@<exact>`.

### Template integration contract

- Commit `composer.json` and `composer.lock` with Statamic 6, Pest 5, Pint, and the site's SEO addon. Dependencies must install without credentials. PHP 8.4 is the minimum, including for Pest 5.
- Commit `package.json`, `pnpm-lock.yaml`, and `.nvmrc` containing `24`. Provide a `pnpm build` script that builds Vite assets before Pest and HTTP requests render the pages.
- Make `APP_URL` control the site's URL. CI sets it to `http://127.0.0.1:8000`; do not hard-code a production or `.test` hostname in the fixture's site config. The cache warmer must request the local CI server.
- Use full-measure static caching with files under `public/static/`. CI clears the static cache and warms the Stache, starts the server, then runs `php please static:warm`. An empty HTML cache fails. Preview cache files must contain `noindex, nofollow` in the HTML head.
- Delete `public/robots.txt` so the kit's preview route can respond. In preview, `/robots.txt` must disallow all crawling. In production, the site's SEO addon owns robots behavior.
- Keep the **Pest sitemap smoke test** that requests every sitemap route and asserts HTTP 200. Statamic's warm command can exit **0 even when individual HTTP requests fail**. Its exit status and the nonempty-cache check do not prove that every route warmed successfully.
- Keep fixture content and tests independent of external services and supplied secrets. CI uses file cache/sessions, a synchronous queue, an in-memory SQLite connection, and log mail. A site needing database fixtures must arrange them in its test suite.

Both matrix jobs use `APP_ENV=testing`, `APP_DEBUG=false`, `CP_ENABLED=false`, `STATAMIC_PRO_ENABLED=false`, and `STATAMIC_STATIC_CACHING_STRATEGY=full`. Each job generates and masks an ephemeral `APP_KEY`. `SITE_ENV` is set by the matrix to `preview` or `production`; caller workflow-level environment variables are not an input to this reusable workflow. Tests can explicitly override config when exercising CP or Pro behavior.

The production audit runs `unlighthouse-ci@0.20.0` against the local site on port 8000. The server is stopped when the warm/audit step finishes, including on failure.

## Maintaining this repository

Third-party actions are pinned to full commit SHAs with version comments. Update the SHA and comment together after checking the upstream release.

The repository's `lint.yml` runs actionlint **1.7.12** on every push and pull request, and supports manual dispatch. It downloads the pinned Linux release and verifies its recorded SHA256. It lints all workflows, including itself, and runs the embedded Astro checker fixture tests with Node 24 and Python 3. For a local check with the same actionlint release installed:

```sh
actionlint .github/workflows/*.yml
```

This checks workflow structure, expressions, and embedded shell where ShellCheck is available. It does not execute the reusable workflows. Both consumer templates must run the candidate workflow revision before a release; see [RELEASING.md](RELEASING.md).

### Workers redirects

With astro-kit 0.2.0, every environment, including mirrors, must emit
`dist/_redirects` when `redirects.csv` exists (even when empty).
CI structurally compares expanded CSV sources and statuses, rejects extra or
duplicate rules, and enforces 2,000 static rules, 100 dynamic rules, and 1,000
characters per line. It rejects `public/_redirects`, HTML at redirect sources
(including wildcard sources), and meta refreshes pointing at redirect targets.
An exact 301 from a slashless source to precisely source + `/` may coexist
with its built `dist/<path>/index.html`. Both CSV and emitted rule must describe
that mapping: no subpath matching, query, fragment, or external destination
(apex/www aliases count as same-site). Only that directory index is exempt;
other HTML files, wildcard shadows, reverse-slash rules, and other statuses
retain shadow protection. Meta-refresh and exact self-redirect checks remain.

Local exact destinations must resolve to a file, directory index, or flat HTML page.
Local emitted `:splat` targets require a directory prefix containing at least one
file (including nested files), without requiring an index. The same check applies
to CSV targets only when subpath matching and path-suffix preservation are TRUE
and the source ends in / (so no exact rule is emitted). Missing or empty prefixes
fail. Sources without a trailing slash still require their additional exact target
to exist; subpath rules without suffix preservation also retain exact checks.

Run the embedded Astro checker fixture tests with Node 24 available:
`python3 -m unittest discover -s tests -v`.
This is a structural check, not a second implementation of the kit's mapper.
See RELEASING.md for release validation.
