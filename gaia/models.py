from __future__ import annotations

from dataclasses import dataclass, field


@dataclass(frozen=True)
class IssueContext:
    repo_full_name: str
    repo_clone_url: str
    issue_number: int
    issue_title: str
    issue_body: str
    issue_url: str
    labels: list[str] = field(default_factory=list)
