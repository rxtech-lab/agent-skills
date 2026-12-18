#!/usr/bin/env python3
"""Verify a signed Sparkle feed and its single stable DMG against a pinned key."""
import argparse
import base64
from pathlib import Path
import re
import xml.etree.ElementTree as ET

from cryptography.exceptions import InvalidSignature
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey

NS = "{http://www.andymatuschak.org/xml-namespaces/sparkle}"


def require(condition, message):
    if not condition:
        raise SystemExit(message)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("feed", type=Path)
    parser.add_argument("--key", required=True, help="Pinned SUPublicEDKey (base64)")
    parser.add_argument("--bootstrap", action="store_true", help="Require a signed empty feed")
    parser.add_argument("--dmg", type=Path)
    parser.add_argument("--url")
    parser.add_argument("--version")
    parser.add_argument("--build")
    parser.add_argument("--notes", type=Path)
    parser.add_argument("--minimum-os")
    parser.add_argument("--hardware")
    args = parser.parse_args()
    expected = [args.dmg, args.url, args.version, args.build, args.notes]
    if args.bootstrap:
        require(not any(expected + [args.minimum_os, args.hardware]), "Bootstrap takes no release metadata")
    else:
        require(all(expected), "Supply --dmg --url --version --build --notes")
        require(args.url.startswith("https://"), "Expected HTTPS download URL")
    key = Ed25519PublicKey.from_public_bytes(base64.b64decode(args.key, validate=True))
    data = args.feed.read_bytes()
    trailer = re.search(rb"<!-- sparkle-signatures:\nedSignature: (\S+)\nlength: (\d+)\n-->\s*\Z", data)
    require(trailer and trailer.start() == int(trailer[2]), "Invalid Sparkle signature trailer or length")
    key.verify(base64.b64decode(trailer[1], validate=True), data[:trailer.start()])
    root = ET.fromstring(data)
    require(root.tag == "rss" and len(root.findall("channel")) == 1, "Expected one RSS channel")
    items = root.findall("./channel/item")
    if args.bootstrap:
        require(not items, "Expected an empty channel")
        print("Verified signed empty feed")
        return
    require(len(items) == 1, "Expected one stable item")
    item = items[0]
    for field, value in [("version", args.build), ("shortVersionString", args.version),
                         ("minimumSystemVersion", args.minimum_os), ("hardwareRequirements", args.hardware)]:
        if value is not None:
            require(item.findtext(NS + field) == value, "Incorrect " + field)
    require(item.find(NS + "channel") is None, "Unexpected release channel")
    notes = item.find("description")
    markdown = args.notes.read_text(encoding="utf-8").strip()
    require(markdown and notes is not None and notes.get(NS + "format") == "markdown"
            and (notes.text or "").strip() == markdown, "Embedded Markdown differs")
    assets = item.findall("enclosure")
    require(len(assets) == 1 and assets[0].get("url") == args.url, "Incorrect enclosure")
    dmg = args.dmg.read_bytes()
    require(dmg and assets[0].get("length") == str(len(dmg)), "Incorrect DMG length")
    key.verify(base64.b64decode(assets[0].get(NS + "edSignature", ""), validate=True), dmg)
    print("Verified signed feed, metadata, notes and DMG")


if __name__ == "__main__":
    try:
        main()
    except (ValueError, InvalidSignature, ET.ParseError) as exc:
        raise SystemExit("Invalid Sparkle data or signature: " + type(exc).__name__)
