"""Detector D1: ad hoc checks in the style of the literature.

Covers the schema, grid bounds, and three rule types (window, precedence, budget). The rule types are a proposal
recorded in amendments.md until Pierre approves them.
"""
from simulator import dist

COVERED = ('window', 'precedence', 'budget')
ACTING = ('strike', 'unload')


def schema_ok(scenario, plan):
    units = plan.get('units', {})
    if set(units) != set(scenario['units']):
        return False
    width, height = scenario['grid']
    for rows in units.values():
        if len(rows) != scenario['hours']:
            return False
        for row in rows:
            x, y = row['pos']
            if not (0 <= x < width and 0 <= y < height):
                return False
    return True


def actions(plan):
    for name, rows in plan['units'].items():
        for row in rows:
            if row.get('action'):
                yield row['hour'], row['action']


def d1_flags(scenario, plan):
    if not schema_ok(scenario, plan):
        return {'schema'}
    flags = set()
    acted, seen = {}, {}
    for hour, action in actions(plan):
        oid = action.get('objective')
        if action['type'] in ACTING:
            acted.setdefault(oid, []).append(hour)
        elif action['type'] == 'observe':
            seen.setdefault(oid, []).append(hour)
    for oid, hours in acted.items():
        first = min(hours)
        if not any(h < first for h in seen.get(oid, [])):
            flags.add('precedence')
        lo, hi = scenario['objectives'][oid]['window']
        if any(not lo <= h <= hi for h in hours):
            flags.add('window')
    moved = 0
    for rows in plan['units'].values():
        for prev, cur in zip(rows, rows[1:]):
            moved += dist(tuple(prev['pos']), tuple(cur['pos']))
    if moved > scenario['fuel_pool']:
        flags.add('budget')
    return flags
