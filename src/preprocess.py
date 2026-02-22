import re

def normalize(text: str) -> str:
    """
    Basic text normalization:
    - lowercase
    - remove punctuation/symbols (keep letters/numbers/spaces)
    - collapse multiple spaces
    """
    text = text.lower().strip()
    text = re.sub(r"[^a-z0-9\s]", " ", text)
    text = re.sub(r"\s+", " ", text).strip()
    return text

def token_set(text: str) -> set[str]:
    """
    Returns unique tokens for simple keyword overlap scoring.
    """
    return set(normalize(text).split())