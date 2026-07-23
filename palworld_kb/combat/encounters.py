"""Canonical encounter records for combat planning."""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Optional


@dataclass
class Encounter:
    encounter_id: str = ""
    name: str = ""
    encounter_type: str = "field_boss"
    target_pal_slug: str = ""
    target_pal_id: str = ""
    level: int = 1
    elements: list[str] = field(default_factory=list)
    location: str = ""
    coordinates: str = ""
    coordinate_precision: str = "approximate"
    capturable: bool = True
    repeatable: bool = True
    prerequisites: str = ""
    rewards: str = ""
    notes: str = ""

    def to_dict(self) -> dict:
        return {
            "encounter_id": self.encounter_id,
            "name": self.name,
            "encounter_type": self.encounter_type,
            "target_pal_slug": self.target_pal_slug,
            "target_pal_id": self.target_pal_id,
            "level": self.level,
            "elements": self.elements,
            "location": self.location,
            "coordinates": self.coordinates,
            "coordinate_precision": self.coordinate_precision,
            "capturable": self.capturable,
            "repeatable": self.repeatable,
            "prerequisites": self.prerequisites,
        }


ENCOUNTERS: dict[str, Encounter] = {
    "chillet-field-boss": Encounter(
        encounter_id="enc-field-chillet",
        name="Chillet (Field Boss)", encounter_type="field_boss",
        target_pal_slug="chillet", target_pal_id="PW-ENT-PAL-chillet",
        level=11, elements=["Ice", "Dragon"],
        location="East of the Ravine Entrance, SE of Fort Ruins",
        coordinates="-133, -481",
        coordinate_precision="approximate",
        capturable=True, repeatable=True,
        rewards="Chillet capture, Technology Points, XP",
    ),
    "kingpaca-field-boss": Encounter(
        encounter_id="enc-field-kingpaca",
        name="Kingpaca (Field Boss)", encounter_type="field_boss",
        target_pal_slug="kingpaca", target_pal_id="PW-ENT-PAL-kingpaca",
        level=23, elements=["Neutral"],
        location="Western Peninsula of the Bamboo Groves",
        coordinates="-710, -316",
        capturable=True, repeatable=True,
        rewards="Kingpaca capture, Technology Points, XP",
    ),
    "penking-field-boss": Encounter(
        encounter_id="enc-field-penking",
        name="Penking (Field Boss)", encounter_type="field_boss",
        target_pal_slug="penking", target_pal_id="PW-ENT-PAL-penking",
        level=15, elements=["Water", "Ice"],
        location="Sealed Realm of the Frozen Penguin (SE of Fort Ruins)",
        coordinates="-36, -445",
        capturable=True, repeatable=True,
        rewards="Penking capture, Technology Points, XP, Ancient Civilization Parts",
    ),
    "bushi-field-boss": Encounter(
        encounter_id="enc-field-bushi",
        name="Bushi (Field Boss)", encounter_type="field_boss",
        target_pal_slug="bushi", target_pal_id="PW-ENT-PAL-bushi",
        level=23, elements=["Fire"],
        location="Twisted Bamboo Grove (Portal)",
        coordinates="-558, -326",
        capturable=True, repeatable=True,
        rewards="Bushi capture, Technology Points, XP",
    ),
    "anubis-field-boss": Encounter(
        encounter_id="enc-field-anubis",
        name="Anubis (Field Boss)", encounter_type="field_boss",
        target_pal_slug="anubis", target_pal_id="PW-ENT-PAL-anubis",
        level=47, elements=["Ground"],
        location="Dunes of Eternal Sands (NE corner portal)",
        coordinates="-629, -102",
        capturable=True, repeatable=True,
        rewards="Anubis capture, Technology Points, XP, Ancient Civilization Parts",
    ),
    "beakon-field-boss": Encounter(
        encounter_id="enc-field-beakon",
        name="Beakon (Field Boss)", encounter_type="field_boss",
        target_pal_slug="beakon", target_pal_id="PW-ENT-PAL-beakon",
        level=35, elements=["Electric"],
        location="North of the Deep Bamboo Thicket",
        coordinates="-782, -364",
        capturable=True, repeatable=True,
        rewards="Beakon capture, Technology Points, XP, Ancient Civilization Parts",
    ),
    "ragnahawk-field-boss": Encounter(
        encounter_id="enc-field-ragnahawk",
        name="Ragnahawk (Field Boss)", encounter_type="field_boss",
        target_pal_slug="ragnahawk", target_pal_id="PW-ENT-PAL-ragnahawk",
        level=38, elements=["Fire"],
        location="Mount Obsidian (Portal)",
        coordinates="-694, -558",
        capturable=True, repeatable=True,
        rewards="Ragnahawk capture, Technology Points, XP",
    ),
    "jormuntide-field-boss": Encounter(
        encounter_id="enc-field-jormuntide",
        name="Jormuntide (Field Boss)", encounter_type="field_boss",
        target_pal_slug="jormuntide", target_pal_id="PW-ENT-PAL-jormuntide",
        level=45, elements=["Water", "Dragon"],
        location="East of the Sealed Realm of the Frozen Penguin",
        coordinates="-108, -460",
        capturable=True, repeatable=True,
        rewards="Jormuntide capture, Technology Points, XP",
    ),
    "lyleen-noct-field-boss": Encounter(
        encounter_id="enc-field-lyleen-noct",
        name="Lyleen Noct (Field Boss)", encounter_type="field_boss",
        target_pal_slug="lyleen-noct", target_pal_id="PW-ENT-PAL-lyleen-noct",
        level=45, elements=["Dark"],
        location="No Man's Trail",
        coordinates="-394, -35",
        capturable=True, repeatable=True,
        rewards="Lyleen Noct capture, Technology Points, XP",
    ),
    "frostallion-legendary": Encounter(
        encounter_id="enc-legendary-frostallion",
        name="Frostallion (Legendary)", encounter_type="legendary",
        target_pal_slug="frostallion", target_pal_id="PW-ENT-PAL-frostallion",
        level=50, elements=["Ice"],
        location="Land of Absolute Zero (NW of the map)",
        coordinates="-8, -748",
        capturable=True, repeatable=False,
        rewards="Frostallion capture, Ancient Civilization Parts, Legendary Schematic",
        notes="Legendary Pal. Respawns after 1 hour if defeated but not captured.",
    ),
    "paladius-legendary": Encounter(
        encounter_id="enc-legendary-paladius",
        name="Paladius (Legendary)", encounter_type="legendary",
        target_pal_slug="paladius", target_pal_id="PW-ENT-PAL-paladius",
        level=50, elements=["Neutral"],
        location="Deep Sand Dunes (NE of the Dunes)",
        coordinates="-408, -107",
        capturable=True, repeatable=False,
        rewards="Paladius capture, Ancient Civilization Parts",
        notes="Legendary Pal. Spawns alongside Necromus. Respawns after 1 hour.",
    ),
    "necromus-legendary": Encounter(
        encounter_id="enc-legendary-necromus",
        name="Necromus (Legendary)", encounter_type="legendary",
        target_pal_slug="necromus", target_pal_id="PW-ENT-PAL-necromus",
        level=50, elements=["Dark"],
        location="Deep Sand Dunes (NE of the Dunes)",
        coordinates="-408, -107",
        capturable=True, repeatable=False,
        rewards="Necromus capture, Ancient Civilization Parts",
        notes="Legendary Pal. Spawns alongside Paladius. Respawns after 1 hour.",
    ),
    "jetragon-legendary": Encounter(
        encounter_id="enc-legendary-jetragon",
        name="Jetragon (Legendary)", encounter_type="legendary",
        target_pal_slug="jetragon", target_pal_id="PW-ENT-PAL-jetragon",
        level=50, elements=["Dragon"],
        location="Mount Obsidian (SE crater)",
        coordinates="-790, -673",
        capturable=True, repeatable=False,
        rewards="Jetragon capture, Ancient Civilization Parts, Legendary Schematic",
        notes="Fastest mount in game. Respawns after 1 hour. Bring heat-resistant armor.",
    ),
    "zoe-grizzbolt-tower": Encounter(
        encounter_id="enc-tower-zoe-grizzbolt",
        name="Zoe & Grizzbolt (Tower Boss)", encounter_type="tower_boss",
        target_pal_slug="grizzbolt", target_pal_id="PW-ENT-PAL-grizzbolt",
        level=10, elements=["Electric"],
        location="Rayne Syndicate Tower (SE of Plateau of Beginnings)",
        coordinates="182, -38",
        capturable=False, repeatable=True,
        rewards="Syndicate Medal x5 (first defeat), Technology Points",
        notes="First tower boss. Can be re-challenged. Not capturable.",
    ),
    "lily-yleen-tower": Encounter(
        encounter_id="enc-tower-lily-yleen",
        name="Lily & Lyleen (Tower Boss)", encounter_type="tower_boss",
        target_pal_slug="lyleen", target_pal_id="PW-ENT-PAL-lyleen",
        level=25, elements=["Grass"],
        location="Free Pal Alliance Tower (North of the map)",
        coordinates="-461, -56",
        capturable=False, repeatable=True,
        rewards="Syndicate Medal x8 (first defeat), Technology Points",
        notes="Second tower boss. Not capturable.",
    ),
}


def get_encounter(encounter_id: str) -> Optional[Encounter]:
    """Get encounter by its short ID or full encounter_id."""
    for eid, enc in ENCOUNTERS.items():
        if eid == encounter_id or enc.encounter_id == encounter_id:
            return enc
    return None


def find_encounters_by_level(min_level: int = 1, max_level: int = 50) -> list[Encounter]:
    return sorted(
        [e for e in ENCOUNTERS.values() if min_level <= e.level <= max_level],
        key=lambda e: e.level,
    )


def find_encounters_by_type(encounter_type: str) -> list[Encounter]:
    return sorted(
        [e for e in ENCOUNTERS.values() if e.encounter_type == encounter_type],
        key=lambda e: e.level,
    )
