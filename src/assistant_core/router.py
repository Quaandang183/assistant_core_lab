"""Rule-based intent routing."""

import unicodedata

from assistant_core.models import Intent

GREETINGS = frozenset({"hi", "hello", "hey", "xin chao"})
HELP_KEYWORDS = frozenset({"help", "support", "tro giup", "huong dan"})
EXAM_ABSENCE_KEYWORDS = ("exam absence", "missed exam", "final exam absence", "vang thi", "nghi thi")


def _normalize(text: str) -> str:
    """Lower-case, drop Vietnamese diacritics ('xin chào' -> 'xin chao'), trim, drop trailing ?!."""
    t = unicodedata.normalize("NFD", text.lower().replace("đ", "d"))
    t = "".join(ch for ch in t if not unicodedata.combining(ch))
    return t.strip().rstrip("?!.").strip()


def route(text: str, office_names: set[str]) -> Intent:
    if not isinstance(text, str):  # H1: a wrong type is a programming error, say so clearly
        raise TypeError("route() expects a string")
    t = _normalize(text)
    if t in GREETINGS:
        return Intent.GREETING
    if t in HELP_KEYWORDS or t == "what can you do":
        return Intent.HELP
    if any(kw in t for kw in EXAM_ABSENCE_KEYWORDS):
        return Intent.EXAM_ABSENCE
    if "fee" in t or "tuition" in t:
        return Intent.FEE
    if any(name in t for name in office_names):
        return Intent.OFFICE
    return Intent.RULE
