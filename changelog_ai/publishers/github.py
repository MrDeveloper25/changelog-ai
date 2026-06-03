"""Publish changelog as a GitHub Release."""
 
from __future__ import annotations
 
import logging
import os
from typing import Optional
 
import requests
 
logger = logging.getLogger(__name__)
 
 
class GitHubPublisher:
    """Create a GitHub Release with the changelog as release notes."""
 
    API_BASE = "https://api.github.com"
 
    def __init__(
        self,
        repo: str,  # "owner/repo"
        token: Optional[str] = None,
        draft: bool = False,
        prerelease: bool = False,
    ) -> None:
        self.repo = repo
        self.token = token or os.environ.get("GITHUB_TOKEN", "")
        self.draft = draft
        self.prerelease = prerelease
 
        if not self.token:
            raise ValueError(
                "GitHub token not found. Set GITHUB_TOKEN environment variable."
            )
 
    def publish(self, tag_name: str, body: str, name: Optional[str] = None) -> str:
        """Create a release and return the HTML URL."""
        url = f"{self.API_BASE}/repos/{self.repo}/releases"
        payload = {
            "tag_name": tag_name,
            "name": name or tag_name,
            "body": body,
            "draft": self.draft,
            "prerelease": self.prerelease,
        }
        headers = {
            "Authorization": f"Bearer {self.token}",
            "Accept": "application/vnd.github+json",
            "X-GitHub-Api-Version": "2022-11-28",
        }
 
        response = requests.post(url, json=payload, headers=headers, timeout=30)
        response.raise_for_status()
        data = response.json()
        html_url = data["html_url"]
        logger.info("GitHub Release created: %s", html_url)
        return html_url