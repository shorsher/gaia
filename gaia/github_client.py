from __future__ import annotations

import logging

import httpx

log = logging.getLogger(__name__)

API_BASE = "https://api.github.com"


class GitHubClient:
    def __init__(self, token: str) -> None:
        self._client = httpx.AsyncClient(
            base_url=API_BASE,
            headers={
                "Authorization": f"Bearer {token}",
                "Accept": "application/vnd.github+json",
                "X-GitHub-Api-Version": "2022-11-28",
            },
            timeout=30.0,
        )

    async def post_comment(self, repo: str, issue_number: int, body: str) -> None:
        log.info("Posting comment on %s#%d", repo, issue_number)
        resp = await self._client.post(
            f"/repos/{repo}/issues/{issue_number}/comments",
            json={"body": body},
        )
        resp.raise_for_status()

    async def open_pull_request(
        self,
        repo: str,
        head: str,
        base: str,
        title: str,
        body: str,
    ) -> str:
        log.info("Opening PR on %s: %s -> %s", repo, head, base)
        resp = await self._client.post(
            f"/repos/{repo}/pulls",
            json={
                "title": title,
                "body": body,
                "head": head,
                "base": base,
            },
        )
        resp.raise_for_status()
        return resp.json()["html_url"]

    async def close(self) -> None:
        await self._client.aclose()
