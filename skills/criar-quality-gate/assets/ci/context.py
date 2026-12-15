import argparse
import json
import os
from pathlib import Path

from ci.changes import git
from ci.config import CONFIG
from ci.refs import event_base


def load_event():
    path = os.environ.get("GITHUB_EVENT_PATH")
    return json.loads(Path(path).read_text()) if path else {}


def arguments():
    parser = argparse.ArgumentParser()
    parser.add_argument("--base")
    parser.add_argument("--worktree", action="store_true")
    return parser


def revisions(options, event):
    base = options.base or event_base(os.environ.get("GITHUB_EVENT_NAME"), event)
    base = base or git("merge-base", f"origin/{CONFIG.branch}", "HEAD").strip()
    return base, None if options.worktree else "HEAD"
