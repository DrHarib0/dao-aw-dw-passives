"""Read the game's ERF archives and 2DA tables (.gda), as far as build_gda.py needs.

Copied from dao-modman (https://github.com/DrHarib0/dao-modman, MIT license, same author):
src/dao_modman/core/erf.py and the 2DA part of src/dao_modman/core/gff.py.
"""

from __future__ import annotations

import os
import struct
import zlib
from dataclasses import dataclass
from pathlib import Path

# -- ERF archives (V2.0 and V2.2) ---------------------------------------------------------

_MAGIC_SIZE = 16  # "ERF V2.0" as UTF-16
_NAME_SIZE = 64  # 32 UTF-16 characters


class ErfError(Exception):
    pass


@dataclass(frozen=True)
class Entry:
    name: str
    offset: int
    size: int


@dataclass
class Archive:
    path: Path
    version: str
    entries: list[Entry]
    readable: bool  # False: contents are encrypted or compressed, only names are known


def open_archive(path: Path) -> Archive:
    """Read an archive's table of contents."""
    try:
        with path.open("rb") as fh:
            head = fh.read(56)
            version = head[:_MAGIC_SIZE].decode("utf-16-le", "replace")
            if version == "ERF V2.0":
                (count,) = struct.unpack_from("<I", head, 16)
                toc_at, entry_size, readable = 32, 72, True
            elif version == "ERF V2.2":
                count, _year, _day, _unknown, flags = struct.unpack_from("<5I", head, 16)
                toc_at, entry_size = 56, 76
                encrypted, compressed = (flags >> 4) & 0xF, flags >> 29
                readable = not encrypted and not compressed
            else:
                raise ErfError(f"{path}: not an ERF V2.0/V2.2 archive")
            # the count comes from the file: never ask for more than the file can hold
            if toc_at + count * entry_size > os.fstat(fh.fileno()).st_size:
                raise ErfError(f"{path}: truncated table of contents")
            fh.seek(toc_at)
            toc = fh.read(count * entry_size)
    except (OSError, struct.error) as exc:
        raise ErfError(f"cannot read {path}: {exc}") from exc
    if len(toc) != count * entry_size:
        raise ErfError(f"{path}: truncated table of contents")
    entries = []
    for at in range(0, len(toc), entry_size):
        name = toc[at : at + _NAME_SIZE].decode("utf-16-le", "replace").split("\0")[0]
        offset, size = struct.unpack_from("<2I", toc, at + _NAME_SIZE)
        entries.append(Entry(name, offset, size))
    return Archive(path, version, entries, readable)


def read(archive: Archive, entry: Entry) -> bytes:
    if not archive.readable:
        raise ErfError(f"{archive.path}: contents are encrypted or compressed")
    try:
        with archive.path.open("rb") as fh:
            if entry.offset + entry.size > os.fstat(fh.fileno()).st_size:
                raise ErfError(f"{archive.path}: {entry.name} is truncated")
            fh.seek(entry.offset)
            data = fh.read(entry.size)
    except OSError as exc:
        raise ErfError(f"cannot read {archive.path}: {exc}") from exc
    if len(data) != entry.size:
        raise ErfError(f"{archive.path}: {entry.name} is truncated")
    return data


# -- 2DA tables (GFF V4.0, type "G2DA") ---------------------------------------------------


class GffError(Exception):
    pass


_NONE = 0xFFFFFFFF  # a null reference in GFF V4.0 data


def _require(data: bytes, offset: int, count: int, size: int) -> None:
    """Refuse a table that cannot fit in the data.

    Counts come straight from the file. Without this check a corrupt count would be looped
    over as it stands: slicing past the end never fails, it just yields nothing, forever.
    """
    if size <= 0 or offset + count * size > len(data):
        raise GffError(f"a table of {count} entries does not fit in {len(data)} bytes")


def _wide_string(data: bytes, at: int) -> str:
    """A string stored as a character count followed by UTF-16 text."""
    (length,) = struct.unpack_from("<I", data, at)
    _require(data, at + 4, length, 2)
    return data[at + 4 : at + 4 + length * 2].decode("utf-16-le", "replace").rstrip("\0")


def column_id(name: str) -> int:
    """How a 2DA table (`.gda`) identifies a column: the CRC32 of its lower-case UTF-16 name."""
    return zlib.crc32(name.lower().encode("utf-16-le"))


def read_gda(data: bytes, columns: list[str]) -> list[dict[str, object]]:
    """The named columns of every row of a 2DA table (GFF V4.0, type "G2DA").

    Integer columns come back as int, string columns as str; a column the table does not
    have is left out of the rows.
    """
    try:
        if data[:8] != b"GFF V4.0" or data[12:16] != b"G2DA":
            raise GffError(f"not a 2DA table: {data[:16]!r}")
        struct_count, base = struct.unpack_from("<2I", data, 20)
        layouts = {}
        for index in range(struct_count):
            kind, field_count, fields_at, size = struct.unpack_from("<4s3I", data, 28 + index * 16)
            fields = [
                struct.unpack_from("<IHHI", data, fields_at + f * 12) for f in range(field_count)
            ]
            layouts[kind] = (fields, size)
        column_size, (row_fields, row_size) = layouts[b"colm"][1], layouts[b"rows"]
        columns_at, rows_at = struct.unpack_from("<2I", data, base)
        (column_count,) = struct.unpack_from("<I", data, base + columns_at)
        hashes = [
            struct.unpack_from("<I", data, base + columns_at + 4 + c * column_size)[0]
            for c in range(column_count)
        ]
        wanted = {column_id(name): name for name in columns}
        picked = [
            (wanted[column_hash], row_fields[index][1], row_fields[index][3])
            for index, column_hash in enumerate(hashes)
            if column_hash in wanted and index < len(row_fields)
        ]
        (row_count,) = struct.unpack_from("<I", data, base + rows_at)
        _require(data, base + rows_at + 4, row_count, row_size)
        rows = []
        for r in range(row_count):
            at = base + rows_at + 4 + r * row_size
            row: dict[str, object] = {}
            for name, kind, offset in picked:
                (value,) = struct.unpack_from("<I", data, at + offset)
                if kind != 0xE:  # not a string reference
                    row[name] = value
                elif value == _NONE:
                    row[name] = ""
                else:
                    row[name] = _wide_string(data, base + value)
            rows.append(row)
        return rows
    except (struct.error, IndexError, KeyError) as exc:
        raise GffError(f"malformed 2DA table: {exc}") from exc
