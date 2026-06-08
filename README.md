# Notification Listener

Monitors macOS notification banners (via Accessibility API) and routes them to configurable services.

## Requirements

- macOS
- Python 3.10+
- `pyyaml` — `pip install pyyaml`
- `gh` CLI (for GitHub PR approval) — [cli.github.com](https://cli.github.com)
- Terminal app granted **Accessibility** permission:
  `System Settings → Privacy & Security → Accessibility → enable your terminal`

## Project Structure

```
notification-listener/
├── config.yaml                  # enable/configure services
├── main.py                      # entry point — main loop
├── listener.py                  # reads macOS notification banners
└── services/
    ├── __init__.py              # BaseService, registry, load_services()
    └── github_pr_approve.py     # GITHUB_PR_APPROVE service
```

## Running

```bash
python main.py
```

## Configuration

All features are controlled via `config.yaml`:

```yaml
services:

  GITHUB_PR_APPROVE:
    enabled: true
    allowed_senders:
      - "Abdul Jailani"
    allowed_repos:
      - "website"
```

| Field             | Description                                              |
|-------------------|----------------------------------------------------------|
| `enabled`         | Set to `false` to disable a service without removing it  |
| `allowed_senders` | Only these Slack senders can trigger the action          |
| `allowed_repos`   | Only PRs from these GitHub repos will be approved        |

## Adding a New Service

1. Create `services/your_service.py`:

```python
class YourService:
    name = "YOUR_SERVICE_NAME"

    def __init__(self, config: dict):
        # read whatever you need from config
        pass

    def handle(self, sender: str, message: str) -> bool:
        # return True if this service handled the notification
        ...
```

2. Register it in `services/__init__.py`:

```python
from .your_service import YourService

SERVICE_REGISTRY = {
    ...,
    YourService.name: YourService,
}
```

3. Add its block to `config.yaml`:

```yaml
services:
  YOUR_SERVICE_NAME:
    enabled: true
    # your config fields here
```

## How It Works

1. Every 2 seconds, an AppleScript reads all visible notification banners via the macOS Accessibility API.
2. Banners matching `"New message from <name>"` are parsed into `(sender, body)`.
3. Each enabled service receives `(sender, body)` and decides whether to act.

### GITHUB_PR_APPROVE

When a Slack message body is a bare GitHub PR URL, the sender is in `allowed_senders`, and the repo is in `allowed_repos`, it runs:

```bash
gh pr review <url> --approve
```
