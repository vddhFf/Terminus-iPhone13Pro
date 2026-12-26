#!/usr/bin/env python3
"""Insert an OffsetFinder2-generated target profile into target_profile.m.

usage: prepare_profile.py <target_profile.m> <generated_row.h>

The generated file has a C comment header followed by one struct initializer.
The entry is appended to kProfiles[] unless a row with the same identifier is
already present.
"""

import pathlib
import sys


def main() -> int:
    if len(sys.argv) != 3:
        print(__doc__, file=sys.stderr)
        return 2
    target = pathlib.Path(sys.argv[1])
    row_path = pathlib.Path(sys.argv[2])

    text = row_path.read_text()
    if "*/" in text:
        text = text.split("*/", 1)[1]
    lines = [line for line in text.splitlines() if line.strip()]
    if not lines or not lines[0].lstrip().startswith("{"):
        print(f"{row_path}: no struct initializer found", file=sys.stderr)
        return 1
    row = "\n".join(lines).rstrip()
    if not row.endswith(","):
        row += ","

    ident = None
    for line in lines:
        if ".identifier" in line:
            ident = line.split('"')[1]
            break
    if not ident:
        print(f"{row_path}: no .identifier field", file=sys.stderr)
        return 1

    src = target.read_text()
    if f'"{ident}"' in src:
        print(f"profile {ident} already present, skipping")
        return 0

    marker = "\n};\n\nconst KRWTargetProfile *KRWTargetProfileFind"
    if marker not in src:
        print("kProfiles table end marker not found", file=sys.stderr)
        return 1
    src = src.replace(marker, "\n" + row + marker, 1)
    target.write_text(src)
    print(f"inserted profile {ident} into {target}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
