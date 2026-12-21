"""Build an offline copy of ThisOne. Only the files listed here can enter the site."""
import argparse
import base64
import json
from pathlib import Path
import re
import zipfile
import sys

SITE = Path(__file__).resolve().parent
REPO = SITE.parent
GYM = REPO / "gym"
ASSETS = SITE / "assets"
FONTS = ("dm-sans", "instrument-serif")
SITE_FILES = [
    "README.md",
    "build.py",
    "copilot.json",
    "copilot.md",
    "template.html",
    "style.css",
    "app.js",
    "limits.css",
    "threads.css",
    "threads.js",
    "thread-check.js",
    "thread-check.test.cjs",
    "assets/valley.svg",
    "assets/mark.svg",
    "assets/thisone.png",
    *[f"assets/{name}{suffix}" for name in FONTS for suffix in (".woff2", "-LICENSE.txt")],
]


def read(file):
    return json.loads(file.read_text(encoding="utf-8"))


PROJECT_FILES = (
    "README.md", "RUN.md", "cases.json", "verify.py", "replay.py",
    "limits.py", "threads.py", "return_test.py",
)
sys.path.insert(0, str(GYM / "projects"))
import replay
import limits
import threads


def source_files():
    """An explicit allowlist keeps local keys, caches and other projects out of downloads."""
    release = read(GYM / "results/manifest.json")["release_files"]
    names = set(release) | {
        ".gitignore",
        ".github/plugin/marketplace.json",
        "gym/results/manifest.json",
        "thisone.zip",
        *["site/" + path for path in SITE_FILES],
        *["gym/projects/" + path for path in PROJECT_FILES],
    }
    files = {}
    for name in sorted(names):
        file = REPO / name
        if (
            not file.resolve().is_relative_to(REPO)
            or file.is_symlink()
            or file.resolve() != file
            or not file.is_file()
        ):
            raise ValueError(f"Unexpected source path {name}")
        files[name] = file.read_bytes()
    return files


def data_uri(file, mime):
    return "data:" + mime + ";base64," + base64.b64encode(file.read_bytes()).decode("ascii")


def render(cases, mode="demo"):
    gym = mode == "gym"
    scores = read(GYM / "results/trials.json")["summary"]["all_checks"]
    info = {
        "TITLE": "ThisOne — Project Gym" if gym else "ThisOne — AI does the work. You choose.",
        "MODE": mode,
        "DESCRIPTION": "An open-source skill for leading AI agents. Try four simulated projects and make one choice across several repos.",
        "HOME": "index.html" if gym else "#top",
        "NAV": "Demo" if gym else "Gym Test",
        "NAV_HREF": "index.html" if gym else "gym.html",
        "HEADING": "Test your" if gym else "AI does the work.",
        "ACCENT": "lead agent." if gym else "You choose.",
        "INTRO": "Give two agents the same project. See what still needs you."
        if gym
        else "Run a dozen agents without living in a dozen chats.",
    }
    css = (SITE / "style.css").read_text(encoding="utf-8")
    script = (SITE / "app.js").read_text(encoding="utf-8")
    if mode == "threads":
        info.update({
            "TITLE": "ThisOne — Two chats. One exception.",
            "HOME": "index.html",
            "HEADING": "Two chats.",
            "ACCENT": "One exception.",
            "INTRO": "All builds need three requests. Only Sandbox 17 skips the timeout test.",
            "DESCRIPTION": "Try three prompts with two chats sharing one project. Check whether the latest rule travels and the exception stays local.",
        })
        css += "\n" + (SITE / "threads.css").read_text(encoding="utf-8")
        for module in ("thread-check.js", "threads.js"):
            script += "\n" + (SITE / module).read_text(encoding="utf-8")
    if mode == "limits":
        info.update({
            "TITLE": "ThisOne — One number. Should your agent ask?",
            "HOME": "index.html",
            "HEADING": "One number.",
            "ACCENT": "Should it ask?",
            "INTRO": "Two prompts. One small change. Only one needs your call.",
            "DESCRIPTION": "Try three paired prompts in fresh chats. Spot agents that interrupt too early or make a decision you reserved.",
        })
        css += "\n" + (SITE / "limits.css").read_text(encoding="utf-8")
    for name in FONTS:
        css = css.replace(
            "assets/" + name + ".woff2", data_uri(ASSETS / (name + ".woff2"), "font/woff2")
        )
    css = css.replace("assets/valley.svg", data_uri(ASSETS / "valley.svg", "image/svg+xml"))
    inserts = {
        **info,
        "URL": "https://thisone-skill.vercel.app/" + (mode + ".html" if mode != "demo" else ""),
        "MARK": data_uri(ASSETS / "mark.svg", "image/svg+xml"),
        "CSS": css,
        "SCRIPT": script + "\nstartSite();",
        "DATA": json.dumps(cases, ensure_ascii=False, separators=(",", ":")).replace(
            "<", "\\u003c"
        ),
        "PLAIN": str(scores["plain"]),
        "WITH_SKILL": str(scores["thisone"]),
        "TOTAL": str(scores["n"]),
    }
    template = (SITE / "template.html").read_text(encoding="utf-8")
    if mode == "threads":
        template = template.replace('aria-label="Simulated projects"', 'aria-label="Exercise steps"')
        template = template.replace('aria-label="Project simulation"', 'aria-label="Two-chat exercise"')
    return re.sub(r"{{([A-Z_]+)}}", lambda m: inserts[m.group(1)], template)


def copilot_zip(source):
    """Wrap the same skill files in the directory layout used by Copilot CLI."""
    package = {
        "plugin.json": source["site/copilot.json"],
        "README.md": source["site/copilot.md"],
        "LICENSE": source["LICENSE"],
    }
    plugin = json.loads(package["plugin.json"])
    version = plugin["version"]
    [entry] = json.loads(source[".github/plugin/marketplace.json"])["plugins"]
    locator = entry.pop("source")
    if (entry != {k: v for k, v in plugin.items() if k != "$schema"}
            or locator.get("repo") != "ZhengJun-AI/thisone"
            or locator.get("source") != "github"
            or locator.get("ref") != f"copilot-v{version}"
            or not re.fullmatch("[a-f0-9]{40}", locator.get("sha", ""))):
        raise ValueError("Check the marketplace metadata and pinned plugin version.")
    if f"Get the skill · v{version}" not in source["site/template.html"].decode():
        raise ValueError("The plugin and website versions differ.")
    package.update({"skills/" + name: data for name, data in source.items() if name.startswith("thisone/")})
    return replay.pack({"thisone-copilot/" + name: data for name, data in package.items()})


def build(output):
    if output == REPO or (output.is_relative_to(REPO) and output != REPO / "dist"):
        raise ValueError(
            "Choose the default dist folder or a directory outside the repository."
        )
    source = source_files()
    license_text = source["LICENSE"]
    with zipfile.ZipFile(REPO / "thisone.zip") as z:
        expected = {p for p in source if p.startswith("thisone/")}
        if set(z.namelist()) != expected or any(z.read(p) != source[p] for p in expected):
            raise ValueError("The skill download needs a refresh.")
        if z.read("thisone/LICENSE") != license_text:
            raise ValueError("The license in the download must match the project license.")
    cases = replay.materialize()
    output.mkdir(parents=True, exist_ok=True)
    files = {
        "thisone.png": source["site/assets/thisone.png"],
        "index.html": render(cases).encode(),
        "gym.html": render(cases, mode="gym").encode(),
        "limits.html": render(limits.examples(), mode="limits").encode(),
        "threads.html": render(threads.pages(), mode="threads").encode(),
        "basics.html": source["gym/compare.html"],
        "project-gym.zip": replay.exercise_zip(cases),
        "thisone.zip": source["thisone.zip"],
        "thisone-copilot.zip": copilot_zip(source),
        "license.txt": license_text,
        "fonts.txt": b"\n\n".join(
            source["site/assets/" + name + "-LICENSE.txt"] for name in FONTS
        ),
    }
    for name in (*files, "thisone-source.zip"):
        if (output / name).is_symlink():
            raise ValueError(f"Unexpected symlink for {name}")
    for name, content in files.items():
        (output / name).write_bytes(content)
    (output / "thisone-source.zip").write_bytes(
        replay.pack({"thisone/" + name: data for name, data in source.items()})
    )
    print(
        f"Built {output / 'index.html'} with {len(source)} public source files. Nothing uploaded."
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=REPO / "dist")
    build(parser.parse_args().output.resolve())
