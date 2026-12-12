"""Read and write the game's files, as far as the mods' build scripts need.

- ERF archives: read (open_archive, read, read_resource).
- 2DA tables (.gda, GFF V4.0): read columns (read_gda), build a table from rows of another
  (copy_gda_rows).
- GFF V3.2 files such as item templates (.uti): read and write whole (read_gff3, write_gff3).
- Talk tables (.tlk, GFF V4.0): read (read_tlk), write in another table's layout (write_tlk).

The readers of archives, 2DA tables and talk tables are copied from dao-modman
(https://github.com/DrHarib0/dao-modman, MIT license, same author): src/dao_modman/core/erf.py
and src/dao_modman/core/gff.py.
"""

from __future__ import annotations

import os
import struct
import zlib
from dataclasses import dataclass, field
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


def read_resource(archive_path: Path, name: str) -> bytes:
    """One file of an archive, by name (case ignored)."""
    archive = open_archive(archive_path)
    for entry in archive.entries:
        if entry.name.lower() == name.lower():
            return read(archive, entry)
    raise ErfError(f"{archive_path}: no {name}")


# -- building 2DA tables ------------------------------------------------------------------

_GDA_STRING = 0xE  # a field holding an offset to a string


def first_row_id(source: bytes) -> int:
    """The ID of a table's first row."""
    rows = read_gda(source, ["ID"])
    if not rows:
        raise GffError("the table has no rows")
    return int(rows[0]["ID"])  # type: ignore[call-overload]


def copy_gda_rows(source: bytes, changes_by_row: dict[int, dict[str | int, int | str]]) -> bytes:
    """A new 2DA table with the given rows of source, byte for byte, and in each only the
    listed columns set (by name or by hash, for columns whose name is not known).

    The new table keeps its source's layout: same structs, same columns.
    """
    if source[:8] != b"GFF V4.0" or source[12:16] != b"G2DA":
        raise GffError("not a 2DA table")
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
        raise GffError("rows and columns do not match")
    column_of = {h: i for i, h in enumerate(hashes)}

    (row_count,) = struct.unpack_from("<I", source, base + rows_at)
    id_field = row_fields[column_of[column_id("ID")]][3]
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
        for _label, kind, _flags, offset in row_fields:
            if kind != _GDA_STRING:
                continue
            (value,) = struct.unpack_from("<I", row, offset)
            if value != _NONE:  # copy the original string as it is stored
                (length,) = struct.unpack_from("<I", source, base + value)
                raw = source[base + value : base + value + 4 + length * 2]
                struct.pack_into("<I", row, offset, add_string(raw))
        for name, new in changes.items():
            index = column_of[name if isinstance(name, int) else column_id(name)]
            _label, kind, _flags, offset = row_fields[index]
            if kind == _GDA_STRING:
                # the game's tables count a closing NUL, and the game relies on it: without
                # it, it reads on into the next bytes (an AreaListName then matches no area)
                text = (str(new) + "\0").encode("utf-16-le")
                raw = struct.pack("<I", len(text) // 2) + text
                struct.pack_into("<I", row, offset, add_string(raw))
            elif isinstance(new, float):
                struct.pack_into("<f", row, offset, new)
            else:
                struct.pack_into("<i", row, offset, new)
        rows.extend(row)

    data = struct.pack("<2I", new_columns_at, new_rows_at) + columns_blob + rows + strings
    return source[:base] + data


# -- GFF V3.2 (item templates and other Aurora-style files) -------------------------------

# field types
G3_BYTE, G3_CHAR, G3_WORD, G3_SHORT, G3_DWORD, G3_INT = 0, 1, 2, 3, 4, 5
G3_DWORD64, G3_INT64, G3_FLOAT, G3_DOUBLE = 6, 7, 8, 9
G3_STRING, G3_RESREF, G3_LOCSTRING, G3_VOID, G3_STRUCT, G3_LIST = 10, 11, 12, 13, 14, 15
_G3_INLINE = {0: "<B", 1: "<b", 2: "<H", 3: "<h", 4: "<I", 5: "<i", 8: "<f"}
_G3_WIDE = {6: "<Q", 7: "<q", 9: "<d"}


@dataclass
class LocString:
    """A localized string: an id into the talk tables (-1: none), and/or texts in the file
    as (language, text)."""

    strref: int = -1
    texts: list[tuple[int, str]] = field(default_factory=list)


@dataclass
class Gff3Field:
    label: str
    type: int
    value: object  # int, float, str, bytes, LocString, Gff3Struct or list[Gff3Struct]


@dataclass
class Gff3Struct:
    type: int
    fields: list[Gff3Field] = field(default_factory=list)

    def get(self, label: str) -> Gff3Field:
        for f in self.fields:
            if f.label == label:
                return f
        raise KeyError(label)

    def __getitem__(self, label: str) -> object:
        return self.get(label).value

    def __setitem__(self, label: str, value: object) -> None:
        self.get(label).value = value


@dataclass
class Gff3File:
    file_type: bytes  # e.g. b"UTI "
    root: Gff3Struct


def read_gff3(data: bytes) -> Gff3File:
    """A whole GFF V3.2 file, every field type included."""
    try:
        if data[4:8] != b"V3.2":
            raise GffError(f"not a GFF V3.2 file: {data[:8]!r}")
        (structs_at, n_structs, fields_at, n_fields, labels_at, n_labels, data_at, _data_size,
         indices_at, _indices_size, lists_at, _lists_size) = struct.unpack_from("<12I", data, 8)
        _require(data, structs_at, n_structs, 12)
        _require(data, fields_at, n_fields, 12)
        _require(data, labels_at, n_labels, 16)
        labels = [
            data[labels_at + i * 16 : labels_at + i * 16 + 16].split(b"\0")[0].decode("latin-1")
            for i in range(n_labels)
        ]

        def read_field(index: int) -> Gff3Field:
            kind, label, value = struct.unpack_from("<3I", data, fields_at + index * 12)
            at = data_at + value
            result: object
            if kind in _G3_INLINE:
                fmt = _G3_INLINE[kind]
                (result,) = struct.unpack(fmt, struct.pack("<I", value)[: struct.calcsize(fmt)])
            elif kind in _G3_WIDE:
                (result,) = struct.unpack_from(_G3_WIDE[kind], data, at)
            elif kind == G3_STRING:
                (size,) = struct.unpack_from("<I", data, at)
                result = data[at + 4 : at + 4 + size].decode("latin-1")
            elif kind == G3_RESREF:
                result = data[at + 1 : at + 1 + data[at]].decode("latin-1")
            elif kind == G3_LOCSTRING:
                _total, strref, parts = struct.unpack_from("<IiI", data, at)
                loc, at = LocString(strref), at + 12
                for _ in range(parts):
                    language, size = struct.unpack_from("<iI", data, at)
                    loc.texts.append((language, data[at + 8 : at + 8 + size].decode("utf-8")))
                    at += 8 + size
                result = loc
            elif kind == G3_VOID:
                (size,) = struct.unpack_from("<I", data, at)
                result = data[at + 4 : at + 4 + size]
            elif kind == G3_STRUCT:
                result = read_struct(value)
            elif kind == G3_LIST:
                (count,) = struct.unpack_from("<I", data, lists_at + value)
                ids = struct.unpack_from(f"<{count}I", data, lists_at + value + 4)
                result = [read_struct(i) for i in ids]
            else:
                raise GffError(f"unknown field type {kind}")
            return Gff3Field(labels[label], kind, result)

        def read_struct(index: int) -> Gff3Struct:
            kind, offset, count = struct.unpack_from("<iII", data, structs_at + index * 12)
            if count == 1:
                ids: tuple[int, ...] = (offset,)
            else:
                ids = struct.unpack_from(f"<{count}I", data, indices_at + offset)
            return Gff3Struct(kind, [read_field(i) for i in ids])

        return Gff3File(data[:4], read_struct(0))
    except (struct.error, IndexError, UnicodeDecodeError) as exc:
        raise GffError(f"malformed GFF V3.2 data: {exc}") from exc


def write_gff3(gff: Gff3File) -> bytes:
    """A GFF V3.2 file from a tree as read_gff3 returns it."""
    structs: list[bytes | None] = []
    fields: list[bytes] = []
    labels: list[str] = []
    field_data = bytearray()
    field_indices = bytearray()
    list_indices = bytearray()

    def label_index(label: str) -> int:
        if len(label.encode("latin-1")) > 16:
            raise GffError(f"label longer than 16 characters: {label}")
        if label not in labels:
            labels.append(label)
        return labels.index(label)

    def add_data(raw: bytes) -> int:
        offset = len(field_data)
        field_data.extend(raw)
        return offset

    def write_struct(node: Gff3Struct) -> int:
        index = len(structs)
        structs.append(None)  # its place is taken first: the root must be struct 0
        ids = [write_field(f) for f in node.fields]
        if len(ids) == 1:
            offset = ids[0]
        else:
            offset = len(field_indices)
            field_indices.extend(struct.pack(f"<{len(ids)}I", *ids))
        structs[index] = struct.pack("<iII", node.type, offset, len(ids))
        return index

    def write_field(f: Gff3Field) -> int:
        index = len(fields)
        fields.append(b"")
        kind, value = f.type, f.value
        if kind in _G3_INLINE:
            raw = struct.pack(_G3_INLINE[kind], value).ljust(4, b"\0")
            (stored,) = struct.unpack("<I", raw)
        elif kind in _G3_WIDE:
            stored = add_data(struct.pack(_G3_WIDE[kind], value))
        elif kind == G3_STRING:
            text = str(value).encode("latin-1")
            stored = add_data(struct.pack("<I", len(text)) + text)
        elif kind == G3_RESREF:
            text = str(value).encode("latin-1")
            if len(text) > 255:
                raise GffError(f"resref too long: {value}")
            stored = add_data(bytes([len(text)]) + text)
        elif kind == G3_LOCSTRING:
            assert isinstance(value, LocString)
            parts = b"".join(
                struct.pack("<iI", language, len(t := text.encode("utf-8"))) + t
                for language, text in value.texts
            )
            body = struct.pack("<iI", value.strref, len(value.texts)) + parts
            stored = add_data(struct.pack("<I", len(body)) + body)
        elif kind == G3_VOID:
            assert isinstance(value, bytes)
            stored = add_data(struct.pack("<I", len(value)) + value)
        elif kind == G3_STRUCT:
            assert isinstance(value, Gff3Struct)
            stored = write_struct(value)
        elif kind == G3_LIST:
            assert isinstance(value, list)
            ids = [write_struct(s) for s in value]
            stored = len(list_indices)
            list_indices.extend(struct.pack(f"<{len(ids) + 1}I", len(ids), *ids))
        else:
            raise GffError(f"unknown field type {kind}")
        fields[index] = struct.pack("<3I", kind, label_index(f.label), stored)
        return index

    write_struct(gff.root)
    blocks = [
        b"".join(s for s in structs if s is not None),
        b"".join(fields),
        b"".join(label.encode("latin-1").ljust(16, b"\0") for label in labels),
        bytes(field_data),
        bytes(field_indices),
        bytes(list_indices),
    ]
    counts = [len(structs), len(fields), len(labels)] + [len(b) for b in blocks[3:]]
    header = bytearray(gff.file_type + b"V3.2")
    at = 8 + 12 * 4
    for block, count in zip(blocks, counts):
        header += struct.pack("<2I", at, count)
        at += len(block)
    return bytes(header) + b"".join(blocks)


# -- talk tables (GFF V4.0, type "TLK ") --------------------------------------------------


def read_tlk(data: bytes) -> dict[int, str]:
    """String id -> text of an uncompressed talk table (TLK V0.2)."""
    try:
        if data[:8] != b"GFF V4.0" or data[12:16] != b"TLK ":
            raise GffError("not a talk table")
        if data[16:20] != b"V0.2":
            raise GffError(f"talk table version {data[16:20]!r}: only V0.2 can be read")
        (base,) = struct.unpack_from("<I", data, 24)  # where the data block starts
        (list_at,) = struct.unpack_from("<I", data, base)
        if list_at == _NONE:
            return {}  # a table without strings
        (count,) = struct.unpack_from("<I", data, base + list_at)
        _require(data, base + list_at + 4, count, 8)
        strings: dict[int, str] = {}
        for index in range(count):
            string_id, offset = struct.unpack_from("<2I", data, base + list_at + 4 + index * 8)
            if offset == _NONE:
                continue
            strings[string_id] = _wide_string(data, base + offset)
        return strings
    except (struct.error, IndexError) as exc:
        raise GffError(f"malformed talk table: {exc}") from exc


def write_tlk(layout: bytes, strings: dict[int, str]) -> bytes:
    """A talk table holding strings, in the layout (header and structs) of another, such as
    the game's core_en-us.tlk: one list of (string id, offset to the text), sorted by id."""
    read_tlk(layout)  # refuse anything but a talk table this module can read back
    (base,) = struct.unpack_from("<I", layout, 24)
    entries_at = 4  # the top struct holds only the list's offset; the list follows it
    texts_at = entries_at + 4 + 8 * len(strings)
    entries = bytearray(struct.pack("<I", len(strings)))
    texts = bytearray()
    for string_id, text in sorted(strings.items()):
        raw = (text + "\0").encode("utf-16-le")  # the game's tables count a closing NUL
        entries += struct.pack("<2I", string_id, texts_at + len(texts))
        texts += struct.pack("<I", len(raw) // 2) + raw
    return layout[:base] + struct.pack("<I", entries_at) + entries + texts
