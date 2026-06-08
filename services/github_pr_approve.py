import re
import subprocess

from .base import BaseService, register


@register
class GithubPRApproveService(BaseService):
    name = "GITHUB_PR_APPROVE"

    def __init__(self, config: dict):
        self.allowed_senders = config.get("allowed_senders", [])
        repos = config.get("allowed_repos", [])
        repo_pattern = "|".join(re.escape(r) for r in repos) if repos else "[^/]+"
        self.pattern = re.compile(
            rf"^https://github\.com/[^/]+/({repo_pattern})/pull/\d+$"
        )

    def handle(self, sender: str, message: str) -> bool:
        stripped = message.strip()
        if not self.pattern.match(stripped):
            return False
        if sender not in self.allowed_senders:
            print(f"[{self.name}] Skipping — sender {sender!r} not in allowed list")
            return False
        print(f"[{self.name}] {sender!r} sent PR: {stripped} — approving...")
        result = subprocess.run(
            ["gh", "pr", "review", stripped, "--approve"],
            capture_output=True, text=True,
        )
        if result.returncode == 0:
            print(f"[{self.name}] Approved: {stripped}")
        else:
            print(f"[{self.name}] Failed — {result.stderr.strip()}")
        return True
