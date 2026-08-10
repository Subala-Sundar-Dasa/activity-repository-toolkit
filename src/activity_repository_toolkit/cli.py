"""Command-line interface for Activity Repository Toolkit."""

from __future__ import annotations

import argparse
import json

from .audit import audit_repository
from .checkpoint import create_checkpoint, verify_checkpoint


def _parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="artk", description="Audit and checkpoint normalized activity repositories")
    subparsers = parser.add_subparsers(dest="command", required=True)
    audit = subparsers.add_parser("audit", help="Audit a repository")
    audit.add_argument("repository")
    checkpoint = subparsers.add_parser("checkpoint", help="Create and verify a ZIP checkpoint")
    checkpoint.add_argument("repository")
    checkpoint.add_argument("--output", required=True)
    verify = subparsers.add_parser("verify", help="Verify a toolkit checkpoint")
    verify.add_argument("archive")
    return parser


def main() -> int:
    args = _parser().parse_args()
    if args.command == "audit":
        result = audit_repository(args.repository)
    elif args.command == "checkpoint":
        result = create_checkpoint(args.repository, args.output)
    else:
        result = verify_checkpoint(args.archive)
    print(json.dumps(result, indent=2))
    return 0 if result["status"] in {"PASS", "PASS_WITH_WARNINGS"} else 1


if __name__ == "__main__":
    raise SystemExit(main())

