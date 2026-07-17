"""
wiki.gg MediaWiki API client for the Palworld KB.

Handles fetching page content, parsing metadata, and saving raw snapshots.
"""

from __future__ import annotations

import hashlib
import json
import os
import time
from datetime import datetime, timezone
from typing import Any

import requests


WIKI_GG_API = "https://palworld.wiki.gg/api.php"
DEFAULT_USER_AGENT = "palworld-kb/0.1.0 (research; internal)"
DEFAULT_DELAY_SECONDS = 1.0


class WikiGGClient:
    def __init__(
        self,
        api_url: str = WIKI_GG_API,
        user_agent: str = DEFAULT_USER_AGENT,
        delay_seconds: float = DEFAULT_DELAY_SECONDS,
    ):
        self.api_url = api_url
        self.session = requests.Session()
        self.session.headers.update({"User-Agent": user_agent})
        self.delay_seconds = delay_seconds

    def fetch_page(self, page_title: str) -> dict[str, Any]:
        params = {
            "action": "parse",
            "page": page_title,
            "format": "json",
            "prop": "text|categories|links|templates|images|sections|externallinks|revid|displaytitle",
            "maxlag": 5,
        }
        time.sleep(self.delay_seconds)
        resp = self.session.get(self.api_url, params=params, timeout=30)
        resp.raise_for_status()
        data = resp.json()
        if "error" in data:
            raise ValueError(f"API error for '{page_title}': {data['error']}")
        return data

    def fetch_page_by_id(self, page_id: int) -> dict[str, Any]:
        params = {
            "action": "parse",
            "pageid": page_id,
            "format": "json",
            "prop": "text|categories|templates|sections|revid|displaytitle",
            "maxlag": 5,
        }
        time.sleep(self.delay_seconds)
        resp = self.session.get(self.api_url, params=params, timeout=30)
        resp.raise_for_status()
        data = resp.json()
        if "error" in data:
            raise ValueError(f"API error for page ID {page_id}: {data['error']}")
        return data

    def extract_metadata(self, api_response: dict[str, Any], page_title: str) -> dict[str, Any]:
        parse_data = api_response.get("parse", {})
        now_utc = datetime.now(timezone.utc).isoformat().replace("+00:00", "Z")
        text_html = parse_data.get("text", {}).get("*", "")
        return {
            "page_title": parse_data.get("title", page_title),
            "page_id": parse_data.get("pageid", 0),
            "revision_id": parse_data.get("revid", 0),
            "url": f"https://palworld.wiki.gg/wiki/{page_title.replace(' ', '_')}",
            "retrieved_at": now_utc,
            "content_hash": hashlib.md5(text_html.encode("utf-8")).hexdigest(),
            "acquisition_method": "MediaWiki API",
            "api_url": str(self.session.get(self.api_url).url),
        }

    @staticmethod
    def save_raw_snapshot(
        output_dir: str,
        slug: str,
        api_response: dict[str, Any],
        metadata: dict[str, Any],
    ) -> dict[str, str]:
        page_dir = os.path.join(output_dir, slug)
        os.makedirs(page_dir, exist_ok=True)
        response_path = os.path.join(page_dir, "response.json")
        meta_path = os.path.join(page_dir, "metadata.yaml")

        with open(response_path, "w", encoding="utf-8") as f:
            json.dump(api_response, f, ensure_ascii=False, indent=2)
        import yaml
        with open(meta_path, "w", encoding="utf-8") as f:
            yaml.dump(metadata, f, default_flow_style=False, sort_keys=True)

        return {"response": response_path, "metadata": meta_path}
