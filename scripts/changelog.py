"""Release notes, changelog and the next version from the conventional commits.

Does what git-cliff does for dao-modman (same groups, links and version rules), because
git-cliff cannot read SHA-256 repositories yet (orhun/git-cliff#1025). Standard library and
the git command line only.

    python scripts/changelog.py next-version          the version after the last tag
    python scripts/changelog.py notes v1.1.0          changes since the last tag, as v1.1.0
    python scripts/changelog.py notes v1.1.0 --nexus  the same as Nexus changelog entries
    python scripts/changelog.py                       the whole changelog
"""

from __future__ import annotations

import datetime
import re
import subprocess
import sys
from dataclasses import dataclass

REPO_URL = "https://github.com/DrHarib0/dao-aw-dw-passives"
FIRST_VERSION = "0.1.0"  # with no tag yet; a first 1.0.0 is given to the workflow by hand

# (type pattern, group): in this order in the notes; types matching none are left out
GROUPS = [
    (r"feat", "Features"),
    (r"fix", "Fixes"),
    (r"perf", "Performance"),
    (r"refactor", "Refactoring"),
    (r"docs?", "Documentation"),
    (r"deps", "Dependencies"),
    (r"build|ci", "Build and CI"),
    (r"test", "Tests"),
    (r"revert", "Reverts"),
    (r".*", "Other"),
]

_SUBJECT = re.compile(r"^(?P<type>\w+)(?:\((?P<scope>[^)]*)\))?(?P<bang>!)?: (?P<message>.+)$")
_TAG = re.compile(r"^v(\d+)\.(\d+)\.(\d+)$")


@dataclass
class Commit:
    id: str
    type: str
    scope: str
    breaking: bool
    message: str

    @property
    def group(self) -> str:
        return next(name for pattern, name in GROUPS if re.fullmatch(pattern, self.type))


def git(*args: str) -> str:
    return subprocess.run(["git", *args], check=True, capture_output=True, text=True).stdout


def tags() -> list[str]:
    """Release tags, oldest first."""
    return [t for t in git("tag", "--list", "v*", "--sort=v:refname").split() if _TAG.match(t)]


def commits(since: str | None, until: str = "HEAD") -> list[Commit]:
    """Conventional commits in since..until, oldest first; others are left out."""
    span = f"{since}..{until}" if since else until
    out = git("log", "--reverse", "--format=%H%x1f%s%x1f%b%x1e", span)
    found = []
    for record in out.split("\x1e"):
        if not record.strip():
            continue
        sha, subject, body = record.strip("\n").split("\x1f")
        match = _SUBJECT.match(subject)
        if not match:
            continue
        found.append(
            Commit(
                id=sha,
                type=match["type"],
                scope=match["scope"] or "",
                breaking=bool(match["bang"]) or "BREAKING CHANGE:" in body,
                message=match["message"],
            )
        )
    return found


def next_version() -> str:
    """feat: minor; a breaking change: major, but minor while on 0.x; anything else: patch."""
    released = tags()
    if not released:
        return FIRST_VERSION
    major, minor, patch = (int(n) for n in _TAG.match(released[-1]).groups())  # type: ignore[union-attr]
    changes = commits(released[-1])
    if any(c.breaking for c in changes) and major > 0:
        return f"{major + 1}.0.0"
    if any(c.breaking or c.type == "feat" for c in changes):
        return f"{major}.{minor + 1}.0"
    return f"{major}.{minor}.{patch + 1}"


def section(version: str | None, date: str, changes: list[Commit]) -> str:
    """One version's changes in Markdown; version None: the unreleased ones."""
    lines = ["## Unreleased" if version is None else f"## [{version}] - {date}"]
    for _pattern, group in GROUPS:
        entries = [c for c in changes if c.group == group]
        if not entries:
            continue
        lines += ["", f"### {group}", ""]
        for c in entries:
            scope = f"*({c.scope})* " if c.scope else ""
            breaking = "**breaking:** " if c.breaking else ""
            lines.append(f"- {scope}{breaking}{_message(c)} ([{c.id[:7]}]({REPO_URL}/commit/{c.id}))")
    return "\n".join(lines) + "\n"


def nexus_entries(changes: list[Commit]) -> str:
    """One version's changes for Nexus, which makes each line an entry under the version:
    no headings, no Markdown, the group in front of each change."""
    lines = []
    for _pattern, group in GROUPS:
        for c in (c for c in changes if c.group == group):
            scope = f"({c.scope}) " if c.scope else ""
            breaking = "breaking: " if c.breaking else ""
            lines.append(f"{group}: {scope}{breaking}{_message(c)}")
    return "\n".join(lines) + "\n" if lines else ""


def _message(commit: Commit) -> str:
    return commit.message[:1].upper() + commit.message[1:]


def tag_date(tag: str) -> str:
    return git("log", "-1", "--format=%cs", tag).strip()


def full() -> str:
    """Every release, newest first, and the unreleased changes on top."""
    released = tags()
    parts = []
    unreleased = commits(released[-1] if released else None)
    if unreleased:
        parts.append(section(None, "", unreleased))
    for index in range(len(released) - 1, -1, -1):
        since = released[index - 1] if index else None
        version = released[index][1:]
        parts.append(section(version, tag_date(released[index]), commits(since, released[index])))
    return "# Changelog\n\n" + "\n".join(parts)


def main(argv: list[str]) -> None:
    if not argv:
        print(full(), end="")
    elif argv[0] == "next-version":
        print(next_version())
    elif argv[0] == "notes" and len(argv) >= 2:
        released = tags()
        today = datetime.date.today().isoformat()
        changes = commits(released[-1] if released else None)
        if "--nexus" in argv:
            print(nexus_entries(changes), end="")
        else:
            print(section(argv[1].removeprefix("v"), today, changes), end="")
    else:
        sys.exit(__doc__)


if __name__ == "__main__":
    main(sys.argv[1:])
