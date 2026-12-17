"""Run one generated solve(columns, rows) function and print its result as JSON.

Reads {"code", "columns", "rows"} from stdin.
Meant to run under sandbox-exec with no network and no file writes.
"""
import json
import sys


def main():
    """Execute the job read from stdin and print the result."""
    job = json.load(sys.stdin)
    scope = {}
    exec(job["code"], scope)  # pylint: disable=exec-used
    result = scope["solve"](job["columns"], job["rows"])
    json.dump({"result": result}, sys.stdout, default=str)


if __name__ == "__main__":
    main()
