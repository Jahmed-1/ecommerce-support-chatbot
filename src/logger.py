import csv
from datetime import datetime
from pathlib import Path

LOG_PATH = Path(__file__).resolve().parent.parent / "chat_log.csv"


def log_turn(session_id: str, role: str, text: str, intent: str = "", confidence: float = 0.0):
    """
    Append one chat turn to chat_log.csv

    role: "user" or "assistant"
    intent/confidence are stored mainly for assistant turns
    """
    file_exists = LOG_PATH.exists()

    with open(LOG_PATH, "a", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        if not file_exists:
            w.writerow(["timestamp", "session_id", "role", "text", "intent", "confidence"])
        w.writerow([
            datetime.now().isoformat(timespec="seconds"),
            session_id,
            role,
            text,
            intent,
            f"{confidence:.3f}"
        ])