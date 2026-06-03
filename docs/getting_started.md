Getting Started
Installation
bashpip install changelog-ai
Or with optional providers:
bashpip install "changelog-ai[openai]"   # OpenAI
pip install "changelog-ai[all]"      # all providers
Quick Start
1. Initialize a config file:
bashchangelog-ai init
This creates changelog.config.toml in your project root.
2. Set your API key:
bashexport ANTHROPIC_API_KEY="sk-ant-..."
# or
export OPENAI_API_KEY="sk-..."
3. Preview the changelog:
bashchangelog-ai preview
This shows the output without writing any files — great for trying it out.
4. Generate and write:
bashchangelog-ai run
This writes CHANGELOG.md and (if configured) creates a GitHub Release.

Targeting a Version Range
bash# Since a specific tag
changelog-ai run --since v1.2.0

# For a specific version
changelog-ai run --version v1.3.0 --since v1.2.0

# Since a date
changelog-ai run --since 2024-01-01
Using a Local LLM (Ollama)
bashollama pull llama3
In changelog.config.toml:
toml[llm]
provider = "ollama"
model = "llama3"

[llm.ollama]
base_url = "http://localhost:11434"
No API key needed. Runs entirely offline.
Output Formats
FormatUse casemarkdownStandard CHANGELOG.md (default)jsonCI integrations, custom toolinghtmlWeb dashboards, email newsletters
bashchangelog-ai run --format html > releases/v1.3.0.html
Next Steps

Configuration Reference
GitHub Action Setup