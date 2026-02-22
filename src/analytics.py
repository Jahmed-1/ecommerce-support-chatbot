from pathlib import Path
import pandas as pd

LOG_PATH = Path(__file__).resolve().parent.parent / "chat_log.csv"


def load_logs() -> pd.DataFrame:
    if not LOG_PATH.exists():
        return pd.DataFrame(columns=["timestamp", "session_id", "role", "text", "intent", "confidence"])
    df = pd.read_csv(LOG_PATH)
    return df


def intent_summary(df: pd.DataFrame) -> pd.DataFrame:
    """
    Summarize assistant turns by intent:
    count, avg confidence
    """
    if df.empty:
        return pd.DataFrame(columns=["intent", "count", "avg_confidence"])

    bot = df[df["role"] == "assistant"].copy()
    if bot.empty:
        return pd.DataFrame(columns=["intent", "count", "avg_confidence"])

    bot["confidence"] = pd.to_numeric(bot["confidence"], errors="coerce").fillna(0.0)

    summary = (
        bot.groupby("intent", as_index=False)
        .agg(count=("intent", "size"), avg_confidence=("confidence", "mean"))
        .sort_values("count", ascending=False)
        .reset_index(drop=True)
    )
    return summary


def fallback_rate(df: pd.DataFrame) -> float:
    if df.empty:
        return 0.0
    bot = df[df["role"] == "assistant"]
    if bot.empty:
        return 0.0
    total = len(bot)
    fallbacks = (bot["intent"] == "fallback").sum()
    return fallbacks / total if total else 0.0