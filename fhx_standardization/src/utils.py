# utils.py

import re
from typing import List, Optional, Tuple, Union

from .constants import (
    COUNT_WORDS,
    IRREGULAR_PLURALS,
    LINEAGE_SIDE_WORDS,
    POSSIBLE_TOKENS,
    STATUS_KEYWORDS,
)


# ============================================================
# Compiled patterns (vocabularies live in constants.py)
# ============================================================

_STATUS_PATTERNS = [(re.compile(rx), status, flag) for rx, status, flag in STATUS_KEYWORDS]

_POSSIBLE_WORDS = "(?:" + "|".join(POSSIBLE_TOKENS) + ")"
_POSSIBLE_PREFIX = re.compile(rf"^{_POSSIBLE_WORDS}\s*", re.I)
_POSSIBLE_ONLY = re.compile(rf"^{_POSSIBLE_WORDS}$", re.I)

# "first cousin" -> "cousin"
_FIRST_PREFIX = re.compile(r"\b(?:first|1st)\s+(?=cousin)", re.I)

_SIDE_PATTERN = re.compile(
    r"(?:\b(?:on|for|from)\s+(?:the\s+)?(?:his\s+|her\s+)?)?"
    r"\b(" + "|".join(LINEAGE_SIDE_WORDS) + r")(?:'s|s)?\s+side\b",
    re.I,
)

_LINEAGE_PREFIX = re.compile(r"^(maternal|paternal)\s+", re.I)

# "2 cousins", "many uncles" -- longest count word first so it wins the alternation.
_COUNT_TOKENS = sorted(COUNT_WORDS, key=len, reverse=True)
_COUNT_RE = re.compile(
    r"^(?P<count>\d+|" + "|".join(map(re.escape, _COUNT_TOKENS)) + r")\b\s+", re.I)


# ============================================================
# Generic helpers
# ============================================================

def normalize_whitespace(text: str) -> str:
    return re.sub(r"\s+", " ", text or "").strip()


def join_notes(*notes: Optional[str]) -> Optional[str]:
    kept = [n for n in notes if n]
    return "; ".join(kept) if kept else None


# ============================================================
# Status
# ============================================================

def detect_status(text: str) -> Tuple[Optional[str], str, str, Optional[str]]:
    """Return (status, remainder, flag, note). status is None if no keyword leads the text."""
    lowered = text.lower()
    for pattern, status, flag in _STATUS_PATTERNS:
        m = pattern.match(lowered)
        if m:
            note = None
            if flag != "clean":
                note = f'status "{text[: m.end()]}" read as "{status}"'
            remainder = text[m.end():].lstrip(" :;,-")
            return status, remainder, flag, note
    return None, text, "clean", None


# ============================================================
# Splitting a relatives list
# ============================================================

def split_relative_chunks(text: str) -> List[str]:
    """
    Split a relatives list on commas, semicolons, "/", "&" and "and",
    ignoring separators inside parentheses so that details such as
    "(angle closure, required surgery, ?laser)" stay with their relative.
    """
    chunks: List[str] = []
    buf: List[str] = []
    depth = 0
    i = 0
    lowered = text.lower()
    while i < len(text):
        ch = text[i]
        if ch == "(":
            depth += 1
        elif ch == ")":
            depth = max(0, depth - 1)
        if depth == 0:
            if ch in ",;/&":
                chunks.append("".join(buf))
                buf = []
                i += 1
                continue
            m = re.match(r"\s+and\s+", lowered[i:])
            if m:
                chunks.append("".join(buf))
                buf = []
                i += m.end()
                continue
        buf.append(ch)
        i += 1
    chunks.append("".join(buf))
    cleaned = [normalize_whitespace(c) for c in chunks]
    # "and other relatives" leaves an empty chunk after ", "
    return [re.sub(r"^and\s+", "", c, flags=re.I) for c in cleaned if c]


# ============================================================
# Per-relative extraction
# ============================================================

def extract_parentheticals(text: str) -> Tuple[str, List[str]]:
    """Remove top-level "(...)" groups, returning the remaining text and their contents."""
    details: List[str] = []
    out: List[str] = []
    buf: List[str] = []
    depth = 0
    for ch in text:
        if ch == "(":
            if depth > 0:
                buf.append(ch)
            depth += 1
        elif ch == ")" and depth > 0:
            depth -= 1
            if depth == 0:
                details.append(normalize_whitespace("".join(buf)))
                buf = []
            else:
                buf.append(ch)
        elif depth > 0:
            buf.append(ch)
        else:
            out.append(ch)
    if buf:  # unbalanced "(" -- keep the tail as a detail
        details.append(normalize_whitespace("".join(buf)))
    return normalize_whitespace("".join(out)), [d for d in details if d]


def is_possible_only(text: str) -> bool:
    """True when a detail is only an uncertainty word, e.g. "(possibly)"."""
    return bool(_POSSIBLE_ONLY.match(text))


def extract_possible(text: str) -> Tuple[str, bool]:
    """Strip a leading uncertainty word: "possibly mother" -> ("mother", True)."""
    if _POSSIBLE_PREFIX.match(text):
        return _POSSIBLE_PREFIX.sub("", text), True
    return text, False


def extract_count(text: str) -> Tuple[str, Union[int, str, None]]:
    """
    Strip a leading count: "3 sisters" -> ("sisters", 3), "many uncles" -> ("uncles", "M").
    Returns (text, None) when there is no count.
    """
    m = _COUNT_RE.match(text)
    if not m:
        return text, None
    raw = m.group("count").lower()
    count = int(raw) if raw.isdigit() else COUNT_WORDS[raw]
    return text[m.end():], count


def strip_first_cousin(text: str) -> str:
    return _FIRST_PREFIX.sub("", text)


def extract_lineage_side(text: str) -> Tuple[str, Optional[str]]:
    """Pull "mother's side" / "father side" phrasing out of text, returning the lineage."""
    m = _SIDE_PATTERN.search(text)
    if not m:
        return text, None
    lineage = LINEAGE_SIDE_WORDS[m.group(1).lower()]
    return normalize_whitespace(text[: m.start()] + " " + text[m.end():]), lineage


def split_lineage_prefix(text: str) -> Tuple[Optional[str], str]:
    """ "maternal cousin" -> ("maternal", "cousin"); no prefix -> (None, text)."""
    m = _LINEAGE_PREFIX.match(text)
    if not m:
        return None, text
    return m.group(1).lower(), text[m.end():]


def clean_relative_text(text: str) -> str:
    """Drop punctuation and possessives, keeping letters, digits, spaces, apostrophes, hyphens."""
    text = re.sub(r"[^\w\s'-]", "", text)
    return normalize_whitespace(text.replace("'s", ""))


def singularize(term: str) -> Optional[str]:
    """Singular form of the last word, or None if it does not look plural."""
    words = term.split(" ")
    last = words[-1]
    if last in IRREGULAR_PLURALS:
        single = IRREGULAR_PLURALS[last]
    elif last.endswith("s") and len(last) > 3:
        single = last[:-1]
    else:
        return None
    return " ".join(words[:-1] + [single])
