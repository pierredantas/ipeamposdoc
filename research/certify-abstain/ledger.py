"""Hash-chained ledger of gates for this research record.

    python3 -I ledger.py init
    python3 -I ledger.py gate G0 --files protocol.md --note "protocol frozen"
    python3 -I ledger.py verify

Run `gate` only after the author approves the gate.
"""
import argparse
import hashlib
import json
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

HERE = Path(__file__).resolve().parent
LEDGER = HERE / "ledger.jsonl"
APPEND_ONLY = ["amendments.md", "log.md"]


def sha(data):
    return hashlib.sha256(data).hexdigest()


def git(*args):
    out = subprocess.run(["git", "-C", str(HERE), *args], capture_output=True, text=True, check=False)
    return out.stdout.strip() or None


def prefix_hash(name, lines):
    head = (HERE / name).read_text(encoding="utf-8").split("\n")[:lines]
    return sha("\n".join(head).encode())


def prefix_matches(name, info):
    """A recorded prefix that ended in a newline stays valid when rows are appended directly after it."""
    if prefix_hash(name, info["lines"]) == info["prefix_sha256"]:
        return True
    head = (HERE / name).read_text(encoding="utf-8").split("\n")[:info["lines"] - 1]
    return sha(("\n".join(head) + "\n").encode()) == info["prefix_sha256"]


def entries():
    """Return the ledger entries in order."""
    if not LEDGER.exists():
        return []
    return [json.loads(line) for line in LEDGER.read_text(encoding="utf-8").splitlines() if line]


def entry_hash(entry):
    """Hash an entry without its own hash field."""
    body = {k: v for k, v in entry.items() if k != "hash"}
    return sha(json.dumps(body, sort_keys=True).encode())


def append(gate, files, note):
    """Add one entry that chains to the previous one."""
    prev = entries()
    entry = {
        "n": len(prev) + 1,
        "time": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "gate": gate,
        "actor": git("config", "user.name"),
        "commit": git("rev-parse", "HEAD"),
        "files": {f: sha((HERE / f).read_bytes()) for f in files},
        "append_only": {f: {"lines": len((HERE / f).read_text(encoding="utf-8").split("\n")), "prefix_sha256": None} for f in APPEND_ONLY},
        "note": note,
        "prev": prev[-1]["hash"] if prev else None,
    }
    for name, info in entry["append_only"].items():
        info["prefix_sha256"] = prefix_hash(name, info["lines"])
    entry["hash"] = entry_hash(entry)
    with LEDGER.open("a", encoding="utf-8") as fh:
        fh.write(json.dumps(entry, sort_keys=True) + "\n")
    print(f"entry {entry['n']}: {gate} {entry['hash'][:12]}")


def verify():
    """Check the chain, the append-only files, and drift in frozen files."""
    errors, notes, prev = [], [], None
    for e in entries():
        if e["prev"] != prev or e["hash"] != entry_hash(e):
            errors.append(f"entry {e['n']} ({e['gate']}): chain broken")
        prev = e["hash"]
        for name, info in e["append_only"].items():
            if not prefix_matches(name, info):
                errors.append(f"entry {e['n']} ({e['gate']}): {name} was rewritten, not appended")
        for name, digest in e["files"].items():
            if sha((HERE / name).read_bytes()) != digest:
                notes.append(f"{name} differs from its state at {e['gate']} (entry {e['n']})")
    for line in notes:
        print("note:", line)
    for line in errors:
        print("ERROR:", line)
    print("ledger ok" if not errors else "ledger FAILED", f"({len(entries())} entries)")
    return 1 if errors else 0


def main():
    """Parse the command line and run one command."""
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = parser.add_subparsers(dest="cmd", required=True)
    sub.add_parser("init")
    gate = sub.add_parser("gate")
    gate.add_argument("name")
    gate.add_argument("--files", nargs="*", default=[])
    gate.add_argument("--note", default="")
    sub.add_parser("verify")
    args = parser.parse_args()
    if args.cmd == "init":
        if entries():
            sys.exit("ledger already initialized")
        append("init", ["README.md"], "record created; no gate approved")
    elif args.cmd == "gate":
        append(args.name, args.files, args.note)
    else:
        sys.exit(verify())


if __name__ == "__main__":
    main()
