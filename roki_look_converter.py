#!/usr/bin/env python3
"""ROKI LOOK Converter: convert .cube files to the S5 Unlocker LOOKS plugin format.

Output is a selected Style 31..39 file (LOOKxx.BIN) with separate photo and
view/video 9x9x9 tables. This is the exact 5,856-byte LUT1 format consumed
by the S5 Unlocker LOOKS plugin.
"""
from __future__ import annotations

import argparse
import re
import struct
import zlib
from pathlib import Path

from s5_lut_tools import lut_engine as engine

MAGIC = b"LUT1"
VERSION = 1
HEADER = struct.Struct("<4sHBBII")
NODE_COUNT = 9 ** 3
PAYLOAD_SIZE = 8 + 2 * NODE_COUNT * 4
EXPECTED_SIZE = HEADER.size + PAYLOAD_SIZE


def trunc_div(n: int, d: int) -> int:
    return n // d if n >= 0 else -((-n) // d)


def clamp(value: int, low: int, high: int) -> int:
    return max(low, min(high, value))


def encode_stage_table(table, node_order):
    """Pack one fitted table in the native format expected by the LOOKS plugin."""
    absolute = bool(table.absolute & 1)
    words = []
    for i in range(NODE_COUNT):
        at = node_order[i]
        word = 0
        for channel in range(3):
            move = (table.move[i][channel] * (1 << table.shift) * 256 + 128) >> 8
            if absolute:
                to = ((at & 15) * 32) + move
                if channel == 0:
                    value = clamp(trunc_div(to * 0x80 + 2 * 0x83, 4 * 0x83), 0, 63)
                else:
                    value = clamp((to + 2) >> 2, 0, 63)
            else:
                value = clamp(move, -31, 31)
            word = (word << 6) | (value & 63)
            at >>= 4
        words.append(word)
    return (7 if absolute else 15), words


def convert_cube(input_path: Path, output_path: Path, vlog: bool, target_style: int) -> None:
    raw = input_path.read_text(encoding="utf-8-sig")
    fitted = engine.convert(raw, vlog)
    # Match the firmware's physical 729-node order.
    node_order = tuple(y | (cb << 4) | (cr << 8) for y, cb, cr in engine.nodes())
    photo = encode_stage_table(fitted.tables[0], node_order)
    view = encode_stage_table(fitted.tables[1], node_order)

    payload = bytearray()
    payload += bytes((photo[0], view[0])) + bytes(6)
    payload += struct.pack("<729I", *photo[1])
    payload += struct.pack("<729I", *view[1])

    crc = zlib.crc32(payload) & 0xFFFFFFFF
    blob = HEADER.pack(MAGIC, VERSION, target_style, 1, len(payload), crc) + payload

    if len(blob) != EXPECTED_SIZE:
        raise RuntimeError(f"internal size error: {len(blob)} != {EXPECTED_SIZE}")

    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_bytes(blob)

    print(f"Input:  {input_path}")
    print(f"Output: {output_path}")
    print(f"Size:   {len(blob)} bytes")
    print(f"Format: {MAGIC.decode('ascii')} / version {VERSION}")
    print(f"Target: My Photo Style slot (target_style={target_style})")
    print(f"Input:  {'V-Log' if vlog else 'standard'}")
    print("Tables: photo + view/video, 729 nodes each")
    print(f"CRC32:  0x{crc:08X}")


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Convert .cube to a BIN file for the S5 Unlocker LOOKS plugin (styles 31..39)"
    )
    parser.add_argument("cube", type=Path, help="input 3D .cube file")
    parser.add_argument(
        "--vlog", action="store_true",
        help="confirm that the input .cube is designed for Panasonic V-Log"
    )
    parser.add_argument(
        "--style", type=int, choices=range(31, 40), default=31,
        help="target My Photo Style ID (31..39 only; default: 31)"
    )
    parser.add_argument(
        "--name", default="LOOK",
        help="human-readable filename prefix, e.g. ARRI-ALEXA or BMPCC"
    )
    parser.add_argument(
        "--out", type=Path, default=None,
        help="optional exact output path; filename must end in _STYLE.BIN"
    )
    args = parser.parse_args()
    if not 31 <= args.style <= 39:
        parser.error("invalid target style: ROKI LOOKS supports styles 31 through 39 only; no BIN was generated")
    if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_-]{0,23}", args.name):
        parser.error("--name must be 1-24 characters: letters, digits, '-' or '_' only")
    if not args.vlog:
        parser.error("this LUT target uses a V-Log base; pass --vlog")
    if not args.cube.is_file():
        parser.error(f"input file not found: {args.cube}")
    expected_name = f"{args.name}_{args.style}.BIN"
    if args.out is None:
        args.out = Path("S5PLUG") / "LOOKS" / expected_name
    elif args.out.name.upper() != expected_name.upper():
        parser.error(f"output filename must be {expected_name}; no BIN was generated")
    if args.out.exists():
        parser.error(f"refusing to overwrite existing file: {args.out}; choose another --name or remove it first")
    try:
        convert_cube(args.cube, args.out, args.vlog, args.style)
    except (OSError, UnicodeError, engine.LutError, ValueError, RuntimeError) as exc:
        parser.exit(2, f"ROKI Look Converter: ERROR: {exc}\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
