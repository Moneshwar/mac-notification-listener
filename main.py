import time

from listener import get_notifications, parse_notification
from services import load_services, get_poll_interval


def main():
    print("[INIT] Starting notification listener...")
    services = load_services()
    poll_interval = get_poll_interval()
    if not services:
        print("[INIT] No services enabled. Check config.yaml.")
    print(f"[INIT] Polling every {poll_interval}s\n")

    seen: set[tuple[str, str]] = set()

    while True:
        for parts in get_notifications():
            parsed = parse_notification(parts)
            if not parsed:
                continue

            sender, body = parsed
            key = (sender, body)
            if key in seen:
                continue
            seen.add(key)
            if len(seen) > 200:
                seen.discard(next(iter(seen)))

            print(f"[NOTIFICATION] Sender: {sender!r} | Message: {body!r}")

            for service in services:
                service.handle(sender, body)

        time.sleep(poll_interval)


if __name__ == "__main__":
    main()
