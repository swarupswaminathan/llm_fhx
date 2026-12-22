'''
Standardization for FHX labels.

Test run from the fhx_standardization directory with:
    python -m src.fhx_standardization

The input is a FHX label, for example:
    "yes: mother, brother"

This standardizer is used to make LLM-generated labels and human "true" labels
directly comparable, so identical FHx labels always render to an identical string.

Standardization applies the formatting rules from fhx_prompt_config.py.
'''

import json
from dataclasses import asdict
from typing import Any, Dict

from .parser import (
    parse_fhx_label,
    render_fhx_label,
)

FAILED_MATCH_FLAGS = {"ambiguous", "unmapped"}


def standardize_fhx_label(fhx_label: str) -> Dict[str, Any]:
    """
    Standardize a single FHx glaucoma label.

    Args:
        fhx_label: Raw FHx label text, e.g. "Yes: Mother, Maternal GM (blind)".

    Returns:
        dict with:
          - raw_input: the original FHx label
          - standardized_fhx_list: standardized string: "No", "Not mentioned",
            "Yes", or "Yes: <relatives>" (sorted by degree, then alphabetically)
          - parsed_items: structured parse (status, relatives, degrees, lineage,
            details) for logging/debugging
          - failed_match: True if the status or any relative was ambiguous/unmapped
    """
    parsed = parse_fhx_label(fhx_label)

    return {
        "raw_input": fhx_label,
        "standardized_fhx_list": render_fhx_label(parsed),
        "parsed_items": asdict(parsed),
        "failed_match": parsed.confidence_flag in FAILED_MATCH_FLAGS,
    }


if __name__ == "__main__":
    examples = [
        ("Not mentioned"),
        ("no"),
        ("unknown"),
        ("yes: mother, brother"),
        ("yes: neice, maternal cousin"),
        ("yes: brother, brother, sisters"),

        # TODO: fix these examples
        ("Yes: 3 cousins (possibly), maternal GM (blind)"),
        ("Yes: Maternal Grandma (blind), paternal aunt"),
        ("Yes: brother, many uncles (elevated IOP)"),
        ("Yes: cousins, other relatives"),
        ("Yes: paternal grandfather (possibly blind), family"),
    ]

    for label in examples:
        result = standardize_fhx_label(label)
        print(f"INPUT: {label}")
        print(f"OUTPUT: {result['standardized_fhx_list']}")
        print(json.dumps(result["parsed_items"], indent=2))
        print("-" * 80)
