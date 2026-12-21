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
    render_entry,
    sort_entries,
)

def standardize_fhx_label(fhx_label: str) -> Dict[str, Any]:
    """
    Standardize a single per-eye procedure label.

    Args:
        fhx_label: Raw FHX label text.

    Returns:
        dict with:
          - raw_input: the original FHX label
          - standardized_fhx_list: standardized string ("None" if empty)
          - parsed_items: structured per-entry parse (logging/debug info)
          - failed_match: True if any FHX label was ambiguous/unmapped
    """
    # TODO
    
    return {
        "raw_input": fhx_label,
        "standardized_fhx_list": "TEST_LABEL_STANDARDIZED",
        "parsed_items": "TEST_PARSED_ITEMS",
        "failed_match": False,
    }

if __name__ == "__main__":
    examples = [
        ("Not mentioned"),
        ("no"),
        ("unknown"),
        ("yes: mother, brother"),
    ]

    for label in examples:
        result = standardize_fhx_label(label)
        print(f"INPUT: {label}")
        print(f"OUTPUT: {result['standardized_fhx_list']}")
        print(json.dumps(result["parsed_items"], indent=2))
        print("-" * 80)
