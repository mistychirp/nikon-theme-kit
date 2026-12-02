import argparse
import json
from pathlib import Path
from hashlib import sha256
from .firmware import read_package, changed_runs
from .resources import extract
from .xrefs import inventory


def main():
    parser = argparse.ArgumentParser(prog="nikonkit", description="Read-only D5100 1.02 research")
    commands = parser.add_subparsers(dest="command", required=True)
    for name in ("inspect", "verify", "unpack", "extract", "diff", "xrefs"):
        command = commands.add_parser(name)
        command.add_argument("firmware", type=Path)
        if name in ("unpack", "extract"):
            command.add_argument("--output", type=Path, required=True)
        if name == "diff":
            command.add_argument("other", type=Path)
    args = parser.parse_args()
    try:
        raw = args.firmware.read_bytes()
        components = read_package(raw)
        if args.command in ("inspect", "verify"):
            result = dict(sha256=sha256(raw).hexdigest(), size=len(raw),
                          components=[c.describe() for c in components], component_crc_valid=True)
        elif args.command == "unpack":
            args.output.mkdir(parents=True, exist_ok=False)
            for c in components:
                (args.output / c.name).write_bytes(c.data)
            result = dict(output=str(args.output), components=len(components))
        elif args.command == "extract":
            result = dict(output=str(args.output), candidates=extract(components[1].data, args.output))
        elif args.command == "xrefs":
            result = inventory(components[1].data)
        else:
            other = args.other.read_bytes()
            read_package(other)
            runs = list(changed_runs(raw, other))
            result = dict(changed_bytes=sum(n for _, n in runs),
                          runs=[dict(offset=o, length=n) for o, n in runs])
        print(json.dumps(result, indent=2))
    except (OSError, ValueError) as error:
        parser.exit(1, f"nikonkit: {error}\n")


if __name__ == "__main__":
    main()
