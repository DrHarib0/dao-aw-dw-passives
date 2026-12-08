"""Build the mod's two tables from the game's own, row by row.

ABI_base_awdual.gda: Arcane Warrior copies of the four Dual-Weapon talents. Rows 6, 8, 5 and
3036 of abi_base.gda (Training, Finesse, Expert, Mastery) are copied byte for byte, all 51
columns (16 of them have no known name, among them the Dexterity requirement), and only the
columns in CHANGES are set.

prcscr_awdual.gda: runs aw_dualweapon_area whenever an area loads. Built from the layout of
BioWare's prcscr_o_shale.gda (a PRCSCR table of the Stone Prisoner offer).

A new table keeps its source's layout: same structs, same columns.

Usage (Python 3, nothing else; daofiles.py next to this file reads the game's files):
    python <this file> "<game dir>" <output folder>
"""

from __future__ import annotations

import struct
import sys
from pathlib import Path

import daofiles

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

_STRING = 0xE  # a field holding an offset to a string
_NONE = 0xFFFFFFFF


def first_row_id(source: bytes) -> int:
    """The ID of a table's first row."""
    rows = daofiles.read_gda(source, ["ID"])
    if not rows:
        raise ValueError("the table has no rows")
    return int(rows[0]["ID"])


def build(source: bytes, changes_by_row: dict[int, dict[str | int, int | str]]) -> bytes:
    if source[:8] != b"GFF V4.0" or source[12:16] != b"G2DA":
        raise ValueError("not a 2DA table")
    struct_count, base = struct.unpack_from("<2I", source, 20)
    layouts = {}
    for index in range(struct_count):
        kind, field_count, fields_at, size = struct.unpack_from("<4s3I", source, 28 + index * 16)
        fields = [struct.unpack_from("<IHHI", source, fields_at + f * 12) for f in range(field_count)]
        layouts[kind] = (fields, size)
    column_size = layouts[b"colm"][1]
    row_fields, row_size = layouts[b"rows"]

    columns_at, rows_at = struct.unpack_from("<2I", source, base)
    (column_count,) = struct.unpack_from("<I", source, base + columns_at)
    columns_blob = source[base + columns_at : base + columns_at + 4 + column_count * column_size]
    hashes = [
        struct.unpack_from("<I", columns_blob, 4 + c * column_size)[0] for c in range(column_count)
    ]
    if len(row_fields) != column_count:
        raise ValueError("rows and columns do not match")
    column_of = {h: i for i, h in enumerate(hashes)}

    (row_count,) = struct.unpack_from("<I", source, base + rows_at)
    id_field = row_fields[column_of[daofiles.column_id("ID")]][3]
    source_rows = {}
    for r in range(row_count):
        at = base + rows_at + 4 + r * row_size
        (row_id,) = struct.unpack_from("<i", source, at + id_field)
        source_rows[row_id] = source[at : at + row_size]

    # new data block: top struct, columns (copied), rows, then the strings
    new_columns_at = 8
    new_rows_at = new_columns_at + len(columns_blob)
    strings_at = new_rows_at + 4 + len(changes_by_row) * row_size
    strings = bytearray()
    rows = bytearray(struct.pack("<I", len(changes_by_row)))

    def add_string(raw: bytes) -> int:
        offset = strings_at + len(strings)
        strings.extend(raw)
        strings.extend(b"\0" * (-len(raw) % 4))  # keep every string 4-byte aligned
        return offset

    for source_id, changes in changes_by_row.items():
        row = bytearray(source_rows[source_id])
        for index, (_label, kind, _flags, offset) in enumerate(row_fields):
            if kind != _STRING:
                continue
            (value,) = struct.unpack_from("<I", row, offset)
            if value != _NONE:  # copy the original string as it is stored
                (length,) = struct.unpack_from("<I", source, base + value)
                raw = source[base + value : base + value + 4 + length * 2]
                struct.pack_into("<I", row, offset, add_string(raw))
        for name, new in changes.items():
            index = column_of[name if isinstance(name, int) else daofiles.column_id(name)]
            _label, kind, _flags, offset = row_fields[index]
            if kind == _STRING:
                text = str(new).encode("utf-16-le")
                raw = struct.pack("<I", len(text) // 2) + text
                struct.pack_into("<I", row, offset, add_string(raw))
            elif isinstance(new, float):
                struct.pack_into("<f", row, offset, new)
            else:
                struct.pack_into("<i", row, offset, new)
        rows.extend(row)

    data = struct.pack("<2I", new_columns_at, new_rows_at) + columns_blob + rows + strings
    return source[:base] + data


def read_from(archive_path: Path, name: str) -> bytes:
    archive = daofiles.open_archive(archive_path)
    entry = next(e for e in archive.entries if e.name.lower() == name)
    return daofiles.read(archive, entry)


def main() -> None:
    game, out = Path(sys.argv[1]), Path(sys.argv[2])
    out.mkdir(parents=True, exist_ok=True)

    abi_base = read_from(game / "packages/core/data/2da.erf", "abi_base.gda")
    (out / "ABI_base_awdual.gda").write_bytes(build(abi_base, CHANGES))
    print(f"wrote {out / 'ABI_base_awdual.gda'}")

    prcscr = read_from(game / "Offers/dao_prc_ocp_2/core/data/2da.erf", "prcscr_o_shale.gda")
    (out / "prcscr_awdual.gda").write_bytes(build(prcscr, {first_row_id(prcscr): PRCSCR_ROW}))
    print(f"wrote {out / 'prcscr_awdual.gda'}")


if __name__ == "__main__":
    main()
