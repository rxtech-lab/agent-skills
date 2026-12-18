#!/usr/bin/env python3
"""Report GitHub Actions secret names and scope, never values. Read-only."""
import argparse
import re
import subprocess
import sys
from urllib.parse import quote


def names(endpoint):
    result = subprocess.run(
        ["gh", "api", "--paginate", endpoint + "?per_page=100", "--jq", ".secrets[].name"],
        capture_output=True, text=True,
    )
    if result.returncode:
        return None
    return set(result.stdout.splitlines())


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("repo", help="OWNER/REPO")
    parser.add_argument("--environment", help="Environment used by the signing job")
    args = parser.parse_args()
    if not re.fullmatch(r"[A-Za-z0-9-]+/[A-Za-z0-9_.-]+", args.repo) or args.repo.split("/")[1] in (".", ".."):
        parser.error("Expected OWNER/REPO")
    root = "repos/" + args.repo
    scopes = {}
    if args.environment:
        scopes["environment"] = names(root + "/environments/" + quote(args.environment, safe="") + "/secrets")
    scopes["repository"] = names(root + "/actions/secrets")
    scopes["organization"] = names(root + "/actions/organization-secrets")
    unknown = [scope for scope, keys in scopes.items() if keys is None]
    for scope, keys in scopes.items():
        print(scope, "unknown" if keys is None else len(keys))
    print("NAME | sources in precedence order (unknown scopes may override)")
    for name in sorted(set().union(*(keys or set() for keys in scopes.values()))):
        print(name, "|", " > ".join(s for s, keys in scopes.items() if keys and name in keys))
    if unknown:
        print("Incomplete inventory. Check gh auth, permissions and owner type.", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except FileNotFoundError:
        sys.exit("GitHub CLI unavailable. Secret scopes unknown.")
