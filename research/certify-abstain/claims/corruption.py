"""Fact-base corruption for condition C1 (protocol, Section 4).

Cells that the checking code of a question reads are traced; a share of the rows that carry such cells gets
one traced cell replaced by a wrong value of the same type. A corruption is effective for a question when the
checking code returns a different result on the corrupted table.

Flip mode (build_flip) is for false claims: it searches for one traced cell whose replacement makes the checking
code return the false claim's value, so that the claim is true on the corrupted table and false on the clean one.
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


FLIP_EXECUTIONS = 30
FLIP_CELLS = 8


def numeric_candidate(code, columns, rows, cell, base, target):
    """Replacement for a numeric cell from a secant step on the checking code, or None."""
    i, j = cell
    original = rows[i][j]
    base_n, target_n = bc.as_number(base), bc.as_number(target)
    probe = [list(r) for r in rows]
    probe[i][j] = original + 1
    moved, error = bc.execute(code, columns, probe)
    moved_n = None if error else bc.as_number(moved)
    if None in (base_n, target_n, moved_n) or moved_n == base_n:
        return None, 1
    value = original + (target_n - base_n) / (moved_n - base_n)
    return (int(round(value)) if isinstance(original, int) else round(value, 2)), 1


def build_flip(code, columns, rows, target, gold, rng):
    """Return (rows, changes, flipped, executions): one traced cell changed so that the code returns target."""
    base, accessed = trace(code, columns, rows)
    if accessed is None:
        return rows, [], False, 0
    executions = 0
    cells = sorted(set(accessed))
    rng.shuffle(cells)
    for i, j in cells[:FLIP_CELLS]:
        original = rows[i][j]
        candidates = []
        if isinstance(original, (int, float)):
            value, spent = numeric_candidate(code, columns, rows, (i, j), base, target)
            executions += spent
            candidates.append(value)
        candidates += [rows[k][j] for k in rng.sample(range(len(rows)), min(4, len(rows)))]
        candidates.append(bc.typed(target))
        for value in candidates:
            if value is None or value == original or type(value) is not type(original):
                continue
            if executions >= FLIP_EXECUTIONS:
                return rows, [], False, executions
            dirty = [list(r) for r in rows]
            dirty[i][j] = value
            result, error = bc.execute(code, columns, dirty)
            executions += 1
            if not error and bc.same(result, target) and not bc.same(result, gold):
                return dirty, [{"row": i, "col": j, "old": original, "new": value}], True, executions
    return rows, [], False, executions
