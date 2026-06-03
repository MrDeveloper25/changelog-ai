GitHub Action Setup
changelog-ai ships with an official GitHub Action that runs automatically on every release tag.
Quick Setup
1. Add your API key as a repository secret:
Go to Settings → Secrets and variables → Actions, then add:

ANTHROPIC_API_KEY (or OPENAI_API_KEY if using OpenAI)

2. Copy the workflow file:
The file is already included at .github/workflows/release.yml when you install changelog-ai.
Alternatively, create it manually:
yamlname: Generate Changelog

on:
  push:
    tags:
      - "v*.*.*"

permissions:
  contents: write

jobs:
  changelog:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
        with:
          fetch-depth: 0

      - uses: actions/setup-python@v5
        with:
          python-version: "3.11"

      - run: pip install changelog-ai

      - name: Generate changelog
        env:
          ANTHROPIC_API_KEY: ${{ secrets.ANTHROPIC_API_KEY }}
          GITHUB_TOKEN: ${{ secrets.GITHUB_TOKEN }}
          GITHUB_REPOSITORY: ${{ github.repository }}
        run: changelog-ai run --version ${{ github.ref_name }}
3. Push a tag:
bashgit tag v1.2.0
git push origin v1.2.0
The Action will:

Read commits since the previous tag
Score and filter them
Generate AI summaries with Claude
Write CHANGELOG.md
Create a GitHub Release with the changelog as release notes
Commit the updated CHANGELOG.md back to main


Enabling GitHub Releases
In changelog.config.toml:
toml[publishers.github]
enabled = true
draft = false
The GITHUB_TOKEN is automatically available in Actions — no extra setup needed.
Skipping the Commit
If you don't want the Action to commit CHANGELOG.md back to your branch,
remove the "Commit updated CHANGELOG.md" step from the workflow.
Manual Trigger
The workflow also supports workflow_dispatch for manual runs:
bash# Via GitHub CLI
gh workflow run release.yml \
  --field version=v1.2.0 \
  --field since=v1.1.0 \
  --field dry_run=true