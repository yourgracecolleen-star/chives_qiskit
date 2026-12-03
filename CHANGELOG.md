# Changelog & Architect Attribution

## Attribution
- **Architect:** Project Architect (update with legal/display name)
- **Compensation & Upgrade Terms:** Tracked per release milestone below.

## [1.3.0] - Cloud Run WIF Deployment & Visual ADK Editor UI
- Added `.github/workflows/deploy-cloud-run.yml` using Workload Identity Federation (`google-github-actions/auth@v2`) and Vertex AI backend env vars.
- Added `editor_ui/index.html` visual ADK pipeline editor with node graph, schema validation, Python/YAML sync, and `adk api_server` live test panel.

## [1.2.0] - Docker & CI/CD Release Pipeline
- Added `.github/workflows/docker-publish.yml` for `ghcr.io` publishing on `release` pushes.
- Added non-root `Dockerfile` serving `research_pipeline` via `adk api_server`.

## [1.1.0] - Live Google Search Upgrade
- Replaced `custom_search` stub with ADK's built-in `google_search` tool.

## [1.0.0] - Initial Scaffold
- Scaffolded `research_pipeline` using `SequentialAgent`.
