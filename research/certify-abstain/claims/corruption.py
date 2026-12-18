"""Fact-base corruption for condition C1 (protocol, Section 4).

Cells that the checking code of a question reads are traced; a share of the rows that carry such cells gets
one traced cell replaced by a wrong value of the same type. A corruption is effective for a question when the
checking code returns a different result on the corrupted table.
"""
import json
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import build_claims as bc  # pylint: disable=wrong-import-position

SHARE = 0.1


def trace(code, columns, rows):
    """Return (result, accessed cells) for the question's checking code, or (None, None) on failure."""
    job = json.dumps({"code": code, "columns": columns, "rows": rows, "trace": True})
    try:
        done = subprocess.run(["sandbox-exec", "-p", bc.PROFILE, sys.executable, "-I", str(bc.RUNNER)],
                              input=job, capture_output=True, text=True, timeout=15, check=False)
    except subprocess.TimeoutExpired:
        return None, None
    if done.returncode != 0:
        return None, None
    data = json.loads(done.stdout)
    return data["result"], [tuple(c) for c in data["accessed"]]


def wrong_value(value, column_values, rng):
    """A value of the same type that differs from the original, or None."""
    if isinstance(value, int):
        return value * 2 + 1
    if isinstance(value, float):
        return round(value * 2 + 1, 2)
    pool = sorted({v for v in column_values if v != value and isinstance(v, str)})
    return rng.choice(pool) if pool else None


def corrupt(rows, accessed, rng):
    """Corrupt one traced cell in SHARE of the traced rows (at least one); return rows and the changed cells."""
    by_row = {}
    for i, j in accessed:
        by_row.setdefault(i, []).append(j)
    picked = rng.sample(sorted(by_row), max(1, round(SHARE * len(by_row)))) if by_row else []
    dirty = [list(r) for r in rows]
    changes = []
    for i in picked:
        j = rng.choice(sorted(by_row[i]))
        new = wrong_value(rows[i][j], [r[j] for r in rows], rng)
        if new is not None:
            dirty[i][j] = new
            changes.append({"row": i, "col": j, "old": rows[i][j], "new": new})
    return dirty, changes


def build_c1(code, columns, rows, rng):
    """Return the corrupted rows, the changes, and whether the corruption changes the code's result."""
    clean_result, accessed = trace(code, columns, rows)
    if accessed is None:
        return rows, [], None
    dirty, changes = corrupt(rows, accessed, rng)
    dirty_result, error = bc.execute(code, columns, dirty)
    effective = None if error else not bc.same(dirty_result, clean_result)
    return dirty, changes, effective
