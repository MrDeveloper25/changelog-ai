"""Send a changelog notification to Slack."""
 
from __future__ import annotations
 
import logging
import os
from typing import Optional
 
import requests
 
logger = logging.getLogger(__name__)
 
 
class SlackPublisher:
    """Post a release notification to a Slack channel via webhook."""
 
    def __init__(
        self,
        webhook_url: Optional[str] = None,
        channel: str = "#releases",
    ) -> None:
        self.webhook_url = webhook_url or os.environ.get("SLACK_WEBHOOK_URL", "")
        self.channel = channel
 
        if not self.webhook_url:
            raise ValueError(
                "Slack webhook URL not found. Set SLACK_WEBHOOK_URL environment variable."
            )
 
    def publish(
        self,
        version: str,
        summary: str,
        release_url: Optional[str] = None,
    ) -> None:
        """Post a release notification."""
        text = f"🚀 *{version}* has been released!\n{summary}"
        if release_url:
            text += f"\n<{release_url}|View full release notes>"
 
        payload: dict = {"text": text}
        if self.channel:
            payload["channel"] = self.channel
 
        response = requests.post(self.webhook_url, json=payload, timeout=15)
        response.raise_for_status()
        logger.info("Slack notification sent to %s", self.channel)