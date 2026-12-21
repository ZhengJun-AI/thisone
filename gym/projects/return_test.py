"""Exercise the installed script on two local folders. No network or live actions."""
from itertools import product
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory

TOOL = Path(__file__).resolve().parents[2] / "thisone/scripts/check_return.py"


def run(tool=TOOL):
    with TemporaryDirectory() as temp:
        work = Path(temp)
        paths = ["app/config.txt", "docs/config.txt"]
        for target in paths:
            (work / target).parent.mkdir()

        def call(*args, code=0):
            result = subprocess.run(
                [sys.executable, "-I", "-B", str(tool), *args],
                capture_output=True, cwd=work, timeout=10
            )
            if result.returncode != code or result.stderr:
                raise AssertionError("Unexpected exit or diagnostic")
            if b"config.txt" in result.stdout or b"private example" in result.stdout:
                raise AssertionError("Names or contents in the output")
            return json.loads(result.stdout)

        def write(values):
            for name, value in zip(paths, values):
                path = work / name
                if value is None:
                    path.unlink(missing_ok=True)
                else:
                    path.write_bytes(value)

        # Same name in two folders. Identical, different, empty and missing are all distinct.
        a, b = b"private example A\n", b"private example B\n"
        write([a, a])
        reviewed = call("record", "--", *paths)
        (work / "reviewed").write_text(json.dumps(reviewed))
        write([b, a])
        checked = call("record", "--", *paths)
        (work / "tested").write_text(json.dumps(checked))

        flags = ["--reviewed", "reviewed", "--checked", "tested", "--"]
        count = 0
        for values in product([a, b, b"", None], repeat=2):
            write(values)
            for order in [(0, 1), (1, 0)]:
                def changed(old):
                    return [i for i, j in enumerate(order, 1) if values[j] != old[j]]
                expected = {
                    "different_from_review": changed([a, a]),
                    "different_from_check": changed([b, a]),
                    "missing": [i for i, j in enumerate(order, 1) if values[j] is None],
                }
                code = int(bool(expected["different_from_check"] or expected["missing"]))
                got = call("compare", *flags, *(paths[j] for j in order), code=code)
                if got != expected:
                    raise AssertionError("Incorrect report")
                count += 1

        write([a, a])
        unknown = call("compare", "--", *paths)
        if unknown != {"different_from_review": None, "different_from_check": None, "missing": []}:
            raise AssertionError("An unknown checkpoint was treated as a match")
        call("compare", *flags, paths[0], code=2)
        call("record", "--", paths[0], paths[0], code=2)
        call("record", "--", "../outside", code=2)
        call("record", "--", "docs", code=2)
        (work / "tested").write_text('{"x":1, "x":2}')
        call("compare", *flags, *paths, code=2)
        print(f"Checked {count} file combinations, unknown history and five input errors.")


if __name__ == "__main__":
    run()
