"""Run one generated solve(columns, rows) function and print its result as JSON.

Reads {"code", "columns", "rows", "trace"} from stdin. With "trace" set, the output also lists the
(row, column) cells the function read. Meant to run under sandbox-exec with no network and no file writes.
"""
import contextlib
import io
import json
import sys


class TrackedRow(list):
    """A row that records which cells the generated code reads."""

    def __init__(self, cells, index, log):
        super().__init__(cells)
        self.index, self.log = index, log

    def __getitem__(self, key):
        if isinstance(key, slice):
            self.log.update((self.index, j) for j in range(len(self))[key])
        else:
            self.log.add((self.index, key % len(self)))
        return super().__getitem__(key)

    def __iter__(self):
        self.log.update((self.index, j) for j in range(len(self)))
        return super().__iter__()


def main():
    """Execute the job read from stdin and print the result."""
    job = json.load(sys.stdin)
    log = set()
    rows = job["rows"]
    if job.get("trace"):
        rows = [TrackedRow(r, i, log) for i, r in enumerate(rows)]
    scope = {}
    with contextlib.redirect_stdout(io.StringIO()):
        exec(job["code"], scope)  # pylint: disable=exec-used
        result = scope["solve"](job["columns"], rows)
    out = {"result": result}
    if job.get("trace"):
        out["accessed"] = sorted(log)
    json.dump(out, sys.stdout, default=str)


if __name__ == "__main__":
    main()
