"""envparity: check .env files against a template without printing secret values."""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

__version__ = "0.1.0"

_LINE = re.compile(r"^(?:export\s+)?([A-Za-z_][A-Za-z0-9_.-]*)\s*=\s*(.*)$")


def parse_env(text):
    """Parse dotenv text. Returns (values, duplicate_keys)."""
    values, dups = {}, []
    for raw in text.splitlines():
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        m = _LINE.match(line)
        if not m:
            continue
        key, val = m.group(1), m.group(2).strip()
        if val[:1] in ("'", '"'):
            end = val.find(val[0], 1)
            val = val[1:end] if end != -1 else val[1:]
        else:
            val = re.split(r"\s+#", val, maxsplit=1)[0].strip()
        if key in values:
            dups.append(key)
        values[key] = val
    return values, dups


def check(example_text, env_text, ignore=(), strict=False, require_values=False):
    """Compare an env file to its template. Returns (report, failed)."""
    example, _ = parse_env(example_text)
    env, dups = parse_env(env_text)
    ign = set(ignore)
    report = {
        "missing": sorted(k for k in example if k not in env and k not in ign),
        "extra": sorted(k for k in env if k not in example and k not in ign),
        "duplicate": sorted(set(dups) - ign),
        "empty": sorted(k for k in env if k in example and not env[k] and k not in ign)
        if require_values
        else [],
    }
    failing = report["missing"] + report["duplicate"] + report["empty"]
    if strict:
        failing += report["extra"]
    return report, bool(failing)


def _read(path):
    return Path(path).read_text(encoding="utf-8-sig")


def main(argv=None):
    p = argparse.ArgumentParser(
        prog="envparity",
        description="Check .env files against .env.example. Never prints values.",
    )
    p.add_argument("env_files", nargs="*", default=[".env"], metavar="ENV_FILE",
                   help="env files to check (default: .env)")
    p.add_argument("-e", "--example", default=".env.example",
                   help="template file (default: .env.example)")
    p.add_argument("-i", "--ignore", action="append", default=[], metavar="KEY",
                   help="key to skip (repeatable)")
    p.add_argument("--strict", action="store_true",
                   help="also fail on keys not present in the template")
    p.add_argument("--require-values", action="store_true",
                   help="fail on template keys that are set but empty")
    p.add_argument("--json", action="store_true", help="machine-readable output")
    p.add_argument("-V", "--version", action="version", version="envparity " + __version__)
    args = p.parse_args(argv)

    try:
        example_text = _read(args.example)
    except OSError as exc:
        print("envparity: %s" % exc, file=sys.stderr)
        return 2

    results, any_failed = {}, False
    for path in args.env_files:
        try:
            text = _read(path)
        except OSError as exc:
            print("envparity: %s" % exc, file=sys.stderr)
            return 2
        report, failed = check(example_text, text, args.ignore, args.strict, args.require_values)
        results[path] = report
        any_failed = any_failed or failed

    if args.json:
        print(json.dumps({"example": args.example, "files": results, "ok": not any_failed}, indent=2))
    else:
        for path, report in results.items():
            problems = {k: v for k, v in report.items() if v}
            if not problems:
                print("%s: OK" % path)
                continue
            print("%s vs %s" % (path, args.example))
            for name, keys in problems.items():
                print("  %s (%d): %s" % (name, len(keys), ", ".join(keys)))
    return 1 if any_failed else 0


if __name__ == "__main__":
    sys.exit(main())
