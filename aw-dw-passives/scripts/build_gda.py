"""Build the mod's two tables from the game's own, row by row.

ABI_base_awdual.gda: Arcane Warrior copies of the four Dual-Weapon talents. Rows 6, 8, 5 and
3036 of abi_base.gda (Training, Finesse, Expert, Mastery) are copied byte for byte, all 51
columns (16 of them have no known name, among them the Dexterity requirement), and only the
columns in CHANGES are set.

prcscr_awdual.gda: runs aw_dualweapon_area whenever an area loads. Built from the layout of
BioWare's prcscr_o_shale.gda (a PRCSCR table of the Stone Prisoner offer).

A new table keeps its source's layout: same structs, same columns.

Usage (Python 3, nothing else; scripts/daofiles.py at the repository's root reads the game's
files):
    python <this file> "<game dir>" <output folder>
"""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "scripts"))
import daofiles  # noqa: E402

# The required attribute's value. The column has no known name, only its hash; the column
# before it (b15c2b51) names the attribute, 2 = Dexterity for all four talents.
ATTRIBUTE_VALUE = 0x7CFE85D1

# source row ID -> {column name or hash: new value}. Columns not listed stay as in abi_base:
# texts, icons, costs, the Dexterity attribute itself, and Prereqlevel (Expert 9, Mastery 12).
CHANGES: dict[int, dict[str | int, int | str]] = {
    6: {  # Dual-Weapon Training; its effect needs the original (granted by script)
        "ID": 316000,
        "Label": "AW_DUAL_WEAPON_TRAINING",
        "abilitytype": 2,  # spell: costs spell points, like the mage's own talents
        "Guitype": 110,  # tab "Class: Arcane Warrior" (guitypes.gda)
        "prereqability": 4012,  # ABILITY_SPELL_HIDDEN_ARCANE_WARRIOR
    },
    8: {  # Dual-Weapon Finesse: its passive (+5 attack, +5 defense) works in the copy
        "ID": 316001,
        "Label": "AW_DUAL_WEAPON_FINESSE",
        "abilitytype": 2,
        "Guitype": 110,
        "prereqability": 316000,
    },
    5: {  # Dual-Weapon Expert; bleeding needs the original, which brings the passive too
        "ID": 316002,
        "Label": "AW_DUAL_WEAPON_EXPERT",
        "abilitytype": 2,
        "Guitype": 110,
        "prereqability": 316001,
        "Passive_id": 0,  # the granted original applies it: not twice
        ATTRIBUTE_VALUE: 20,  # Dexterity, instead of 26
    },
    3036: {  # Dual-Weapon Mastery; its effects check the original ID
        "ID": 316003,
        "Label": "AW_DUAL_WEAPON_MASTER",
        "abilitytype": 2,
        "Guitype": 110,
        "prereqability": 316002,
        "Passive_id": 0,
        ATTRIBUTE_VALUE: 24,  # Dexterity, instead of 36
    },
}

# The area-load hook: one row, every area
PRCSCR_ROW: dict[str | int, int | str] = {
    "ID": 316000,  # PRCSCR rows of all mods are merged: unique, like the talent IDs
    "AreaListName": "any",
    "Script": "aw_dualweapon_area",
}

def main() -> None:
    game, out = Path(sys.argv[1]), Path(sys.argv[2])
    out.mkdir(parents=True, exist_ok=True)

    abi_base = daofiles.read_resource(game / "packages/core/data/2da.erf", "abi_base.gda")
    (out / "ABI_base_awdual.gda").write_bytes(daofiles.copy_gda_rows(abi_base, CHANGES))
    print(f"wrote {out / 'ABI_base_awdual.gda'}")

    prcscr = daofiles.read_resource(
        game / "Offers/dao_prc_ocp_2/core/data/2da.erf", "prcscr_o_shale.gda"
    )
    first = daofiles.first_row_id(prcscr)
    (out / "prcscr_awdual.gda").write_bytes(daofiles.copy_gda_rows(prcscr, {first: PRCSCR_ROW}))
    print(f"wrote {out / 'prcscr_awdual.gda'}")


if __name__ == "__main__":
    main()
