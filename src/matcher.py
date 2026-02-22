import re
from typing import Any, Dict, List, Tuple, Optional
from preprocess import token_set


def extract_entities(user_text: str, intent: Dict[str, Any]) -> Dict[str, List[str]]:
    """
    Extract entities defined by intent["regex"].
    Example: order_id, email
    Returns dict like: {"order_id": ["ORD12345"], "email": ["a@b.com"]}
    """
    results: Dict[str, List[str]] = {}
    regex_block = intent.get("regex", {})

    for entity_name, patterns in regex_block.items():
        found: List[str] = []
        for pat in patterns:
            matches = re.findall(pat, user_text, flags=re.IGNORECASE)
            for m in matches:
                found.append(m if isinstance(m, str) else "".join(m))
        if found:
            results[entity_name] = found

    return results


def jaccard_score(user_tokens: set[str], pattern: str) -> float:
    """
    Similarity between user tokens and a pattern phrase.
    Jaccard = |intersection| / |union|
    """
    p_tokens = token_set(pattern)
    if not p_tokens:
        return 0.0
    inter = len(user_tokens & p_tokens)
    union = len(user_tokens | p_tokens)
    return inter / union if union else 0.0


def match_intent(
    user_text: str,
    intents: List[Dict[str, Any]],
    threshold: float = 0.18
) -> Tuple[Optional[Dict[str, Any]], float, Dict[str, List[str]], bool]:
    """
    Returns:
      (best_intent_or_none, confidence_score, extracted_entities, needs_clarification)

    needs_clarification=True when:
      - intent matched but required entities are missing
    """
    # 1) Regex-first: if an intent can directly extract required entities, it's strong signal.
    for intent in sorted(intents, key=lambda x: x.get("priority", 0), reverse=True):
        entities = extract_entities(user_text, intent)
        required = intent.get("required_entities", [])
        if required and all(r in entities for r in required):
            return intent, 1.0, entities, False

    # 2) Keyword scoring for intent selection
    u_tokens = token_set(user_text)
    best_intent = None
    best_score = 0.0

    for intent in intents:
        patterns = intent.get("patterns", [])
        score = max((jaccard_score(u_tokens, p) for p in patterns), default=0.0)

        # tie-break by priority
        if score > best_score or (
            score == best_score and best_intent is not None and intent.get("priority", 0) > best_intent.get("priority", 0)
        ):
            best_intent = intent
            best_score = score

    if best_intent is None or best_score < threshold:
        return None, 0.0, {}, False

    # 3) Extract entities for the chosen intent
    entities = extract_entities(user_text, best_intent)

    # 4) Clarification if required entities are missing
    required = best_intent.get("required_entities", [])
    if required and not all(r in entities for r in required):
        return best_intent, best_score, entities, True

    return best_intent, best_score, entities, False