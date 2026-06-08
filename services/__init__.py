import os

import yaml

from .base import BaseService, SERVICE_REGISTRY

# Import service modules to trigger @register decorators.
# Add one line here when creating a new service file.
from . import github_pr_approve  # noqa: F401


def load_services(config_path: str | None = None) -> list[BaseService]:
    if config_path is None:
        config_path = os.path.join(os.path.dirname(__file__), "..", "config.yaml")

    with open(os.path.abspath(config_path)) as f:
        config = yaml.safe_load(f)

    services = []
    for key, svc_config in config.get("services", {}).items():
        if not svc_config.get("enabled", False):
            continue
        cls = SERVICE_REGISTRY.get(key)
        if cls is None:
            print(f"[WARN] Unknown service {key!r} in config.yaml — skipping")
            continue
        services.append(cls(svc_config))
        print(f"[INIT] Loaded service: {key}")
    return services


def get_poll_interval(config_path: str | None = None) -> int:
    if config_path is None:
        config_path = os.path.join(os.path.dirname(__file__), "..", "config.yaml")

    with open(os.path.abspath(config_path)) as f:
        config = yaml.safe_load(f)

    return config.get("poll_interval_seconds", 2)
