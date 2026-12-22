# parser.py

from typing import Dict, List, Optional

from .models import ParsedFhx, ParsedRelative
from .matching import resolve_relative_name
from .constants import (
    CANONICAL_FHX_TERMS,
    COUNT_MULTIPLE,
    DEGREE_UNSPECIFIED,
    FHX_RELATIVE_DEGREE,
    FHX_STATUS_NOT_MENTIONED,
    FHX_STATUS_YES,
    LINEAGE_MATERNAL,
    LINEAGE_PATERNAL,
    UNSPECIFIED_RELATIVE_TERMS,
)
from .utils import (
    clean_relative_text,
    detect_status,
    extract_count,
    extract_lineage_side,
    extract_parentheticals,
    extract_possible,
    is_possible_only,
    join_notes,
    normalize_whitespace,
    singularize,
    split_lineage_prefix,
    split_relative_chunks,
    strip_first_cousin,
)


# Confidence flags ordered from least to most severe.
_FLAG_SEVERITY = {"clean": 0, "corrected": 1, "ambiguous": 2, "unmapped": 3}


def _worst_flag(flags: List[str]) -> str:
    if not flags:
        return "clean"
    return max(flags, key=lambda f: _FLAG_SEVERITY.get(f, 0))


# ============================================================
# Relative-level parsing (one comma-delimited relative)
# ============================================================

def parse_relative(chunk: str) -> Optional[ParsedRelative]:
    raw = chunk

    text, raw_details = extract_parentheticals(chunk)

    possible = False
    lineage: Optional[str] = None
    details: List[str] = []
    for detail in raw_details:
        if is_possible_only(detail):
            possible = True
            continue
        rest, side = extract_lineage_side(detail)
        if side:
            lineage = side
            if not rest:
                continue
            detail = rest
        details.append(detail)

    text = text.lower().strip(" .:-")
    text, side = extract_lineage_side(text)
    lineage = lineage or side

    text, is_possible = extract_possible(text)
    possible = possible or is_possible

    text, count = extract_count(text)
    text = strip_first_cousin(text)
    text = clean_relative_text(text)

    if not text:
        # A bare parenthetical, e.g. "Yes (blinding)" -- nothing to standardize.
        if details:
            return ParsedRelative(
                raw=raw, relative=None, degree=None, details=details,
                confidence_flag="clean", correction_notes="detail only, no relative named",
            )
        return None

    single = singularize(text)
    if text in UNSPECIFIED_RELATIVE_TERMS or (single in UNSPECIFIED_RELATIVE_TERMS):
        if count is None and text not in UNSPECIFIED_RELATIVE_TERMS:
            count = COUNT_MULTIPLE              # "other relatives"
        return ParsedRelative(
            raw=raw,
            relative=None,
            degree=DEGREE_UNSPECIFIED,
            lineage=lineage,
            count=count,
            possible=possible,
            details=details,
            confidence_flag="clean",
            correction_notes="unspecified relative",
        )

    # Separate an explicit lineage word so it can be recombined with the base term
    # ("maternal cousin" has no canonical form, but "cousin" does).
    lineage_word = None
    canon, is_plural, flag, note = resolve_relative_name(text)
    if canon is None:
        prefix, base = split_lineage_prefix(text)
        if prefix:
            lineage_word = prefix
            canon, is_plural, flag, note = resolve_relative_name(base)
    if count is None and is_plural:
        # A bare plural ("sisters") means more than one, number unstated.
        count = COUNT_MULTIPLE

    if canon is None:
        return ParsedRelative(
            raw=raw,
            relative=text,
            degree=None,
            lineage=lineage or lineage_word,
            count=count,
            possible=possible,
            details=details,
            confidence_flag=flag,               # ambiguous or unmapped
            correction_notes=note,
        )

    lineage = lineage or lineage_word
    if canon.startswith(f"{LINEAGE_MATERNAL} "):
        lineage = LINEAGE_MATERNAL
    elif canon.startswith(f"{LINEAGE_PATERNAL} "):
        lineage = LINEAGE_PATERNAL
    elif lineage and f"{lineage} {canon}" in CANONICAL_FHX_TERMS:
        canon = f"{lineage} {canon}"

    return ParsedRelative(
        raw=raw,
        relative=canon,
        degree=FHX_RELATIVE_DEGREE.get(canon),
        lineage=lineage,
        count=count,
        possible=possible,
        details=details,
        confidence_flag=flag,
        correction_notes=note,
    )


# ============================================================
# Label-level parsing
# ============================================================

def parse_fhx_label(label: Optional[str]) -> ParsedFhx:
    """
    Parse one FHx glaucoma label, e.g. "Yes: Mother, Maternal Grandmother (blind)".

    Relatives are returned in source order; use sort_entries() to order them.
    """
    raw_chunk = label if label is not None else ""
    text = normalize_whitespace(raw_chunk)

    if not text:
        return ParsedFhx(raw_chunk=raw_chunk, fhx_status=FHX_STATUS_NOT_MENTIONED)

    status, remainder, status_flag, status_note = detect_status(text)

    relatives: List[ParsedRelative] = []
    if remainder and status in (None, FHX_STATUS_YES):
        for chunk in split_relative_chunks(remainder):
            rel = parse_relative(chunk)
            if rel is not None:
                relatives.append(rel)

    if status is None:
        if any(r.relative or r.degree == DEGREE_UNSPECIFIED for r in relatives):
            # A relative named with no status keyword is a positive history.
            status = FHX_STATUS_YES
            status_flag = "corrected"
            status_note = "no status keyword; relative named, read as Yes"
        else:
            return ParsedFhx(
                raw_chunk=raw_chunk,
                fhx_status=FHX_STATUS_NOT_MENTIONED,
                confidence_flag="unmapped",
                correction_notes=f'could not read a status from "{text}"',
            )

    if status != FHX_STATUS_YES:
        note = status_note
        if remainder:
            note = join_notes(note, f'ignored text after status: "{remainder}"')
        return ParsedFhx(
            raw_chunk=raw_chunk,
            fhx_status=status,
            confidence_flag=status_flag,
            correction_notes=note,
        )

    # Parentheticals with no relative ("Yes (blinding)") are kept as notes only.
    detail_only = [r for r in relatives if r.relative is None and r.degree is None]
    named = [r for r in relatives if r not in detail_only]
    detail_note = None
    if detail_only:
        detail_note = "status details: " + "; ".join(
            d for r in detail_only for d in r.details
        )

    specific = [r for r in named if r.relative is not None]
    relative_unspecified = not specific

    degrees = [r.degree for r in named if r.degree is not None and r.degree != DEGREE_UNSPECIFIED]
    closest_degree = min(degrees) if degrees else DEGREE_UNSPECIFIED

    flag = _worst_flag([status_flag] + [r.confidence_flag for r in named])
    return ParsedFhx(
        raw_chunk=raw_chunk,
        fhx_status=FHX_STATUS_YES,
        relatives=named,
        relative_unspecified=relative_unspecified,
        closest_degree=closest_degree,
        confidence_flag=flag,
        correction_notes=join_notes(status_note, detail_note),
    )


# ============================================================
# Ordering: by degree, then alphabetical
# ============================================================

def sort_entries(entries: List[ParsedRelative]) -> List[ParsedRelative]:
    """
    Order relatives closest degree first, then alphabetically by rendered name
    (ignoring the "possible" prefix). Unknown degrees sort last.
    """
    def key(entry: ParsedRelative):
        degree = entry.degree if entry.degree is not None else DEGREE_UNSPECIFIED + 1
        return (degree, _render_name(entry).lower())

    return sorted(entries, key=key)


# ============================================================
# Rendering
# ============================================================

def _render_name(entry: ParsedRelative) -> str:
    name = entry.relative or "relative"
    if entry.lineage and not name.startswith(f"{entry.lineage} "):
        name = f"{entry.lineage} {name}"
    return name


def _render_base(entry: ParsedRelative) -> str:
    """Relative name with lineage and "possible", without the count suffix."""
    name = _render_name(entry)
    return f"possible {name}" if entry.possible else name


def _render_count(count) -> str:
    """" x2" / " xM" suffix; a single relative (None or 1) gets no suffix."""
    if count is None or count == 1:
        return ""
    return f" x{count}"


def _merge_counts(a, b):
    """Add two counts; None counts as one relative, and "M" absorbs everything."""
    if a == COUNT_MULTIPLE or b == COUNT_MULTIPLE:
        return COUNT_MULTIPLE
    return (a or 1) + (b or 1)


def render_entry(entry: ParsedRelative) -> str:
    """
    Render one relative, e.g. "maternal aunt", "possible mother", "sister x2",
    "cousin xM". Details are not added here; render_fhx_label() adds them
    in parentheses.
    """
    return _render_base(entry) + _render_count(entry.count)


def render_fhx_label(parsed: ParsedFhx) -> str:
    """
    Render a whole label: "No", "Not mentioned", "Yes", or "Yes: <relatives>".
    Relatives are sorted, and repeats of the same relative (same lineage and
    certainty) are merged with their counts added: "sister, 2 sisters" -> "sister x3".
    """
    if parsed.fhx_status != FHX_STATUS_YES:
        return parsed.fhx_status

    merged: Dict[str, object] = {}       # base name -> count, in sorted order
    details: Dict[str, list] = {}
    for entry in sort_entries(parsed.relatives):
        base = _render_base(entry)
        if base in merged:
            merged[base] = _merge_counts(merged[base], entry.count)
        else:
            merged[base] = entry.count
        details.setdefault(base, []).extend(entry.details)

    # A vague term ("family", "other relatives") is written as "unspecified relative".
    # If it is the only entry and has no details, the label stays a plain "Yes".
    rendered = []
    for base, count in merged.items():
        notes = details[base]
        if base == "relative":
            if len(merged) == 1 and not notes:
                continue
            base, count = "unspecified relative", None
        text = base + _render_count(count)
        if notes:
            text += f" ({', '.join(notes)})"
        rendered.append(text)
    if not rendered:
        return FHX_STATUS_YES
    return f"{FHX_STATUS_YES}: {', '.join(rendered)}"
