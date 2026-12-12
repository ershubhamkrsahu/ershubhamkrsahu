# Generation and maintenance

## Workflow architecture

`generate-visualizations.yml` runs at 03:23 UTC daily and supports manual dispatch. Jobs have read-only repository permissions; only the final publisher has `contents: write`. A workflow-wide concurrency group serializes runs. Independent snake, summary and Metrics jobs continue if analytics fails; Pac-Man and 3D depend on the verified public snapshot. Every job has a timeout. Uploads are short-lived artifacts, not a second deployment.

One publisher downloads successful artifacts, validates complete light/dark pairs, preserves old pairs when a generator fails, updates only marked README blocks, and commits only changed `generated/` files and README. It publishes only when the workflow runs from `main`. Git push is a normal fast-forward push; concurrent human edits cause a safe failure, never a force push. Rerun after such a failure. There is no generation-on-push trigger, so generated commits cannot recursively generate assets.

A separate generated branch was rejected: locally committed snapshots avoid first-run missing URLs, and one coordinated publisher avoids conflicts. Generated-only daily changes stay in the same repository; this is the deliberate history/readability trade-off. `public-data.json` is the initial reproducibility snapshot; the publisher updates SVGs, not that archived initial snapshot.

`validate-profile.yml` runs static identity, asset, safety and unit checks on PRs, relevant pushes and manual dispatch. Actions are pinned to full commit SHAs. Dependabot checks GitHub Actions and npm monthly. Source checkout SHAs in workflow inputs and `config/upstreams.json` need manual review together; Dependabot does not maintain those arbitrary refs.

## Integrations

| System | Implementation | Initial state |
| --- | --- | --- |
| Pac-Man | Pinned abozanona renderer, public snapshot adapter with all real network calls denied; upstream telemetry wrapper excluded | Light/dark SVGs generated locally |
| Snake | Pinned Platane/svg-only action with built-in token; initial output made with the same renderer and public snapshot | Light/dark SVGs generated locally |
| 3D | Pinned yoshi389111 calendar and palette source helpers; compiled locally with locked d3/jsdom/esbuild | Light/dark SVGs generated locally |
| Lowlighter Metrics | Pinned action; habits charts from 200 recent public events / 14 days; facts and base sections disabled | Configured; no generated asset until credential/run |
| Summary Cards | Official public API, four SVGs cached on schedule; primary-language repository counts and Asia/Kolkata commit-hour sample | Four real cards cached locally |
| Activity graph | Original 90-day SVG using actual public GitHub calendar | Light/dark SVGs generated locally |
| Statistics / streak | Original scoped aggregate charts, current and longest-in-window streak | Light/dark SVGs generated locally |
| Open-source engagement | Public GitHub search counts, including reviewed PRs and external authored PRs | Light/dark SVGs generated locally |

Summary Cards uses the public service because its action performs extra Git/deletion operations and requests broader data with a personal token. No credentials are sent to the service. Failures retain old assets. The service implementation cannot be SHA-pinned; cached output is validated before publication. Its source was inspected at the revision in `config/upstreams.json`.

The activity-graph project's official docs warn about public-service rate limits and retired hosts. The original chart avoids a per-view remote endpoint. `anuraghazra/github-readme-stats` now states it is unmaintained; the original scoped overview avoids another overlapping card. Streak Stats was reviewed, but its PHP/Composer runtime is unnecessary for the explicitly bounded calendar streak calculation implemented here. These are deliberate substitutions, not claims that the original services run in this repository.

The unmodified 3D action bundle was rejected after a dependency audit found four high-severity advisories in follow-redirects and ws. Only its rendering helpers are compiled here; axios/follow-redirects are excluded and ws is overridden to 8.23.0 in the locked build dependencies. The earlier implementation notes report zero findings after those changes. A fresh audit during final verification was blocked by DNS/network restrictions; this is not a current clean-audit claim. Re-audit before activation and on updates.

## Credentials

Most jobs use the built-in `GITHUB_TOKEN`; no custom secret is needed. Anonymous Summary Cards requests have no token. Public repository queries explicitly select `privacy: PUBLIC`; no private repository names are stored.

Optional **`METRICS_TOKEN`**: create a **classic PAT with no scopes**, expiry set, solely for public Metrics requests; save under repository Settings → Secrets and variables → Actions. Do not reuse a broad `repo` token. The inspected Metrics source explicitly rejects fine-grained PATs, so a fine-grained token is not recommended for this pinned version. Its habits plugin documents scopeless public access. The token does not publish; `output_action: none` leaves files for the separate publisher. No token is created or changed by this implementation. An absent token fails the Metrics job explicitly and preserves the README text fallback; independent generators and publication can still proceed.

Metrics builds from the pinned source (`use_prebuilt_image: false`) rather than pulling a mutable prebuilt tag. The first production run failed during Nokogiri installation because the upstream image omitted `xzcat`. The workflow now checks out the same pinned source, adds `xz-utils` to its Dockerfile with an assertion against upstream drift, and invokes that local action. The corrected Docker build still needs remote verification. Its Docker build has upstream dependencies; only a scopeless credential should be supplied. Generated SVGs must pass the same security gate before display.

## First run and publishing

The owner has authorized push and merge after checks. Nothing has been pushed because remote access is blocked; see [deployment checkpoint](deployment.md). No remote branch was created by this work. After the changes pass checks and reach `main`:

1. Allow GitHub Actions and repository content writes if organization policy requires it.
2. Optionally add the scopeless `METRICS_TOKEN` above.
3. Actions → Generate profile visualizations → Run workflow on `main`.
4. Inspect every generator, the publisher summary and the resulting README. Branch protection may require a bot exception or a manual PR for generated changes; no bypass is configured.
5. Verify the actual public profile in light/dark modes. Local previews and Markdown API output do not prove production image proxy behavior.

Initial real assets are committed, so publication does not depend on that first run. Only Metrics shows pending text. When both Metrics themes arrive, the publisher inserts them automatically. A failed generator never causes fabricated replacement data.

## Manual local commands

Run `python scripts/generate_analytics.py` with an existing authenticated `gh` session or `GH_TOKEN` (public-only credential preferred). It queries public repositories, anonymous calendar dates and public searches, retries API failures, and refuses work when the remaining GraphQL budget is low. It never prints credentials.

- Artwork: `python scripts/generate_design.py`.
- Analytics from the committed real snapshot: `python scripts/generate_analytics.py --snapshot generated/analytics/public-data.json`.
- Summary cache: `python scripts/cache_summary.py`.
- Pac-Man: check out the exact `pacman` revision from `config/upstreams.json`, then `node scripts/generate_pacman.mjs /path/to/checkout/dist/pacman-contribution-graph.min.js`.
- 3D: check out its pinned revision into ignored `upstream-3d/`; run `npm ci --ignore-scripts`, `npm run build:calendar`, then `node scripts/generate_calendar.mjs`.
- Dashboard: `python scripts/render_dashboard.py`.
- Checks: `python scripts/validate_profile.py`, `python -m unittest discover -s tests -v`, `actionlint .github/workflows/*.yml`, `npm audit`, `git diff --check`.

For local snake regeneration, run the pinned `svg-only/dist/index.js` with `node --import ./scripts/public_calendar.mjs`, `GITHUB_TOKEN=public-snapshot` (a noncredential adapter selector), `INPUT_GITHUB_USER_NAME=ershubhamkrsahu`, and newline-separated `INPUT_OUTPUTS` containing both generated snake paths. The adapter answers only the GitHub GraphQL URL from the real snapshot and rejects other network access.

## Troubleshooting

Rate limiting or calendar parser changes: retain the last assets, inspect the anonymous calendar markup/API response, and rerun later. Empty/incomplete source data must never be treated as zero activity. Missing Metrics credential: add only the scopeless token, then dispatch. Invalid SVG or incomplete theme pair: inspect the failed artifact; the old pair remains. Failed publisher push: fetch current main and rerun, never force push. No commit: normal when generated files match.

Review upstream code, action inputs, permissions, lockfile and licenses before changing refs. Run security validation and the dependency audit again; pinned wrappers can still download mutable transitive software unless explicitly disabled. Do not copy credentials into commands, README URLs or screenshots.

## Coverage and deliberate overlap reduction

Summary Cards contributes primary-language repository distribution and sampled commit productivity. Overall activity, repository-independent contribution totals, daily history, public PR/issue/review participation and streaks come from the adjacent custom GitHub-data charts. Extra Summary Cards statistics panels are intentionally omitted because they repeat those totals. No all-time longest streak is claimed: the displayed statistic is the longest within the fetched calendar year.

Metrics plugin review: base contribution/repository overview, languages, activity, habits and isocalendar overlap this dashboard. Only habits charts are enabled; facts and base sections are disabled. The dedicated 3D calendar handles isometric visualization. Custom public search totals handle PRs/issues/reviewed PRs without repository-name disclosure. The optional plugin remains configured, not operational.

Final verification limitations and upstream documentation links are recorded in [verification.md](verification.md).

Pac-Man SVG output has trailing spaces and tabs removed before upload so upstream formatting cannot block publication at `git diff --check`. Animation elements are retained.
