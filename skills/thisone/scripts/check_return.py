"""Compare named local files with the versions a person saw and a check covered.

Record only file fingerprints. The command line defines the scope on every run.
Records never supply paths. No writes, subprocesses or network access.
"""
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import stat
import sys


MAX_FILES = 512
REPARSE_POINT = getattr(stat, "FILE_ATTRIBUTE_REPARSE_POINT", 0)
HEX = re.compile("[0-9a-f]{64}")


def fingerprint(path):
    """Hash a regular file without following links. Missing is distinct from empty."""
    try:
        for part in (*reversed(path.parents), path):
            info = part.lstat()
            reparse_point = getattr(info, "st_file_attributes", 0) & REPARSE_POINT
            if stat.S_ISLNK(info.st_mode) or reparse_point:
                raise ValueError("link")
    except FileNotFoundError:
        return None
    if not stat.S_ISREG(info.st_mode):
        raise ValueError("type")
    flags = os.O_RDONLY | getattr(os, "O_NOFOLLOW", 0) | getattr(os, "O_NONBLOCK", 0)
    with os.fdopen(os.open(path, flags | getattr(os, "O_BINARY", 0)), "rb") as f:
        if not os.path.samestat(info, os.fstat(f.fileno())):
            raise ValueError("replaced")
        value = hashlib.sha256()
        for chunk in iter(lambda: f.read(131072), b""):
            value.update(chunk)
        end = os.fstat(f.fileno())
    changed = (info.st_size, info.st_mtime_ns) != (end.st_size, end.st_mtime_ns)
    if changed or not os.path.samestat(end, path.lstat()):
        raise ValueError("modified")
    return value.hexdigest()


def capture(names):
    if not 1 <= len(names) <= MAX_FILES:
        raise ValueError("count")
    files = {}
    for name in names:
        path = Path(name)
        if path.anchor or not path.parts or ".." in path.parts:
            raise ValueError("scope")
        key = hashlib.sha256(os.fsencode(os.path.normcase(path.absolute()))).hexdigest()
        if key in files:
            raise ValueError("duplicate")
        files[key] = fingerprint(path)
    return files


def unique(pairs):
    if len(dict(pairs)) != len(pairs):
        raise ValueError("duplicate")
    return dict(pairs)


def load(name, current):
    if name is None:
        return None
    path = Path(name)
    if not stat.S_ISREG(path.lstat().st_mode):
        raise ValueError("record")
    with path.open("rb") as f:
        raw = f.read(131073)
    if len(raw) > 131072:
        raise ValueError("size")
    record = json.loads(raw.decode("utf-8"), object_pairs_hook=unique)
    if not isinstance(record, dict) or record.keys() != current.keys():
        raise ValueError("scope")
    for value in record.values():
        if value is not None and not (isinstance(value, str) and HEX.fullmatch(value)):
            raise ValueError("value")
    return record


def differences(current, checkpoint):
    if checkpoint is None:
        return None
    return [i for i, key in enumerate(current, 1) if current[key] != checkpoint[key]]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=["record", "compare"])
    parser.add_argument("--reviewed", help="Record of the version the user reviewed")
    parser.add_argument("--checked", help="Record of the inputs to the check")
    parser.add_argument("files", nargs="+", help="Relative file names, repeated on every run")
    args = parser.parse_intermixed_args()
    if args.mode == "record" and (args.reviewed is not None or args.checked is not None):
        parser.error("Only compare accepts checkpoints.")
    try:
        current = capture(args.files)
        if args.mode == "record":
            print(json.dumps(current))
            return 0
        reviewed = load(args.reviewed, current)
        checked = load(args.checked, current)
    except (OSError, ValueError, RecursionError, OverflowError):
        print('{"error":"Check the file list and records. Use regular files in the same workspace."}')
        return 2
    report = {
        "different_from_review": differences(current, reviewed),
        "different_from_check": differences(current, checked),
        "missing": [i for i, value in enumerate(current.values(), 1) if value is None],
    }
    print(json.dumps(report))
    return int(bool(report["missing"] or report["different_from_check"]))


if __name__ == "__main__":
    sys.exit(main())
