"""
Tests for FHx label standardization.

Run from the fhx_standardization directory:
    python -m pytest tests/test_fhx.py -v

All labels below are typed examples. No patient data is used.
"""

import pytest

from src.fhx_standardization import standardize_fhx_label


@pytest.mark.parametrize(
    "label, expected",
    [
        # status only
        ("Not mentioned", "Not mentioned"),
        ("no", "No"),
        ("unknown", "Not mentioned"),
        # relatives, counts, spelling
        ("yes: mother, brother", "Yes: brother, mother"),
        ("yes: neice, maternal cousin", "Yes: maternal cousin, niece"),
        ("yes: brother, brother, sisters", "Yes: brother x2, sister xM"),
        # details in parentheses
        ("Yes: 3 cousins (possibly), maternal GM (blind)",
         "Yes: maternal grandmother (blind), possible cousin x3"),
        ("Yes: Maternal Grandma (blind), paternal aunt",
         "Yes: maternal grandmother (blind), paternal aunt"),
        ("Yes: brother, many uncles (elevated IOP)",
         "Yes: brother, uncle xM (elevated IOP)"),
        # vague terms
        ("Yes: cousins, other relatives",
         "Yes: cousin xM, unspecified relative"),
        ("Yes: paternal grandfather (possibly blind), family",
         "Yes: paternal grandfather (possibly blind), unspecified relative"),
        ("Yes: family", "Yes"),
        # new synonym
        ("Yes: grandpa", "Yes: grandfather"),
    ],
)
def test_standardize_fhx_label(label, expected):
    result = standardize_fhx_label(label)
    assert result["standardized_fhx_list"] == expected
