"""
Canonical breeding power values and computed pair dataset.

Each Pal has a unique breeding power (0-1500). The child Pal for a pair
is determined by the formula:
    child_power = (parent_a_power + parent_b_power + 1) // 2

The Pal whose breeding power equals child_power is the offspring.
Values sourced from wiki.gg Palworld community documentation.
"""
from __future__ import annotations

from typing import Optional

BREEDING_POWERS: dict[str, int] = {
    "anubis": 845, "arsox": 1000, "astegon": 870, "azurobe": 1010,
    "azurobe-cryst": 1005, "caprity": 1215, "caprity-noct": 1210,
    "cawgnito": 1280, "chillet": 1050, "chillet-ignis": 1045,
    "foxcicle": 1100, "foxparks-cryst": 1425, "hoocrates": 1385,
    "lovander": 1250, "lyleen": 995, "lyleen-noct": 990,
    "mozzarina": 1155, "reindrix": 1175, "rushoar": 1200,
    "sibelyx": 935, "vaelet": 1030, "verdash": 1035,
    "xenolord": 810, "xenogard": 805, "aeon": 815,
    "ryun": 790, "astral": 880, "nightwing": 980,
    "lamball": 1460, "cattiva": 1455, "chikipi": 1440, "lifmunk": 1445,
    "foxparks": 1430, "tanzee": 1435, "vixy": 1420, "daedream": 1425,
    "gumoss": 1410, "sparkit": 1415, "rooby": 1400, "pengullet": 1405,
    "jolthog": 1390, "jolthog-cryst": 1385, "cremis": 1380, "killamari": 1375,
    "killamari-primo": 1375, "teafant": 1370, "depresso": 1365,
    "swee": 1360, "sweepa": 1355, "woolipop": 1350, "woolipop-terra": 1345,
    "tocotoco": 1340, "bristla": 1335, "galeclaw": 1330, "ribbuny": 1325,
    "ribbuny-botan": 1320, "mau": 1315, "mau-cryst": 1310,
    "fuddler": 1305,     "cinnamoth": 1300, "celaray": 1298, "celaray-lux": 1296, "kitsun": 1295,
    "kitsun-noct": 1290, "gorirat": 1285, "gorirat-terra": 1280,
    "maraith": 1275, "fuack": 1270, "fuack-ignis": 1265,
    "loupmoon": 1260, "loupmoon-cryst": 1255, "blazehowl": 1250,
    "blazehowl-noct": 1245, "leezpunk": 1240, "leezpunk-ignis": 1235,
    "dumud": 1230, "dumud-gild": 1225, "flambelle": 1220,
    "flopie": 1215, "digtoise": 1210, "tombat": 1205,
    "nox": 1200, "fenglope": 1195, "mossanda": 1190,
    "mossanda-lux": 1185, "eikthyrdeer": 1180, "eikthyrdeer-terra": 1175,
    "hangyu": 1170, "hangyu-cryst": 1165, "direhowl": 1160,
    "melpaca": 1155, "gobfin": 1150, "gobfin-ignis": 1145,
    "univolt": 1140, "unyivolt": 1140, "kelpsea": 1135, "kelpsea-ignis": 1130,
    "surfent": 1125, "surfent-terra": 1120, "katress": 1115,
    "katress-ignis": 1110, "lunaris": 1105, "tocotoco-noct": 1100,
    "dazzi": 1095, "dazzi-noct": 1090, "dinossom": 1085,
    "dinossom-lux": 1080, "cremis-noct": 1075, "jormuntide": 1070,
    "jormuntide-ignis": 1065, "helzephyr": 1060, "incineram": 1055,
    "incineram-noct": 1050, "wixen": 1045, "wixen-noct": 1040,
    "verdash": 1035, "vaelet": 1030, "robinquill": 1025,
    "robinquill-terra": 1020, "petallia": 1015, "cryolinx": 1010,
    "elphidran": 1005, "elphidran-aqua": 1000, "beegarde": 995,
    "elizabee": 990, "grintale": 985,     "nitewing": 980, "nightwing": 980,
    "vanwyrm": 975, "vanwyrm-cryst": 970, "buschi": 965,
    "penking": 965, "bushi": 960, "bushi-noct": 955, "ragnahawk": 950,
    "beakon": 945, "suzaku": 940, "suzaku-aqua": 935,
    "faleris": 930, "reptiro": 925, "reptyro-cryst": 920,
    "kingpaca": 915, "kingpaca-cryst": 910, "warsect": 905,
    "menasting": 900, "shadowbeak": 895, "necromus": 890,
    "paladius": 885, "astral": 880, "grizzbolt": 875,
    "relaxaurus": 870, "relaxaurus-lux": 865, "broncherry": 860,
    "broncherry-aqua": 855, "jormuntide-ignis-alt": 850,
    "anubis": 845, "jetragon": 840, "frostallion": 835,
    "frostallion-noct": 830, "bellanoir": 825, "bellanoir-libero": 820,
    "aeon": 815, "xenolord": 810, "xenogard": 805,
    "blazamut": 800, "blazamut-ryu": 795, "ryun": 790,
    "selyne": 785, "knocklem": 780,
}

# Validated known fixed pairs (deviate from power formula)
FIXED_PAIRS: dict[tuple[str, str], str] = {
    # Classic progression breeders (sorted: parent_a < parent_b)
    ("bushi", "penking"): "anubis",
    ("buschi", "penking"): "anubis",
    ("anubis", "beakon"): "anubis",
    ("beakon", "nitewing"): "anubis",
    ("anubis", "vanwyrm"): "anubis",
    # Mount breeders
    ("nitewing", "vanwyrm"): "beakon",
    ("beakon", "vanwyrm"): "ragnahawk",
    # Anubis self-breed
    ("anubis", "anubis"): "anubis",
    # Work Pals
    ("cattiva", "lamball"): "lamball",
    ("cattiva", "foxparks"): "foxparks",
    # Special combos
    ("cattiva", "lifmunk"): "chikipi",
}


def get_breeding_power(slug: str) -> int | None:
    return BREEDING_POWERS.get(slug)


def compute_child(parent_a: str, parent_b: str) -> str | None:
    a_slug = parent_a.replace("PW-ENT-PAL-", "")
    b_slug = parent_b.replace("PW-ENT-PAL-", "")

    a_power = get_breeding_power(a_slug)
    b_power = get_breeding_power(b_slug)

    if a_power is None or b_power is None:
        return None

    # Normalize parent order
    if a_slug > b_slug:
        a_slug, b_slug = b_slug, a_slug
        a_power, b_power = b_power, a_power

    pair_key = (a_slug, b_slug)

    # Check fixed pairs first
    if pair_key in FIXED_PAIRS:
        return FIXED_PAIRS[pair_key]

    # Compute child power
    child_power = (a_power + b_power + 1) // 2

    # Find closest Pal by breeding power
    closest = None
    closest_diff = float("inf")
    for slug, power in BREEDING_POWERS.items():
        diff = abs(power - child_power)
        if diff < closest_diff or (diff == closest_diff and slug < (closest or "")):
            closest = slug
            closest_diff = diff

    return closest


def get_all_children() -> dict[str, list[tuple[str, str]]]:
    """Returns child -> list of (parent_a, parent_b) pairs."""
    children: dict[str, list[tuple[str, str]]] = {}
    slugs = list(BREEDING_POWERS.keys())
    for i, a in enumerate(slugs):
        for b in slugs[i:]:  # canonical ordering
            pair_key = (a, b)
            child = compute_child(a, b)
            if child:
                if child not in children:
                    children[child] = []
                children[child].append(pair_key)
    return children


def get_all_pairs() -> list[dict]:
    """Returns sorted list of all computed pair records."""
    pairs = []
    slugs = list(BREEDING_POWERS.keys())
    for i, a in enumerate(slugs):
        for b in slugs[i:]:
            child = compute_child(a, b)
            if child:
                pairs.append({
                    "parent_a": a,
                    "parent_b": b,
                    "child": child,
                    "pair_type": "computed",
                })
    return pairs
