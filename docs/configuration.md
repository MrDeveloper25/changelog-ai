Configuration Reference
All configuration lives in changelog.config.toml at your repo root.
Run changelog-ai init to generate it interactively.

[changelog]
KeyTypeDefaultDescriptionoutputstring"CHANGELOG.md"Output file pathformatstring"markdown"markdown | json | htmlrepo_urlstringauto-detectedGitHub/GitLab base URL for commit linkssincestring—Default start point (tag, SHA, or ISO date)

[llm]
KeyTypeDefaultDescriptionproviderstring"anthropic"anthropic | openai | azure | ollamamodelstring"claude-haiku-4-5"Model name (provider-specific)api_keystring—Prefer env vars: ANTHROPIC_API_KEY, OPENAI_API_KEYtemperaturefloat0.30.0 (factual) → 1.0 (creative)max_tokensint2048Max response tokens per LLM callcachebooltrueCache responses to avoid re-processingcache_dirstring".changelog-ai-cache"Cache directory
Recommended models
ProviderRecommendedNotesAnthropicclaude-haiku-4-5Fast, cheap, great for changelogsOpenAIgpt-4oHigh quality outputOllamallama3Offline, no API key required

[grouper]
KeyTypeDefaultDescriptionmin_scorefloat0.2Minimum impact score (0–1) to includeskip_patternslistsee defaultsRegex patterns for commits to always skipmerge_relatedbooltrueGroup related commits together
Default skip patterns
tomlskip_patterns = [
  "^chore\\(deps\\):",
  "^chore\\(release\\):",
  "^Merge (pull request|branch)",
  "^\\[skip changelog\\]",
  "^wip:",
]
Add your own to exclude release-bot commits, dependency bumps, etc.

[formatter]
KeyTypeDefaultDescriptionshow_shabooltrueShow commit SHA in each entrysha_lengthint7Number of SHA characters to displayshow_authorsboolfalseShow author name per commituse_emojibooltrueEmoji in section headers (✨ 🐛 💥 etc.)date_formatstring"%Y-%m-%d"Date format for version headers

[publishers.file]
KeyTypeDefaultDescriptionenabledbooltrueWrite to a filepathstring"CHANGELOG.md"Output pathmodestring"prepend"prepend | overwrite | append
[publishers.github]
KeyTypeDefaultDescriptionenabledboolfalseCreate a GitHub ReleasedraftboolfalseCreate as draftprereleaseboolfalseMark as pre-release
Requires GITHUB_TOKEN and GITHUB_REPOSITORY environment variables.
[publishers.slack]
KeyTypeDefaultDescriptionenabledboolfalseSend Slack notificationchannelstring"#releases"Target channel
Requires SLACK_WEBHOOK_URL environment variable.