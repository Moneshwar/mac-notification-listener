import subprocess

APPLESCRIPT = """
tell application "System Events"
    set output to {}
    set procNames to {"NotificationCenter", "UserNotificationCenter"}
    repeat with procName in procNames
        if exists (processes where name is procName) then
            tell (first process where name is procName)
                repeat with w in every window
                    try
                        set allElems to entire contents of w
                        set textVals to {}
                        repeat with elem in allElems
                            try
                                if role of elem is "AXStaticText" then
                                    set v to value of elem as string
                                    if v is not "" then set end of textVals to v
                                end if
                            end try
                        end repeat
                        if (count of textVals) > 0 then
                            set AppleScript's text item delimiters to "|||"
                            set joined to textVals as string
                            set AppleScript's text item delimiters to ""
                            set end of output to joined
                        end if
                    end try
                end repeat
            end tell
        end if
    end repeat
    if (count of output) = 0 then return ""
    set AppleScript's text item delimiters to "^^^"
    set final to output as string
    set AppleScript's text item delimiters to ""
    return final
end tell
"""


def get_notifications() -> list[list[str]]:
    try:
        result = subprocess.run(
            ["osascript", "-e", APPLESCRIPT],
            capture_output=True, text=True, timeout=5,
        )
        output = result.stdout.strip()
        if not output:
            return []

        notifications = []
        for window_text in output.split("^^^"):
            parts = [p.strip() for p in window_text.split("|||") if p.strip()]
            if parts:
                notifications.append(parts)
        return notifications
    except subprocess.TimeoutExpired:
        print("[ERROR] osascript timed out.")
        return []
    except Exception as e:
        print(f"[ERROR] osascript failed: {e}")
        return []


def parse_notification(parts: list[str]) -> tuple[str, str] | None:
    """Returns (sender, body) or None if the format is unrecognised."""
    new_msg_part = next((p for p in parts if p.startswith("New message from ")), None)
    if not new_msg_part:
        return None
    sender = new_msg_part[len("New message from "):]
    body = " ".join(p for p in parts if p != new_msg_part)
    return sender, body
