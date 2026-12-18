#!/usr/bin/env python3
"""Compute the single-product stable tag for HEAD from a full Git checkout."""
import os
import re
import subprocess

STABLE = re.compile(r"v?(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)")


def git(*args):
    return subprocess.check_output(["git", *args], text=True).strip()


def version(tag):
    match = STABLE.fullmatch(tag)
    if not match:
        raise SystemExit("Expected X.Y.Z or vX.Y.Z")
    return tuple(map(int, match.groups()))


def increment(previous, history):
    major, minor, patch = previous
    if re.search(r"^(?:[\w-]+(?:\([^\n)]*\))?!:|BREAKING[ -]CHANGE:)", history, re.M):
        return major + 1, 0, 0
    if re.search(r"^feat(?:\([^\n)]*\))?:", history, re.M):
        return major, minor + 1, 0
    if re.search(r"^(?:fix|perf|revert)(?:\([^\n)]*\))?:", history, re.M):
        return major, minor, patch + 1
    raise SystemExit("No releasable commits. Supply NEXT_VERSION to override.")


def main():
    if git("rev-parse", "--is-shallow-repository") != "false":
        raise SystemExit("Fetch the complete history and tags first")
    tags = [t for t in git("tag", "--list").splitlines() if STABLE.fullmatch(t)]
    last = max(tags, key=version, default="")
    if last and subprocess.call(["git", "merge-base", "--is-ancestor", "refs/tags/" + last, "HEAD"]):
        raise SystemExit("Highest stable tag is outside HEAD history. Check release branch and tag pattern.")
    requested = os.environ.get("NEXT_VERSION", "")
    if requested:
        new = version(requested)
    elif last:
        new = increment(version(last), git("log", "--format=%B", "refs/tags/" + last + "..HEAD"))
    else:
        new = (1, 0, 0)
    if last and new <= version(last):
        raise SystemExit("Version must be newer than " + last)
    tag = "v" + ".".join(map(str, new))
    output = f"tag={tag}\nprevious_tag={last}\n"
    print(output, end="")
    if os.getenv("GITHUB_OUTPUT"):
        with open(os.environ["GITHUB_OUTPUT"], "a", encoding="utf-8") as stream:
            stream.write(output)


if __name__ == "__main__":
    main()
