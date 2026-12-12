"""Build Griffon's Bite from the game's own files.

Griffon's Bite is a copy of Griffon's Beak (gen_im_wep_mel_bax_grf.uti, a two-handed battleaxe)
without attribute requirements, with properties for rogues. Bodahn sells it in camp.

The requirement goes through the game's own item property "No attribute requirements"
(itemprps.gda row 10000, on Everd's weapons among others), not through a base item type of
its own: the item stays a Battleaxe (base item 40), so every talent that looks at the weapon
(Lethality, the two-handed talents) treats it as one.

- griffons_bite.uti: the item, copied from Griffon's Beak with every field; only the fields in
  ITEM_CHANGES, the properties and the set differ.
- griffonsbite_en-us.tlk: its name and description, in the layout of the game's
  core_en-us.tlk.
- prcscr_griffonsbite.gda: runs griffons_bite_store when the party camp loads (same layout as
  BioWare's prcscr_o_shale.gda).

Usage (Python 3, nothing else; scripts/daofiles.py at the repository's root reads the game's
files):
    python <this file> "<game dir>" <output folder>
"""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "scripts"))
import daofiles  # noqa: E402
from daofiles import G3_INT, Gff3Field, Gff3Struct, LocString  # noqa: E402

SOURCE_ITEM = "gen_im_wep_mel_bax_grf.uti"  # Griffon's Beak
ITEM = "griffons_bite"  # resource name and tag

# The talk table's strings: 316100000 and up is used by no talk table in the game
NAME_ID = 316100000
DESCRIPTION_ID = 316100001
STRINGS = {
    NAME_ID: "Griffon's Bite",
    DESCRIPTION_ID: (
        "A twin of the Grey Wardens' Griffon's Beak, forged for a Warden who fought with "
        "cunning rather than strength. Its balance lets any hand wield it, not just a strong "
        "arm, and it finds the gaps in armor that a heavier blow would miss."
    ),
}

# Fields of the item that differ from Griffon's Beak; base item, material, model and icon stay
ITEM_CHANGES: dict[str, object] = {
    "TemplateResRef": ITEM,
    "Tag": ITEM,
    "LocalizedName": LocString(NAME_ID),
    "Description": LocString(DESCRIPTION_ID),
    # 10 times Griffon's Beak's 1333. The game scales Cost into the price: Griffon's Beak
    # sells for 25,995 copper, so this should sell for about 26 gold
    "Cost": 13330,
}

# (itemprps.gda ID, power). Griffon's Beak has +damage vs. darkspawn (1511), kept here, and the
# Grey Warden restriction (6031), dropped
PROPERTIES = [
    (10000, 0),  # No attribute requirements (power 0, as on Everd's weapons)
    (6099, 3),  # Increase Attack: +6 (2 per power)
    (1203, 15),  # Increase Melee Crit Chance: +15%
    (1004, 4),  # Increase Cunning: +4
    (1511, 2),  # +4 damage vs. darkspawn (2 per power), as on Griffon's Beak
]

# Griffon's Beak is one of set 1 with Griffon's Helm (immune to flanking); the copy is in none
NO_SET = -1

# The camp hook: one row, the party camp only
PRCSCR_ID = 316100  # PRCSCR rows of all mods are merged: unique, like the other IDs
PRCSCR_ROW: dict[str | int, int | str] = {
    "ID": PRCSCR_ID,
    "AreaListName": "cam100ar_camp_plains",
    "Script": "griffons_bite_store",
}


def build_item(source: bytes) -> bytes:
    item = daofiles.read_gff3(source)
    root = item.root
    for label, value in ITEM_CHANGES.items():
        root[label] = value
    list_struct_type = root["PropertiesList"][0].type  # type: ignore[index]
    root["PropertiesList"] = [
        Gff3Struct(
            list_struct_type,
            [Gff3Field("PropertyID", G3_INT, prop), Gff3Field("PropertyPower", G3_INT, power)],
        )
        for prop, power in PROPERTIES
    ]
    variables = {v["Name"]: v for v in root["VarTable"]}  # type: ignore[attr-defined]
    variables["ITEM_SET"]["Value"] = NO_SET
    return daofiles.write_gff3(item)


def main() -> None:
    game, out = Path(sys.argv[1]), Path(sys.argv[2])
    out.mkdir(parents=True, exist_ok=True)
    data = game / "packages/core/data"

    def write(name: str, content: bytes) -> None:
        (out / name).write_bytes(content)
        print(f"wrote {out / name}")

    write(f"{ITEM}.uti", build_item(daofiles.read_resource(data / "designeritems.erf", SOURCE_ITEM)))

    core_tlk = (data / "talktables/core_en-us.tlk").read_bytes()
    taken = set(STRINGS) & set(daofiles.read_tlk(core_tlk))
    if taken:
        sys.exit(f"core_en-us.tlk already uses the string ids {sorted(taken)}")
    write("griffonsbite_en-us.tlk", daofiles.write_tlk(core_tlk, STRINGS))

    prcscr = daofiles.read_resource(
        game / "Offers/dao_prc_ocp_2/core/data/2da.erf", "prcscr_o_shale.gda"
    )
    first = daofiles.first_row_id(prcscr)
    write("prcscr_griffonsbite.gda", daofiles.copy_gda_rows(prcscr, {first: PRCSCR_ROW}))


if __name__ == "__main__":
    main()
