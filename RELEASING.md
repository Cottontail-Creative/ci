# Releasing Cottontail CI

Releases use exact immutable tags. Never create or move a floating `v0` tag. The initial target is `v0.1.0`; do not publish it until the checks below pass.

## Choose a version

Use strict semantic versioning. Any change requiring a consuming site to change its code or workflow is a major version, even before 1.0. Additive, compatible inputs or features are minor releases; compatible fixes are patches. The initial kit build stays below 1.0; a breaking change waits for a separately approved major release instead of being hidden in a minor.

## Validate the candidate

1. Work inside the `ci` repository. Confirm a clean tree with `git status`, fetch the remote, and fast-forward `main` with `git pull --ff-only origin main`. Confirm `origin` uses `aidanweltner:Cottontail-Creative/ci.git`.
2. Before the session's first `gh` command, run `gh auth status` and confirm `aidanweltner` is active. If not, Aidan must run `gh auth switch -u aidanweltner` before continuing.
3. Review changes against the public inputs and template contract in the README. Check every third-party action still uses a full SHA with a matching version comment. Run `actionlint .github/workflows/*.yml` using version **1.7.12** and confirm the pushed candidate's `Lint workflows` run is green.
4. In each consumer template (`astro-template` and `statamic-template`), temporarily point the matching reusable workflow call at the candidate's **full commit SHA**. Run the complete CI with `unlighthouse: true` and budget 90. Both preview and production jobs must pass. Check the actual logs for sitemap/robots checks, Pest and warmed-cache checks, and the production audit; a skipped audit is not release validation.
5. Verify at least one private scratch consumer can call this public repository at that same SHA. It can be a private copy of either template. Keep its existing tests and audit enabled. Repository creation is separate from cleanup: Aidan handles any later deletion.
6. Record consumer repository links, run URLs, and the tested SHA in the workspace release report. Do not proceed with failed or pending consumer checks. Local fixture checks and actionlint alone are insufficient.

## Publish the release

1. Move the `Unreleased` changes to a version heading with the release date, leave an empty `Unreleased` section for future work, and update the README's exact `uses:` examples to the chosen tag. For the first release, remove the wording that the tag and consumer validation are pending.
2. Commit and push the release documentation to `main`. Wait for self-lint to pass. Re-run both consumer templates against this final commit SHA so the tagged commit itself has green evidence.
3. Confirm that the intended tag does not already exist locally or remotely. For the initial release:

   ```sh
   git tag --list v0.1.0
   git ls-remote --tags origin refs/tags/v0.1.0
   ```

   Both should return no tag. If either returns a tag, stop and inspect it; never replace or force-push it.

4. From the verified commit on `main`, create and push an annotated tag:

   ```sh
   git tag -a v0.1.0 -m 'Release v0.1.0'
   git push origin refs/tags/v0.1.0
   ```

5. Change the two template calls from the temporary SHA to `@v0.1.0`, commit those changes in their own repositories, and verify both run green against the tag. For later releases, use that release's exact tag throughout these steps. Existing sites receive Renovate updates; do not manually update every site.
6. Update the workspace release report with the tag and final consumer run URLs. If a released workflow is faulty, publish a new version after repeating validation. Never move an existing tag.

The build orchestrator owns commits, pushes, and initial tagging during the starter-kit build; workers hand off validated slices. These instructions also let Aidan cut later releases directly.
