"""Where the inputs that are not in Git live: $FISCAL_DATA_DIR if set; if not, data/external/ of the main folder of the
repository (the one that holds .git), so that worktrees read the same files. See DATA_SOURCES.md."""
import os
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def external():
    if os.environ.get("FISCAL_DATA_DIR"):
        return Path(os.environ["FISCAL_DATA_DIR"]).expanduser()
    try:
        common = subprocess.run(["git", "-C", str(ROOT), "rev-parse", "--git-common-dir"], capture_output=True, text=True, check=True).stdout.strip()
        return (ROOT / common).resolve().parent / "data/external"
    except (OSError, subprocess.CalledProcessError):   # a copy without Git (git archive)
        return ROOT / "data/external"
