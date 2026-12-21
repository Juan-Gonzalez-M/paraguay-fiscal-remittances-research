#!/usr/bin/env python3
"""Seal or check the current package of each module listed in config/modules.csv.

  python3 src/common/seal.py            write results/<module>/manifest.json for every module whose outputs all exist
  python3 src/common/seal.py --check    report, per module: current, superseded, modified, missing or unverifiable

A manifest records the commit the code was run from, the SHA-256 of the module code (src/<module>/ and src/common/),
of config/, of each input, of the manifests of the modules it read, and of each output, plus the command and the date.
A package is superseded when its code, its configuration, an input or an upstream manifest changed; modified when an
output differs from its recorded hash; missing when an output or the manifest is absent; unverifiable when an input
is absent (inputs that are not redistributed) or the code was sealed from an uncommitted tree.
Stdlib only."""
import csv, datetime, hashlib, json, subprocess, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def tree_hash(dirs):
    h = hashlib.sha256()
    for d in dirs:
        for f in sorted(p for p in (ROOT / d).rglob("*") if p.is_file() and "__pycache__" not in p.parts and p.suffix != ".pyc"):
            h.update(str(f.relative_to(ROOT)).encode() + b"\0" + sha(f).encode() + b"\n")
    return h.hexdigest()


def split(s):
    return [x for x in (s or "").split(";") if x]


def git(*a):
    try:
        return subprocess.run(["git", *a], cwd=ROOT, capture_output=True, text=True, check=True).stdout.strip()
    except (OSError, subprocess.CalledProcessError):
        return ""


def modules():
    with (ROOT / "config/modules.csv").open(newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def state(m):
    code_dirs = [f"src/{m['module']}", "src/common"]
    inputs = {i: (sha(ROOT / i) if (ROOT / i).is_file() else None) for i in split(m["inputs"])}
    upstream = {u: (sha(ROOT / "results" / u / "manifest.json") if (ROOT / "results" / u / "manifest.json").is_file() else None)
                for u in split(m["depends_on"])}
    outputs = {o: (sha(ROOT / o) if (ROOT / o).is_file() else None) for o in split(m["outputs"])}
    dirty = bool(git("status", "--porcelain", "--", *code_dirs, "config"))
    return {"module": m["module"], "command": m["command"], "commit": git("rev-parse", "HEAD"), "code_dirty": dirty,
            "code_sha256": tree_hash(code_dirs), "config_sha256": tree_hash(["config"]),
            "inputs": inputs, "upstream_manifests": upstream, "outputs": outputs}


def seal():
    bad = 0
    for m in modules():
        s = state(m)
        if None in s["outputs"].values():
            print(f"{m['module']}: not sealed, missing outputs {[o for o, h in s['outputs'].items() if h is None]}", file=sys.stderr)
            bad = 1
            continue
        s["sealed_at"] = datetime.datetime.now().astimezone().isoformat(timespec="seconds")
        (ROOT / "results" / m["module"] / "manifest.json").write_text(json.dumps(s, indent=2, sort_keys=True) + "\n", encoding="utf-8")
        print(f"{m['module']}: sealed ({len(s['outputs'])} outputs{', code not committed' if s['code_dirty'] else ''})")
    return bad


def check():
    worst = 0
    for m in modules():
        mf = ROOT / "results" / m["module"] / "manifest.json"
        if not mf.is_file():
            print(f"{m['module']}: missing (no manifest)"); worst = 1; continue
        rec, now = json.loads(mf.read_text(encoding="utf-8")), state(m)
        if None in now["outputs"].values():
            st = "missing"
        elif now["outputs"] != rec["outputs"]:
            st = "modified"
        elif (now["code_sha256"], now["config_sha256"], now["upstream_manifests"]) != (rec["code_sha256"], rec["config_sha256"], rec["upstream_manifests"]) \
                or any(h is not None and h != rec["inputs"].get(i) for i, h in now["inputs"].items()):
            st = "superseded"
        elif None in now["inputs"].values() or rec.get("code_dirty"):
            st = "unverifiable"
        else:
            st = "current"
        print(f"{m['module']}: {st}")
        worst = max(worst, 0 if st in ("current", "unverifiable") else 1)
    return worst


if __name__ == "__main__":
    sys.exit(check() if "--check" in sys.argv[1:] else seal())
