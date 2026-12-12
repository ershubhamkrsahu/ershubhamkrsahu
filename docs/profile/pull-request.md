# Complete the engineering profile and automate public activity visualizations

The profile now presents Shubham Kumar Sahu's verified identity, four illustrated repositories and a coherent engineering activity dashboard. It preserves the personal introduction, animated headers, achievements and original Skyline Hop implementation while keeping the game out of the profile README.

- Four original light/dark project cards, connected domain diagram and categorized Skill Icons.
- Repository-hosted real-data Pac-Man, snake, 3D calendar, Summary Cards, activity/streak, language and public engagement SVGs.
- Daily/manual generation with independent jobs, a single publisher, complete-pair validation and last-known-good preservation. Metrics is configured for public habits charts and requires `METRICS_TOKEN`.
- SHA-pinned actions, limited job permissions, controlled dependency updates, scoped public queries and no credentials in assets or URLs.

Validation: nine unit tests pass; 48 SVGs validate and rasterize; YAML/job structure, shell syntax, Python/JavaScript syntax and diff checks pass. Existing desktop/mobile previews and revised SVG previews are under `docs/profile/previews`.

**Pre-merge blockers at preparation time:** remote fetch/default-branch checks, actionlint, current vulnerability audit, pinned-reference verification, fresh Chromium previews and protected URL checks could not finish because of execution/network restrictions. Update this section with actual results before merging. No Actions run or production-rendering success is claimed. Metrics secret existence is unknown; no Metrics asset exists yet.

See `docs/profile/deployment.md` for exact restrictions, `verification.md` for evidence, and `automation.md` for operation and credential setup.
