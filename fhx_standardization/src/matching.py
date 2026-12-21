# matching.py

from typing import Optional, Tuple

from rapidfuzz.distance import DamerauLevenshtein

from .constants import SYNONYMS_FHX_TERMS
from .utils import normalize_whitespace, singularize


# ============================================================
# Bounded fuzzy matching
# ============================================================

AUTO_CORRECT_DISTANCE_CUTOFF = 0.22
AMBIGUOUS_DISTANCE_CUTOFF = 0.34
MIN_SCORE_GAP = 0.06

_ALL_CANDIDATES = sorted(SYNONYMS_FHX_TERMS.keys())


def normalized_dl_distance(a: str, b: str) -> float:
    """Normalized Damerau-Levenshtein distance in [0, 1] (0 = exact match)."""
    if not a and not b:
        return 0.0
    dist = DamerauLevenshtein.distance(a, b)
    return dist / max(len(a), len(b), 1)


def score_candidate(token: str, candidate: str) -> float:
    """Lower is better. Base is normalized DL distance with a length-mismatch penalty."""
    score = normalized_dl_distance(token, candidate)
    len_diff = abs(len(token) - len(candidate))
    if len_diff >= 4:
        score += 0.08
    elif len_diff >= 2:
        score += 0.03
    return score


def bounded_fuzzy_map_relative(
    token: str,
) -> Tuple[Optional[str], str, Optional[str], float]:
    """
    Map a raw relative token to a canonical relative term.

    Returns (canonical, confidence_flag, note, score).
    confidence_flag is one of: clean / corrected / ambiguous / unmapped.
    """
    token = normalize_whitespace(token.lower())
    if not token:
        return None, "unmapped", "empty token", float("inf")

    # Exact synonym / canonical hit
    if token in SYNONYMS_FHX_TERMS:
        return SYNONYMS_FHX_TERMS[token], "clean", None, 0.0

    scored = [(cand, score_candidate(token, cand)) for cand in _ALL_CANDIDATES]
    scored.sort(key=lambda x: x[1])

    best_term, best_score = scored[0]
    canon = SYNONYMS_FHX_TERMS[best_term]

    # Several synonyms can share a canonical term ("mgm", "maternal gm"), so the
    # runner-up is the best-scoring candidate that maps to a DIFFERENT relative.
    second_term, second_score = next(
        ((c, s) for c, s in scored[1:] if SYNONYMS_FHX_TERMS[c] != canon),
        (None, float("inf")),
    )

    if best_score <= AUTO_CORRECT_DISTANCE_CUTOFF and (second_score - best_score >= MIN_SCORE_GAP):
        return (
            canon,
            "corrected",
            f"fuzzy corrected: {token} -> {best_term} -> {canon} "
            f"(score={best_score:.3f}, second={second_score:.3f})",
            best_score,
        )

    if best_score <= AMBIGUOUS_DISTANCE_CUTOFF:
        return (
            None,
            "ambiguous",
            f"ambiguous fuzzy match for '{token}'; best='{best_term}' "
            f"score={best_score:.3f}; second='{second_term}' score={second_score:.3f}",
            best_score,
        )

    return (
        None,
        "unmapped",
        f"low-confidence fuzzy match for '{token}'; best='{best_term}' score={best_score:.3f}",
        best_score,
    )


def resolve_relative_name(term: str) -> Tuple[Optional[str], bool, str, Optional[str]]:
    """
    Map a cleaned, lowercased relative term to a canonical term, trying the
    singular form for plurals ("cousins", "children").

    Returns (canonical, plural, flag, note). canonical is None when ambiguous/unmapped.
    """
    single = singularize(term)

    # Exact hits first, so a plural is never fuzzy-matched when its singular is known.
    if term in SYNONYMS_FHX_TERMS:
        return SYNONYMS_FHX_TERMS[term], False, "clean", None
    if single and single in SYNONYMS_FHX_TERMS:
        return SYNONYMS_FHX_TERMS[single], True, "clean", None

    # Otherwise fuzzy-match; on failure report the closer of the two attempts.
    best_flag, best_note, best_score = "unmapped", None, float("inf")
    for candidate, plural in ((term, False), (single, True)):
        if not candidate:
            continue
        canon, flag, note, score = bounded_fuzzy_map_relative(candidate)
        if canon is not None:
            return canon, plural, flag, note
        if score < best_score:
            best_flag, best_note, best_score = flag, note, score

    return None, False, best_flag, best_note
