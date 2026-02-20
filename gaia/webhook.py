from __future__ import annotations

import hashlib
import hmac
import json
import logging

from fastapi import APIRouter, Header, HTTPException, Request

from gaia.config import settings
from gaia.models import IssueContext

log = logging.getLogger(__name__)

router = APIRouter()


def verify_github_signature(raw_body: bytes, signature_header: str | None) -> None:
    if not settings.github_webhook_secret:
        return

    if not signature_header:
        raise HTTPException(status_code=403, detail="Missing signature header")

    if not signature_header.startswith("sha256="):
        raise HTTPException(status_code=403, detail="Invalid signature format")

    expected = hmac.new(
        settings.github_webhook_secret.encode(),
        raw_body,
        hashlib.sha256,
    ).hexdigest()

    received = signature_header.removeprefix("sha256=")

    if not hmac.compare_digest(expected, received):
        raise HTTPException(status_code=403, detail="Invalid signature")


@router.post("/webhook", status_code=202)
async def webhook(
    request: Request,
    x_github_event: str | None = Header(None),
    x_hub_signature_256: str | None = Header(None),
) -> dict[str, str]:
    raw_body = await request.body()
    verify_github_signature(raw_body, x_hub_signature_256)

    log.info("Received event=%s", x_github_event)
    if x_github_event != "issues":
        log.info("Ignored: event=%s", x_github_event)
        return {"status": "ignored", "reason": f"event={x_github_event}"}

    log.info("Raw body (first 500 chars): %s", raw_body[:500])
    payload = json.loads(raw_body)
    action = payload.get("action")

    if action != "labeled":
        log.info("Ignored: action=%s", action)
        return {"status": "ignored", "reason": f"action={action}"}

    label_name = payload.get("label", {}).get("name", "").lower()
    if label_name not in settings.trigger_label_list:
        log.info("Ignored: label=%s not in %s", label_name, settings.trigger_label_list)
        return {"status": "ignored", "reason": f"label={label_name} not in trigger list"}

    issue = payload["issue"]
    repo = payload["repository"]

    ctx = IssueContext(
        repo_full_name=repo["full_name"],
        repo_clone_url=repo["clone_url"],
        issue_number=issue["number"],
        issue_title=issue["title"],
        issue_body=issue.get("body") or "",
        issue_url=issue["html_url"],
        labels=[lbl["name"] for lbl in issue.get("labels", [])],
    )

    from gaia.worker import enqueue_issue_task

    await enqueue_issue_task(ctx)

    log.info("Enqueued task for %s#%d", ctx.repo_full_name, ctx.issue_number)
    return {"status": "accepted", "issue": f"{ctx.repo_full_name}#{ctx.issue_number}"}
