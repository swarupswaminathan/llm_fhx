# models.py

from dataclasses import dataclass, field
from typing import List, Optional

from .constants import (  # noqa: F401 - re-exported for convenience
    DEGREE_UNSPECIFIED,
    FHX_RELATIVE_DEGREE,
    FHX_STATUS_NO,
    FHX_STATUS_NOT_MENTIONED,
    FHX_STATUS_VALUES,
    FHX_STATUS_YES,
    LINEAGE_VALUES,
)


# ============================================================
# Canonical schema
# ============================================================


@dataclass
class ParsedRelative:
    """
    A single relative named in a positive FHx label.

    Relatives are comma-separated in the source label, e.g.
    "Yes: Maternal Grandfather (blind), Paternal aunt" -> two ParsedRelative entries.
    """

    raw: str
    relative: Optional[str]                 # canonical term from CANONICAL_FHX_TERMS, e.g. "maternal grandmother"
    degree: Optional[int] = None            # from FHX_RELATIVE_DEGREE, or DEGREE_UNSPECIFIED (999)
    lineage: Optional[str] = None           # one of LINEAGE_VALUES, or None when not stated
    plural: bool = False                    # "cousins", "sisters" -> more than one relative of this type
    possible: bool = False                  # uncertainty, e.g. "possibly mother"
    details: List[str] = field(default_factory=list)   # preserved modifiers, e.g. ["blind"], ["elevated IOP"]

    confidence_flag: str = "clean"          # clean / corrected / ambiguous / unmapped
    correction_notes: Optional[str] = None


@dataclass
class ParsedFhx:
    """
    A single standardized FHx glaucoma label for one note.

    Captures the ternary FHx glaucoma status, the relatives named, and each
    relative's degree. Relatives are only populated when fhx_status is "Yes".
    """

    raw_chunk: str
    fhx_status: str                         # one of FHX_STATUS_VALUES
    relatives: List[ParsedRelative] = field(default_factory=list)

    relative_unspecified: bool = False      # "Yes" with no relative named (bare "Yes", "family")
    closest_degree: Optional[int] = None    # min degree across relatives; DEGREE_UNSPECIFIED if none determinable; None if not "Yes"

    confidence_flag: str = "clean"          # worst flag across status and relatives
    correction_notes: Optional[str] = None
