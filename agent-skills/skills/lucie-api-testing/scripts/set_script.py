#!/usr/bin/env python3
"""Attach scripts, written in .js files, to a saved Lucie request.

    python3 set_script.py id:<request id> --post checks.js
    python3 set_script.py "Books/Create book" --pre setup.js --post checks.js
    python3 set_script.py id:<request id> --clear-post

Why this exists: "lucie request update --json" replaces the whole definition of a request, so a file
that holds only the scripts would reset its method, URL, headers and body. This reads the request,
changes only the scripts, and writes all of it back. It also saves escaping JavaScript into JSON by hand.

The lucie command is taken from --lucie, then from the LUCIE_BIN environment variable, then from PATH.
Exit code: 0 when the request was saved, 2 when it was not (the reason is printed).
"""
import argparse
import json
import os
import subprocess
import sys


def fail(message):
    print("set_script: " + message, file=sys.stderr)
    sys.exit(2)


def lucie(binary, args, stdin=None):
    try:
        ran = subprocess.run([binary] + args + ["--output", "json"], input=stdin, capture_output=True, text=True)
    except FileNotFoundError:
        fail('cannot run "%s". Give the path with --lucie or in LUCIE_BIN.' % binary)
    try:
        document = json.loads(ran.stdout)
    except ValueError:
        fail("lucie did not print JSON: " + (ran.stderr or ran.stdout).strip()[:400])
    if "error" in document:
        fail("lucie %s: %s" % (" ".join(args[:2]), document["error"].get("message", document["error"])))
    return document


def main():
    parser = argparse.ArgumentParser(description="Attach scripts from .js files to a saved Lucie request.")
    parser.add_argument("request", help='path of the request, or id:<id>')
    parser.add_argument("--pre", metavar="FILE", help="JavaScript file for the pre-request script")
    parser.add_argument("--post", metavar="FILE", help="JavaScript file for the post-response script")
    parser.add_argument("--clear-pre", action="store_true", help="remove the pre-request script")
    parser.add_argument("--clear-post", action="store_true", help="remove the post-response script")
    parser.add_argument("--workspace", help="workspace name or id:<id> (default: the current one)")
    parser.add_argument("--lucie", default=os.environ.get("LUCIE_BIN", "lucie"), help="the lucie command")
    args = parser.parse_args()

    if not (args.pre or args.post or args.clear_pre or args.clear_post):
        fail("nothing to do: give --pre, --post, --clear-pre or --clear-post")

    new = {}
    for key, path, clear in (("preRequest", args.pre, args.clear_pre), ("postResponse", args.post, args.clear_post)):
        if path and clear:
            fail("give a file or --clear for the same script, not both")
        if clear:
            new[key] = ""
        elif path:
            try:
                with open(path, encoding="utf-8") as source:
                    new[key] = source.read()
            except OSError as error:
                fail("cannot read %s: %s" % (path, error))

    scope = ["--workspace", args.workspace] if args.workspace else []
    shown = lucie(args.lucie, ["request", "show", args.request] + scope)
    request_id = shown["data"]["id"]
    shown["data"]["request"].setdefault("scripts", {}).update(new)
    saved = lucie(args.lucie, ["request", "update", "id:" + request_id, "--json", "-"] + scope, stdin=json.dumps(shown))

    scripts = saved["data"]["request"]["scripts"]
    for key, label in (("preRequest", "pre-request"), ("postResponse", "post-response")):
        if key in new:
            lines = len(scripts[key].splitlines())
            print("%s: %s script %s" % (saved["data"]["path"], label, "removed" if not lines else "set, %d lines" % lines))


if __name__ == "__main__":
    main()
