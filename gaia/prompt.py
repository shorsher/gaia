from __future__ import annotations

from gaia.models import IssueContext


def build_prompt(ctx: IssueContext) -> str:
    labels = ", ".join(ctx.labels) if ctx.labels else "(none)"
    return f"""\
You are resolving a GitHub issue for the repository **{ctx.repo_full_name}**.

## Issue #{ctx.issue_number}: {ctx.issue_title}

{ctx.issue_body}

**Labels:** {labels}
**URL:** {ctx.issue_url}

## Instructions

1. Explore the codebase to understand the project structure and relevant code.
2. Implement a fix or feature that addresses the issue above.
3. Add or update tests where appropriate.
4. Do NOT commit or push — the automation that invoked you handles git operations.
5. If the issue is unresolvable (ambiguous, out of scope, or requires information you
   don't have), create a file called `GAIA_NOTES.md` in the repo root explaining why
   and what additional information is needed.

Focus on writing clean, minimal changes that directly address the issue.
"""
