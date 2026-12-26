#!/usr/bin/env python3
"""Add the A15 (HWX subtype 5) carrier templates to Terminus's Xcode project.

usage: patch_project.py <terminus-repo-dir>

OffsetFinder2 generates a profile row that names read_s5_template / zero_s5_template.
Those files exist in the PR branch's resources/ but are not in the Resources build
phase, so without this the app cannot find them at runtime.
"""

import pathlib
import sys

TEMPLATES = [
    ("read_s5_template.hwx", "B10000000000000000000001", "B20000000000000000000001"),
    ("zero_s5_template.hwx", "B10000000000000000000002", "B20000000000000000000002"),
]


def main() -> int:
    if len(sys.argv) != 2:
        print(__doc__, file=sys.stderr)
        return 2
    root = pathlib.Path(sys.argv[1])
    pbx = root / "Terminus.xcodeproj" / "project.pbxproj"
    if not pbx.is_file():
        print(f"{pbx}: not found", file=sys.stderr)
        return 1
    s = pbx.read_text()
    changed = False
    for name, bid, fid in TEMPLATES:
        if not (root / "resources" / name).is_file():
            print(f"missing resources/{name}", file=sys.stderr)
            return 1
        if f"{name} in Resources" in s:
            continue
        if bid in s or fid in s:
            print(f"id collision for {name}", file=sys.stderr)
            return 1
        s = s.replace(
            "/* End PBXBuildFile section */",
            f"\t\t{bid} /* {name} in Resources */ = {{isa = PBXBuildFile; fileRef = {fid} /* {name} */; }};\n/* End PBXBuildFile section */",
            1,
        )
        s = s.replace(
            "/* End PBXFileReference section */",
            f'\t\t{fid} /* {name} */ = {{isa = PBXFileReference; lastKnownFileType = file; path = {name}; sourceTree = "<group>"; }};\n/* End PBXFileReference section */',
            1,
        )
        marker = "\t\t\t\tA20000000000000000000015 /* zero_h18_template.hwx */,\n"
        if marker not in s:
            print("resources group marker not found", file=sys.stderr)
            return 1
        s = s.replace(marker, marker + f"\t\t\t\t{fid} /* {name} */,\n", 1)
        marker2 = "\t\t\t\tA1000000000000000000000D /* zero_h18_template.hwx in Resources */,\n"
        if marker2 not in s:
            print("resources build phase marker not found", file=sys.stderr)
            return 1
        s = s.replace(marker2, marker2 + f"\t\t\t\t{bid} /* {name} in Resources */,\n", 1)
        changed = True
    if changed:
        pbx.write_text(s)
        print("patched project with s5 templates")
    else:
        print("s5 templates already present")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
