# changelog-ai

**Generate human-readable CHANGELOGs from git commits using AI.**

[![PyPI version](https://img.shields.io/pypi/v/changelog-ai)](https://pypi.org/project/changelog-ai/)
[![Python 3.9+](https://img.shields.io/badge/python-3.9%2B-blue)](https://www.python.org/downloads/)
[![License: MIT](https://img.shields.io/badge/license-MIT-green)](LICENSE)
[![CI](https://github.com/your-org/changelog-ai/actions/workflows/ci.yml/badge.svg)](https://github.com/your-org/changelog-ai/actions)

---

```bash
pip install changelog-ai
export ANTHROPIC_API_KEY="sk-ant-..."
changelog-ai run
```

Turns this:

```
feat(auth): implement OAuth2 login flow
fix(api): handle null pointer in user endpoint
chore(deps): bump lodash from 4.17.20 to 4.17.21
feat!: remove deprecated v1 endpoints
perf(db): batch insert with COPY instead of INSERT
```

Into this:

```markdown
## [v1.3.0] — 2024-06-01

> This release introduces breaking changes and major new features.

### 💥 Breaking Changes

_The legacy v1 API has been fully removed. Migrate to v2 before upgrading._

- (`abc1234`) **api:** Removed all deprecated v1 endpoints — update your clients to v2

### ✨ New Features

_OAuth2 login is now supported, enabling social sign-in via GitHub, Google, and more._

- (`def5678`) **auth:** Added OAuth2 login flow with support for GitHub and Google providers

### ⚡ Performance Improvements

_Database write throughput improved significantly for bulk operations._

- (`ghi9012`) **db:** Switched bulk inserts from INSERT to PostgreSQL COPY — 8× faster
```

---

## Features

- **Conventional Commits** — parses `feat:`, `fix:`, `breaking:` and more; infers types for non-conventional repos
- **Smart filtering** — impact-scores every commit; skips dep bumps, merge commits, and WIP entries automatically
- **AI summaries** — groups related commits and generates concise, user-facing prose (not just reformatted commit messages)
- **Multiple LLM backends** — Anthropic Claude, OpenAI GPT-4, Azure OpenAI, or local Ollama models
- **Multiple output formats** — Markdown (Keep a Changelog spec), JSON, HTML
- **GitHub Action** — drop-in workflow triggers on every release tag; creates GitHub Releases automatically
- **Caching** — skips unchanged commits on re-runs

---

## Installation

```bash
pip install changelog-ai
```

Requires Python 3.9+. LLM provider packages install automatically as needed.

---

## Quick Start

```bash
# 1. Initialize config
changelog-ai init

# 2. Preview without writing
changelog-ai preview

# 3. Generate and write CHANGELOG.md
changelog-ai run

# 4. Target a specific version range
changelog-ai run --version v1.3.0 --since v1.2.0
```

---

## Configuration

Run `changelog-ai init` to generate `changelog.config.toml`, or copy the example:

```toml
[llm]
provider = "anthropic"          # anthropic | openai | azure | ollama
model    = "claude-haiku-4-5"   # fast and cheap; use claude-opus-4-6 for higher quality

[grouper]
min_score     = 0.2             # filter out noise
skip_patterns = ["^chore\\(deps\\):"]

[publishers.file]
enabled = true
path    = "CHANGELOG.md"
mode    = "prepend"             # prepend | overwrite | append

[publishers.github]
enabled = false                 # set true + GITHUB_TOKEN to auto-create GitHub Releases
```

[Full configuration reference →](docs/configuration.md)

---

## GitHub Action

Add this to your repo at `.github/workflows/release.yml`:

```yaml
name: Generate Changelog
on:
  push:
    tags: ["v*.*.*"]
permissions:
  contents: write
jobs:
  changelog:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
        with: { fetch-depth: 0 }
      - uses: actions/setup-python@v5
        with: { python-version: "3.11" }
      - run: pip install changelog-ai
      - name: Generate changelog
        env:
          ANTHROPIC_API_KEY: ${{ secrets.ANTHROPIC_API_KEY }}
          GITHUB_TOKEN: ${{ secrets.GITHUB_TOKEN }}
          GITHUB_REPOSITORY: ${{ github.repository }}
        run: changelog-ai run --version ${{ github.ref_name }}
```

Push a tag → AI changelog → GitHub Release. Done.

[Full Action setup guide →](docs/github-action.md)

---

## LLM Providers

| Provider | Env var | Notes |
|----------|---------|-------|
| Anthropic Claude | `ANTHROPIC_API_KEY` | Default. Fast + affordable with Haiku |
| OpenAI | `OPENAI_API_KEY` | GPT-4o recommended |
| Azure OpenAI | `OPENAI_API_KEY` + `AZURE_OPENAI_ENDPOINT` | Enterprise deployments |
| Ollama | — | Fully local, no API key needed |

```bash
# Use a local Llama 3 model (no API key required)
ollama pull llama3
changelog-ai run  # with provider = "ollama" in config
```

---

## CLI Reference

```
changelog-ai run      [--version] [--since] [--format] [--dry-run]
changelog-ai preview  [--since]
changelog-ai init     [--force]
changelog-ai info
```

---

## Contributing

```bash
git clone https://github.com/your-org/changelog-ai
cd changelog-ai
pip install -e ".[dev]"
pytest
```

PRs welcome. Please run `ruff check` before submitting.

---

## License

MIT © changelog-ai contributors
