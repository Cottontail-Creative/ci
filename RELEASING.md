# Releasing Cottontail CI

Releases use exact immutable tags. Never create or move a floating `v0` tag. Publish a release only after the checks below pass.

## Choose a version

Use strict semantic versioning. Any change requiring a consuming site to change its code or workflow is a major version, even before 1.0. Additive, compatible inputs or features are minor releases; compatible fixes are patches. 1.0.0 marks the post-pilot stable contract; site changes require a major release.

## Validate the candidate

1. Work inside the `ci` repository. Confirm a clean tree with `git status`, fetch the remote, and fast-forward `main` with `git pull --ff-only origin main`. Confirm `origin` uses `aidanweltner:Cottontail-Creative/ci.git`.
2. Before the session's first `gh` command, run `gh auth status` and confirm `aidanweltner` is active. If not, Aidan must run `gh auth switch -u aidanweltner` before continuing.
3. Review changes against the public inputs and template contract in the README. Check every third-party action still uses a full SHA with a matching version comment. Run `actionlint .github/workflows/*.yml` using version **1.7.12** and confirm the pushed candidate's `Lint workflows` run is green.
4. In each consumer template (`astro-template` and `statamic-template`), temporarily point the matching reusable workflow call at the candidate's **full commit SHA**. Run the template CI as the templates configure it, with Lighthouse off. Both preview and production jobs must pass. Check the actual logs for sitemap/robots checks, Pest and warmed-cache checks. Lighthouse runs by hand per the workspace’s `docs/testing.md`, not in CI.
5. After publishing and upgrading, verify a private consuming site repository (e.g. a Cottontail site) runs the tagged workflow green, and record its repository and run URL in the release report.
6. Record consumer repository links, run URLs, and the tested SHA in the workspace release report. Do not tag with failed or pending pre-tag template checks; complete the private site check after publishing. Local fixture checks and actionlint alone are insufficient.

## Publish the release

1. Move the `Unreleased` changes to a version heading with the release date, leave an empty `Unreleased` section for future work, and update the README's exact `uses:` examples to the chosen tag. For the first release, remove the wording that the tag and consumer validation are pending.
2. Commit and push the release documentation to `main`. Wait for self-lint to pass. Re-run both consumer templates against this final commit SHA so the tagged commit itself has green evidence.
3. Confirm that the intended tag does not already exist locally or remotely. Replace X.Y.Z with the chosen version:

   ```sh
   git tag --list vX.Y.Z
   git ls-remote --tags origin refs/tags/vX.Y.Z
   ```

   Both should return no tag. If either returns a tag, stop and inspect it; never replace or force-push it.

4. From the verified commit on `main`, create and push an annotated tag:

   ```sh
   git tag -a vX.Y.Z -m 'Release vX.Y.Z'
   git push origin refs/tags/vX.Y.Z
   ```

5. Change the two template calls from the temporary SHA to `@vX.Y.Z`, commit those changes in their own repositories, and verify both run green against the tag. For later releases, use that release's exact tag throughout these steps. Existing sites receive Renovate updates; do not manually update every site.
6. Update the workspace release report with the tag and final consumer run URLs. If a released workflow is faulty, publish a new version after repeating validation. Never move an existing tag.

The build orchestrator owns commits, pushes, and initial tagging during the starter-kit build; workers hand off validated slices. These instructions also let Aidan cut later releases directly.
