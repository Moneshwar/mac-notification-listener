SERVICE_REGISTRY: dict[str, type] = {}


def register(cls):
    """Decorator — registers a service class into the global registry."""
    SERVICE_REGISTRY[cls.name] = cls
    return cls


class BaseService:
    name = ""

    def __init__(self, config: dict):
        pass

    def handle(self, sender: str, message: str) -> bool:
        """Return True if this service handled the notification."""
        raise NotImplementedError
