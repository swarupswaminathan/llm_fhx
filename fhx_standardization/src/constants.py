'''
Constants and controlled vocabularies for family history standardization.
Customize to your institution's conventions and commonly used abbreviations.
'''

# ============================================================
# Canonical FHx terms -- customize to your institution's conventions
# ============================================================

CANONICAL_FHX_TERMS = {
    "sister",
    "brother",
    "sibling",
    "twin sister",
    "twin brother",
    "twin", # include?
    "mother",
    "father",
    "parent",
    "maternal grandmother",
    "maternal grandfather",
    "maternal grandparent",
    "paternal grandmother",
    "paternal grandfather",
    "paternal grandparent",
    "grandmother",
    "grandfather",
    "grandparent",
    "maternal great grandmother",
    "maternal great grandfather",
    "maternal great grandparent",
    "paternal great grandmother",
    "paternal great grandfather",
    "paternal great grandparent",
    "great grandmother",
    "great grandfather",
    "great grandparent",
    "maternal aunt",
    "maternal uncle",
    "paternal aunt",
    "paternal uncle",
    "aunt",
    "uncle",
    "cousin",
    "daughter",
    "son",
    "child",
    "niece",
    "nephew",
}

# ============================================================
# Synonyms and abbreviations for FHx terms -- customize to your institution's conventions
# ============================================================

SYNONYMS_FHX_TERMS = {
    "sister" : "sister",
    "brother" : "brother",
    "sibling" : "sibling",
    "twin sister" : "twin sister",
    "twin brother" : "twin brother",
    "twin" : "twin",
    
    # mother
    "mother" : "mother",
    "mom" : "mother",

    # father
    "father" : "father",
    "dad" : "father",

    "parent" : "parent",

    # maternal grandmother
    "maternal grandmother" : "maternal grandmother",
    "maternal gm" : "maternal grandmother",
    "mgm" : "maternal grandmother",
    
    # maternal grandfather
    "maternal grandfather" : "maternal grandfather",
    "maternal gf" : "maternal grandfather",
    "mgf" : "maternal grandfather",

    # maternal grandparent
    "maternal grandparent" : "maternal grandparent",
    "maternal gp" : "maternal grandparent",
    "mgp" : "maternal grandparent",

    # paternal grandmother
    "paternal grandmother" : "paternal grandmother",
    "paternal gm" : "paternal grandmother",
    "pgm" : "paternal grandmother",

    # paternal grandfather
    "paternal grandfather" : "paternal grandfather",
    "paternal gf" : "paternal grandfather",
    "pgf" : "paternal grandfather",

    # paternal grandparent
    "paternal grandparent" : "paternal grandparent",
    "paternal gp" : "paternal grandparent",
    "pgp" : "paternal grandparent",

    # grandmother
    "grandmother" : "grandmother",
    "gm" : "grandmother",

    # grandfather
    "grandfather" : "grandfather",
    "gf" : "grandfather",

    # grandparent
    "grandparent" : "grandparent",
    "gp" : "grandparent",

    # maternal great grandmother
    "maternal great grandmother" : "maternal great grandmother",
    "maternal great gm" : "maternal great grandmother",

    # maternal great grandfather
    "maternal great grandfather" : "maternal great grandfather",
    "maternal great gf" : "maternal great grandfather",

    # maternal great grandparent
    "maternal great grandparent" : "maternal great grandparent",
    "maternal great gp" : "maternal great grandparent",

    # paternal great grandmother
    "paternal great grandmother" : "paternal great grandmother",
    "paternal great gm" : "paternal great grandmother",

    # paternal great grandfather
    "paternal great grandfather" : "paternal great grandfather",
    "paternal great gf" : "paternal great grandfather",

    # paternal great grandparent
    "paternal great grandparent" : "paternal great grandparent",
    "paternal great gp" : "paternal great grandparent",

    # great grandmother
    "great grandmother" : "great grandmother",
    "great gm" : "great grandmother",

    # great grandfather
    "great grandfather" : "great grandfather",
    "great gf" : "great grandfather",

    # great grandparent
    "great grandparent" : "great grandparent",
    "great gp" : "great grandparent",

    # maternal aunt
    "maternal aunt" : "maternal aunt",
    "maternal uncle" : "maternal uncle",
    "paternal aunt" : "paternal aunt",
    "paternal uncle" : "paternal uncle",
    "aunt" : "aunt",
    "uncle" : "uncle",
    "cousin" : "cousin",
    "daughter" : "daughter",
    "son" : "son",
    "child" : "child",
    "niece" : "niece",
    "nephew" : "nephew",
}

# ============================================================
# FHx glaucoma status
# ============================================================

FHX_STATUS_YES = "Yes"
FHX_STATUS_NO = "No"
FHX_STATUS_NOT_MENTIONED = "Not mentioned"
FHX_STATUS_VALUES = (FHX_STATUS_YES, FHX_STATUS_NO, FHX_STATUS_NOT_MENTIONED)

# ============================================================
# Lineage (side of the family)
# ============================================================

LINEAGE_MATERNAL = "maternal"
LINEAGE_PATERNAL = "paternal"
LINEAGE_VALUES = (LINEAGE_MATERNAL, LINEAGE_PATERNAL)

# ============================================================
# Degree of relationship
#   1 = parent / sibling / child (incl. twin)
#   2 = grandparent / aunt / uncle
#   3 = cousin / great grandparent
#   4 = niece / nephew  (genetically 2nd degree; kept at 4 for now, still under review)
#   999 = relative named but degree cannot be determined (e.g. "family")
# ============================================================

DEGREE_UNSPECIFIED = 999

FHX_RELATIVE_DEGREE = {
    # 1st degree
    "sister" : 1,
    "brother" : 1,
    "sibling" : 1,
    "twin sister" : 1,
    "twin brother" : 1,
    "twin" : 1,
    "mother" : 1,
    "father" : 1,
    "parent" : 1,
    "daughter" : 1,
    "son" : 1,
    "child" : 1,

    # 2nd degree
    "maternal grandmother" : 2,
    "maternal grandfather" : 2,
    "maternal grandparent" : 2,
    "paternal grandmother" : 2,
    "paternal grandfather" : 2,
    "paternal grandparent" : 2,
    "grandmother" : 2,
    "grandfather" : 2,
    "grandparent" : 2,
    "maternal aunt" : 2,
    "maternal uncle" : 2,
    "paternal aunt" : 2,
    "paternal uncle" : 2,
    "aunt" : 2,
    "uncle" : 2,

    # 3rd degree
    "maternal great grandmother" : 3,
    "maternal great grandfather" : 3,
    "maternal great grandparent" : 3,
    "paternal great grandmother" : 3,
    "paternal great grandfather" : 3,
    "paternal great grandparent" : 3,
    "great grandmother" : 3,
    "great grandfather" : 3,
    "great grandparent" : 3,
    "cousin" : 3,

    # 4th (per notebook convention)
    "niece" : 4,
    "nephew" : 4,
}
